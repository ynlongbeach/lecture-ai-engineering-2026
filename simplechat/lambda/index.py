# lambda/index.py
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import boto3


# Lambda コンテキストからリージョンを抽出する関数
def extract_region_from_arn(arn):
    # ARN 形式: arn:aws:lambda:region:account-id:function:function-name
    match = re.search('arn:aws:lambda:([^:]+):', arn)
    if match:
        return match.group(1)
    return "us-east-1"  # デフォルト値


# グローバル変数として Secrets Manager クライアントと API キーをキャッシュ
secretsmanager_client = None
gemini_api_key = None

# モデルID と Secrets Manager の ARN
MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN", "")

# 1 回のリクエストで受け付ける量の上限
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


def get_gemini_api_key(region):
    # Secrets Manager から Gemini API キーを 1 度だけ読み出してキャッシュする
    global secretsmanager_client, gemini_api_key
    if gemini_api_key is None:
        if not GEMINI_API_KEY_SECRET_ARN:
            raise Exception("GEMINI_API_KEY_SECRET_ARN is not set")
        if secretsmanager_client is None:
            secretsmanager_client = boto3.client("secretsmanager", region_name=region)
        secret = secretsmanager_client.get_secret_value(SecretId=GEMINI_API_KEY_SECRET_ARN)
        gemini_api_key = secret["SecretString"].strip()
        print("Loaded Gemini API key from Secrets Manager")
    return gemini_api_key


def invoke_gemini(model_id, payload, api_key):
    # Gemini API（generateContent）を標準ライブラリの urllib.request で呼び出す
    encoded_model = urllib.parse.quote(model_id, safe="")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{encoded_model}:generateContent"
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")
        print(f"Gemini API HTTP error: status={error.code}, body={error_body}")
        raise Exception(f"Gemini API returned HTTP {error.code}")
    except urllib.error.URLError as error:
        print(f"Gemini API URL error: {error.reason}")
        raise Exception(f"Failed to connect to Gemini API: {error.reason}")


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        aws_region = extract_region_from_arn(context.invoked_function_arn)

        # event には、ログインのトークン（Authorization ヘッダー）やメールアドレスが
        # 含まれるため、ログにはそのまま書かない

        # リクエストボディの解析
        message, conversation_history = parse_request(event)

        print("Processing message:", message)
        print("Using model:", MODEL_ID)

        # 会話履歴を使用（画面とは user / assistant でやりとりする）
        messages = conversation_history.copy()

        # ユーザーメッセージを追加
        messages.append({
            "role": "user",
            "content": message
        })

        # Gemini API 用のリクエストペイロードを構築（assistant を model に変換）
        gemini_contents = []
        for msg in messages:
            if msg["role"] == "user":
                gemini_contents.append({
                    "role": "user",
                    "parts": [{"text": msg["content"]}]
                })
            elif msg["role"] == "assistant":
                gemini_contents.append({
                    "role": "model",
                    "parts": [{"text": msg["content"]}]
                })

        request_payload = {
            "contents": gemini_contents,
            "generationConfig": {
                "maxOutputTokens": 512,
                "temperature": 0.7,
                "topP": 0.9
            }
        }

        # ensure_ascii=False：日本語を \uXXXX ではなく、読める文字のままログに書く
        print("Calling Gemini generateContent API with payload:", json.dumps(request_payload, ensure_ascii=False))

        # Secrets Manager から API キーを取得して Gemini API を呼び出す
        api_key = get_gemini_api_key(aws_region)
        response_body = invoke_gemini(MODEL_ID, request_payload, api_key)

        print("Gemini response:", json.dumps(response_body, default=str, ensure_ascii=False))

        # 応答の検証
        candidates = response_body.get("candidates") or []
        if not candidates:
            raise Exception("No response candidates from the model")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text_parts = [
            part["text"]
            for part in parts
            if isinstance(part, dict) and "text" in part and not part.get("thought")
        ]
        if not text_parts:
            raise Exception("No response content from the model")

        # アシスタントの応答を取得
        assistant_response = "".join(text_parts)

        # アシスタントの応答を会話履歴に追加
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        # 成功レスポンスの返却
        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })

    except Exception as error:
        # 詳しい内容はログにだけ書く（API キーやロールの ARN などを画面に返さない）
        print("Error:", str(error))
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })
