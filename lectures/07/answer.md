# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
+ resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`：E2H8AXG4KTTO5D
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-02T07:45:49.258000+00:00 2026/12/02/[$LATEST]d095a254e3e04699a23cbfbb94d0feab Using model: us.amazon.nova-lite-v1:0
2026-12-02T07:45:50.428000+00:00 2026/12/02/[$LATEST]d095a254e3e04699a23cbfbb94d0feab Bedrock response: {"output": {"message": {"content": [{"text": "こんにちは！今日はいかがですか？質問があれば、知りたい情報があれば、何でも聞いてください。特定のトピックについて話したい、問題を相談したい、あるいは単に暇つぶしに話したいなど、何でも結構です。お手伝いができれば幸いです。また、日本語でのやり取りも全く問題ありません。何でもお気軽にお尋ねくださいね。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 67, "outputTokens": 91, "totalTokens": 158, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-02T07:45:50.430000+00:00 2026/12/02/[$LATEST]d095a254e3e04699a23cbfbb94d0feab REPORT RequestId: 1bcae95b-8244-4047-8cdd-c55308b632e8    Duration: 1171.68 ms    Billed Duration: 1172 ms        Memory Size: 128 MB     Max Memory Used: 92 MB
```

- 気づき・疑問：
terraformファイルを記述することでクラウドの基盤を自動で容易に作成できることを実感した。
GCPやAWSといったクラウドインフラはGUIやCloudのコマンドなどを自分で実行して環境構築する以外の方法が存在することが衝撃であった。このようにクラウドインフラの構築をファイルになることでCodexやClaudeCodeといったプログラミング支援型AIソフトで編集が可能になると実感した。



## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展1
- やったこと：基礎（動作・公開範囲・構成・月額試算の確認と記録）、実装（`terraform.tfvars` の `model_id` を `us.amazon.nova-micro-v1:0` に変更し、plan 差分確認・再デプロイ・変更前後比較・元の `nova-lite` への復元）、発展1（LLM 接続先を Amazon Bedrock から Gemini API の `gemini-3.5-flash-lite` へ変更し、AWS Secrets Manager による安全な API キー管理・Lambda コードと IAM ポリシーの更新・複数ターン会話を含む動作確認）まで完了した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

  - 動作  
    以下のような動作ログを確認した。


    | 確認内容 | ログ内容 | 
    |---|---|
    | 時刻 | 2026-12-03T07:42:45.689000+00:00 | 
    | 使ったモデル | us.amazon.nova-lite-v1:0 | 
    | トークン数 |  {"inputTokens": 98, "outputTokens": 232, "totalTokens": 330, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0} |
    | 実行時間 | Duration: 2347.09 ms |


  - 公開範囲  
  	画面の URL・API・サインアップを、誰が使えるか。ログインしないと何ができないか  

    | 対象 | 誰が使えるか |
    | --- | --- |
    | 画面のURL | 世界中のすべてのユーザ |
    | API | サインアップしたユーザ |
    | サインアップ | 自分のみ |

    ログインをしない場合、Webのログイン画面のみを確認することができる。それ以外の内容を確認できないため、世界に公開しても悪用されるリスクは低減されている。


  - 構成

    | 役割 | どのリソースにあたるか |
    | --- | --- |
    | 画面の配信（CDN） | `aws_cloudfront_distribution.website`<br>`aws_cloudfront_origin_access_control.website` |
    | 画面ファイルの保存 | `aws_s3_bucket.website`<br>`aws_s3_bucket_cors_configuration.website`<br>`aws_s3_bucket_policy.website`<br>`aws_s3_bucket_public_access_block.website`<br>`aws_s3_object.config_js`<br>`aws_s3_object.frontend["assets/index-CcxwEGk7.css"]`<br>`aws_s3_object.frontend["assets/index-Y9S7VBKr.js"]`<br>`aws_s3_object.index_html` |
    | 利用者の認証 | `aws_cognito_user.allowed[0]`<br>`aws_cognito_user_pool.chatbot`<br>`aws_cognito_user_pool_client.chatbot` |
    | API の入口 | `aws_api_gateway_rest_api.chatbot`<br>`aws_api_gateway_resource.chat`<br>`aws_api_gateway_authorizer.cognito`<br>`aws_api_gateway_method.chat_post`<br>`aws_api_gateway_method.options["chat"]` / `["root"]`<br>`aws_api_gateway_integration.chat_post`<br>`aws_api_gateway_integration.options["chat"]` / `["root"]`<br>`aws_api_gateway_method_response.options["chat"]` / `["root"]`<br>`aws_api_gateway_integration_response.options["chat"]` / `["root"]`<br>`aws_api_gateway_gateway_response.cors["DEFAULT_4XX"]` / `["DEFAULT_5XX"]`<br>`aws_api_gateway_deployment.chatbot`<br>`aws_api_gateway_stage.prod`<br>`aws_lambda_permission.api_gateway` |
    | アプリの処理 | `aws_lambda_function.chat`<br>`aws_iam_role.chat_lambda` |
    | 回答の生成 | `aws_iam_role_policy.chat_lambda_bedrock`（Bedrock 呼び出し権限）＋ `aws_lambda_function.chat` の環境変数 `MODEL_ID` |
    | ログ | `aws_cloudwatch_log_group.chat_lambda`<br>`aws_iam_role_policy_attachment.chat_lambda_basic`（ログ書き込み権限） |
  - 月額試算  
    
    - 生成AIの費用  
    ```
    1か月の質問数を次のように仮定する。利用者50名 × 50回/(日×人) × 20 日 = 50,000回  
    1回当たりのトークン数をSTEP5のログより入力を200トークン、出力を300トークンと仮定する。  
    モデルの価格が入力の費用は$0.30/1Mトークン、出力の費用は$2.50/1Mトークンである。
    以上より、推論される月額は以下の通りになる。
    50,000回 × (200トークン × $0.30 / 1,000,000 トークン + 300トークン × $2.50 / 1,000,000 トークン ) = $40.5
    ```
    - クラウドインフラの費用
      - AWS Lambda の費用
        ```
        1か月のリクエスト数を質問数と同数の 50,000回 と仮定する。
        メモリ割り当てを 512MB（0.5GB・x86）、1回当たりの実行時間を 5秒 と仮定する。
        us-east-1 の単価はリクエストが $0.20/1M回、実行時間が $0.0000166667/GB秒 である。
        以上より、推論される月額は以下の通りになる。
        50,000回 × $0.20 / 1,000,000回 + (50,000回 × 5秒 × 0.5GB) × $0.0000166667/GB秒 ≒ $2.09
        （※常時無料枠：月100万回・400,000GB秒を適用した場合は $0）
        ```
      - Amazon API Gateway の費用
        ```
        HTTP API を利用し、1か月のリクエスト数を 50,000回、1回当たりのレスポンス転送量を 5KB（計 0.25GB）と仮定する。
        us-east-1 の単価は HTTP API リクエストが $1.00/1M回、データ転送アウトが $0.09/GB である。
        以上より、推論される月額は以下の通りになる。
        50,000回 × $1.00 / 1,000,000回 + 0.25GB × $0.09/GB ≒ $0.07
        （※データ転送の月100GB無料枠を適用した場合は $0.05。REST API の場合は単価 $3.50/1M回となり約 $0.20）
        ```
      - Amazon CloudFront の費用
        ```
        利用者50名が1日2回画面を読み込むと仮定する（50名 × 2回/(日×人) × 20日 = 2,000回）。
        静的ファイル配信を 2MB・10リクエスト/画面表示（計 4GB・20,000回）、API応答経由分を 0.25GB・50,000回とし、合計転送量 4.25GB、合計HTTPSリクエスト 70,000回 と仮定する。
        日本エッジの単価はデータ転送アウトが $0.114/GB、HTTPSリクエストが $0.012/10,000回 である。
        以上より、推論される月額は以下の通りになる。
        4.25GB × $0.114/GB + 70,000回 × $0.012 / 10,000回 ≒ $0.57
        （※常時無料枠：月1TB転送・1,000万リクエストを適用した場合は $0）
        ```
      - Amazon S3 の費用
        ```
        静的ファイルの保存容量を 0.1GB、月間リクエスト数を GET 10,000回・PUT 100回 と仮定する（S3 から CloudFront への転送は無料）。
        us-east-1（Standard）の単価は保存が $0.023/GB・月、GET が $0.0004/1,000回、PUT が $0.005/1,000回 である。
        以上より、推論される月額は以下の通りになる。
        0.1GB × $0.023/GB + 10,000回 × $0.0004 / 1,000回 + 100回 × $0.005 / 1,000回 ≒ $0.01
        ```
      - Amazon CloudWatch Logs の費用
        ```
        1回当たりのログ出力サイズを 5KB と仮定し、1か月の取り込み量を 0.25GB（50,000回 × 5KB）、保持期間12か月蓄積時の保存量を 3.0GB と仮定する。
        us-east-1 の単価は取り込みが $0.50/GB、保存が $0.03/GB・月 である。
        以上より、推論される月額は以下の通りになる。
        0.25GB × $0.50/GB + 3.0GB × $0.03/GB ≒ $0.22
        （※常時無料枠：月5GB取り込み・5GB保存を適用した場合は $0）
        ```
    - 月額合計

      | サービス名 | 月額費用 |
      | --- | --- |
      | 生成AI | $40.50 |
      | AWS Lambda | $2.09 |
      | Amazon API Gateway | $0.07 |
      | Amazon CloudFront | $0.57 |
      | Amazon S3 | $0.01 |
      | Amazon CloudWatch Logs | $0.22 |
      | 合計 | $43.46 |



- AI ツールを使った箇所と、自分で確かめた範囲：
  - AI ツールを使った箇所：基礎の構成表（`terraform state list` と `.tf` ファイルの対応付け）の整理、実装・発展1 の作業手順の作成、発展1 向けの `simplechat/terraform/lambda.tf` および `simplechat/lambda/index.py` のコード実装・ローカル単体テスト、`answer.md` の記載整理。
  - 自分で確かめた範囲：Codespaces 上での AWS SSO ログイン・`terraform plan` / `apply` 実行と差分（アカウント ID・メールアドレスを伏せた状態、削除や置き換えの有無）の目視確認、`curl` による Gemini API 最小リクエストの疎通確認、AWS Secrets Manager への API キー登録、公開 URL（ブラウザ画面）でのチャット動作確認（変更前後の比較・複数ターン会話）、CloudWatch Logs での実行ログ確認。
- 気づき・疑問：
  - 実装では `terraform.tfvars` の `model_id` を 1 行変えるだけで Lambda 環境変数のみが `update in-place` になり、同じ質問でも `nova-micro` は `nova-lite` より応答が簡潔かつ約 2 秒速いことをログのトークン数・Duration から定量的に確認できた。
  - 発展1 では、API キーをコードや Terraform 変数に書かず AWS Secrets Manager に分離し、Lambda には対象シークレット限定の `secretsmanager:GetSecretValue` 権限のみを与えることで、state や Git に秘密情報を残さず安全に外部 API と連携できる仕組みを理解できた。
  - Gemini API の実ログを確認したところ、1 回の応答でも `parts` が複数要素に分割されて返るケースや、`maxOutputTokens: 512` に達して `finishReason: "MAX_TOKENS"` で途中切れになるケースがあり、ドキュメントだけでなく実レスポンスのログを観察することの重要性を実感した。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
  - `simplechat/terraform/terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` から `"us.amazon.nova-micro-v1:0"` に変更した。
  - 理由：同じ Amazon Nova 系列でリクエスト形式や IAM 権限を変えずに設定値 1 か所だけを変更でき、より軽量なモデル（Nova Micro）に変えた際の応答速度・トークン数・回答内容の違いを比較するため。
- plan の差分（最後の行と、変わるリソース）：
  - 最後の行：`Plan: 0 to add, 1 to change, 0 to destroy.`
  - 変わるリソース：`aws_lambda_function.chat` の環境変数 `MODEL_ID` のみ `update in-place`（および出力 `model_id` の更新）。削除や置き換えはなし。

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
        tags                           = {}
        # (32 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.

Changes to Outputs:
  ~ model_id                   = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
```

- 変更の前後の結果（同じ質問での違い）：
  - 送った質問：「Terraformのplanとapplyの違いを初心者向けに3行で教えてください。」

  | 項目 | 変更前（`us.amazon.nova-lite-v1:0`） | 変更後（`us.amazon.nova-micro-v1:0`） |
  |---|---|---|
  | 入力トークン数 | 19 | 19 |
  | 出力トークン数 | 82（合計 101） | 60（合計 79） |
  | 実行時間（Duration） | 6090.32 ms（Init: 358.64 ms） | 4150.77 ms（Init: 276.16 ms） |
  | 回答内容 | 改行付きの 3 行で、`plan` / `apply` にバッククォートを使った丁寧な説明と一般的な使い方の補足あり | 改行なしの 3 文で、要点（「変更のプレビュー」と「変更の実行」）をより簡潔に回答 |

  - 変更前（`us.amazon.nova-lite-v1:0`）の回答：
    > Terraformの`plan`コマンドは、変更を検出し何が変更されるかを表示するだけで、実行はしません。
    > `apply`コマンドは、`plan`で確認した変更を実行し、インフラを更新します。
    > まず`plan`で確認し、その後`apply`で変更を適用するのが一般的な使い方です。
  - 変更後（`us.amazon.nova-micro-v1:0`）の回答：
    > Terraformの「plan」は、変更を反映する前に、予定された変更を表示します。一方、「apply」は、計画を実行して、実際にインフラを変更します。つまり、「plan」は変更のプレビュー、「apply」は変更を実行することです。

- 戻し方と、戻した結果：
  - 戻し方：`terraform.tfvars` は Git 管理外のため、`model_id` を手動で `"us.amazon.nova-lite-v1:0"` に書き直し、`terraform plan -out=day7.tfplan` で環境変数 `MODEL_ID` のみが元に戻ることを確認したうえで `terraform apply day7.tfplan` を実行した。
  - 戻した結果：画面から質問を送り、Lambda ログの `Using model:` が `us.amazon.nova-lite-v1:0` に戻っていることを確認した。

```text
2026-12-04T01:04:01.452000+00:00 2026/12/04/[$LATEST]c5ce645bfef6400e920f9cb3a647efc1 Using model: us.amazon.nova-lite-v1:0
2026-12-04T01:04:05.464000+00:00 2026/12/04/[$LATEST]c5ce645bfef6400e920f9cb3a647efc1 REPORT RequestId: 47fbd428-304f-4388-adbe-028cdec5e887        Duration: 5769.42 msBilled Duration: 6113 ms        Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 342.60 ms
```

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
  - 接続先：Google Gemini API（`https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`）
  - 使ったモデル：`gemini-3.5-flash-lite`
- API の仕様（認証・リクエストとレスポンスの形）：
  - 認証：HTTP ヘッダー `x-goog-api-key` に API キーを指定（`Content-Type: application/json`）。
  - リクエスト：`POST` の JSON ボディに `contents`（`role` は `"user"` / `"model"`、`parts: [{"text": ...}]`）と `generationConfig`（`maxOutputTokens`・`temperature`・`topP`）を指定。画面との `conversationHistory` は `"assistant"` のまま維持し、Gemini API へ送信するときだけ `"model"` に変換した。
  - レスポンス：回答本文は `candidates[0].content.parts[*].text`、終了理由は `candidates[0].finishReason`、トークン数は `usageMetadata`（`promptTokenCount`・`candidatesTokenCount`・`totalTokenCount`）に返る。
  - Lambda からの呼び出しは追加パッケージ不要な Python 標準ライブラリ `urllib.request`（タイムアウト 25 秒）で実装した。
- API キーの渡し方：
  - コード・Git・Terraform state に API キーを平文で残さないため、Terraform を通さず AWS CLI で AWS Secrets Manager に `simplechat/gemini-api-key` として保存した（`aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY"`）。
  - `simplechat/terraform/lambda.tf` に `data "aws_secretsmanager_secret" "gemini_api_key"` を追加して ARN のみを参照し、Lambda 実行ロールにそのシークレットのみを対象とした `secretsmanager:GetSecretValue` 権限（`aws_iam_role_policy.chat_lambda_secrets`）を付与し、環境変数 `GEMINI_API_KEY_SECRET_ARN` で ARN を渡した。
  - `simplechat/lambda/index.py` では `boto3.client("secretsmanager").get_secret_value(SecretId=...)` で初回のみ読み出してグローバル変数にキャッシュし、API キーをログ出力しないようにした。
- 観測した失敗と、その原因・修正の根拠：
  - 事前に `curl` で最小 1 リクエストの疎通確認を行い、IAM 権限・リクエスト形式・シークレット参照を揃えてデプロイしたため、400/401/403/404/429 やタイムアウト等の HTTP エラーは発生せずに動作した。
  - 一方で、画面からの動作確認（2 回目の質問：浦島太郎のあらすじ）のログから次の 2 点を観測した：
    1. **回答の途中切れ（`finishReason: "MAX_TOKENS"`）**：`generationConfig.maxOutputTokens` を Bedrock 時と同じ `512` にしていたため、`candidatesTokenCount: 514` で上限に達し、「途方に暮れた太郎は、約束を破って」の途中で回答が切れた。長文の解説を最後まで出力するには `maxOutputTokens` を増やす必要があることが分かった。
    2. **`parts` 配列の複数分割**：`candidates[0].content.parts` が `[{"text": "**浦"}, {"text": "島太郎（うらしまたろう）**は..."}]` のように複数要素に分かれて返る挙動を観測した。`parts[0]["text"]` だけを取得する実装だと先頭 3 文字しか返らない不具合になるが、全パートの `text` を結合する実装にしていたため正常に回答を表示できた。
- 動作の結果（Lambda のログなど）：
  - 事前の `curl` 疎通確認（`gemini-3.5-flash-lite`）：`promptTokenCount: 9`、`candidatesTokenCount: 37`、`finishReason: "STOP"` で正常応答を確認。
  - Terraform plan の差分：`Plan: 1 to add, 1 to change, 0 to destroy.`（`aws_iam_role_policy.chat_lambda_secrets` の作成 1 件、`aws_lambda_function.chat` の `source_code_hash`・環境変数更新 1 件、削除なし）。

```text
  # aws_iam_role_policy.chat_lambda_secrets will be created
  + resource "aws_iam_role_policy" "chat_lambda_secrets" {
      + id          = (known after apply)
      + name        = "secretsmanager-read-gemini-api-key"
      + name_prefix = (known after apply)
      + policy      = jsonencode(
            {
              + Statement = [
                  + {
                      + Action   = "secretsmanager:GetSecretValue"
                      + Effect   = "Allow"
                      + Resource = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-YIhEeL"
                    },
                ]
              + Version   = "2012-10-17"
            }
        )
      + role        = "simplechat-chat-lambda-role"
    }

  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-04T01:03:30.000+0000" -> (known after apply)
      ~ source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM=" -> "7W0sEg9YuN1AVBNSn/3fv+ru3JiWtNUw63uc80zDlOY="
        tags                           = {}
        # (30 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              + "GEMINI_API_KEY_SECRET_ARN" = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-YIhEeL"
              ~ "MODEL_ID"                  = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 1 to add, 1 to change, 0 to destroy.

Changes to Outputs:
  ~ model_id                   = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"
```

  - 画面からの動作確認（Lambda ログ）：
    - 1 回目（実装と同じ Terraform の質問）：`Loaded Gemini API key from Secrets Manager` が 1 度だけ出力され、`promptTokenCount: 18`、`candidatesTokenCount: 76`、`Duration: 7184.63 ms`（Init: `346.37 ms`）で回答を確認。
    - 2 回目（浦島太郎の質問）：Secrets Manager の読み込みログが出ずキャッシュが効いていること、`parts` が 2 要素に分かれたこと、`candidatesTokenCount: 514`・`finishReason: "MAX_TOKENS"` で上限に達したことを確認（`Duration: 8529.47 ms`）。
    - 3 回目（2 回目の会話履歴を引き継いだ質問）：`promptTokenCount: 529` に増加し、`assistant` → `model` 変換した会話履歴を踏まえて自然に回答できたことを確認（`Duration: 4252.09 ms`）。

```text
2026-12-04T01:15:31.486000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Using model: gemini-3.5-flash-lite
2026-12-04T01:15:33.706000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Loaded Gemini API key from Secrets Manager
2026-12-04T01:15:38.664000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Gemini response: {"candidates": [{"content": {"parts": [{"text": "* **plan**: 変更内容の「予行練習（シミュレーション）」をし、何が変わるか確認するコマンド\n* **apply**: 実際にクラウド上のリソースを作成・変更・削除する「本番実行」のコマンド\n* **違い**: planは確認だけで、applyは実際に反映する（通常、planで確認してからapplyを実行する）"}], "role": "model"}, "finishReason": "STOP", "index": 0}], "usageMetadata": {"promptTokenCount": 18, "candidatesTokenCount": 76, "totalTokenCount": 94, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 18}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite", "responseId": "NhQSa6-BBpGh5NoPxNaL0Qs"}
2026-12-04T01:15:38.670000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 REPORT RequestId: 57cb89e9-5744-4ee3-8a7c-f40f95fd9378        Duration: 7184.63 msBilled Duration: 7531 ms        Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 346.37 ms
2026-12-04T01:16:46.168000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Using model: gemini-3.5-flash-lite
2026-12-04T01:16:54.684000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Gemini response: {"candidates": [{"content": {"parts": [{"text": "**浦"}, {"text": "島太郎（うらしまたろう）**は、...（中略）...途方に暮れた太郎は、約束を破って"}], "role": "model"}, "finishReason": "MAX_TOKENS", "index": 0}], "usageMetadata": {"promptTokenCount": 6, "candidatesTokenCount": 514, "totalTokenCount": 520, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 6}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite", "responseId": "fhQSa-m7EpbdytMP0IaF8QQ"}
2026-12-04T01:16:54.687000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 REPORT RequestId: f95d99b6-db4e-4e99-93ad-93050423bb27        Duration: 8529.47 msBilled Duration: 8530 ms        Memory Size: 128 MB     Max Memory Used: 92 MB
2026-12-04T01:17:07.330000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Using model: gemini-3.5-flash-lite
2026-12-04T01:17:11.579000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 Gemini response: {"candidates": [{"content": {"parts": [{"text": "本当にそうですよね。「善人なのに、なんでこんな目に…」...（中略）..."}], "role": "model"}, "finishReason": "STOP", "index": 0}], "usageMetadata": {"promptTokenCount": 529, "candidatesTokenCount": 266, "totalTokenCount": 795, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 529}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite", "responseId": "kxQSa_iIHKes5NoPwOmXgQE"}
2026-12-04T01:17:11.582000+00:00 2026/12/04/[$LATEST]9dd0e6123bf94ff1b431716fa0f6f7c6 REPORT RequestId: a83e18ad-155a-4922-947a-51ba5e0ef243        Duration: 4252.09 msBilled Duration: 4253 ms        Memory Size: 128 MB     Max Memory Used: 92 MB
```

- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
  - `git restore --source=bed04d5 simplechat/lambda/index.py simplechat/terraform/lambda.tf` でコードを戻し、`terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` に戻して plan・apply を実行した。
  - plan の最後の行：`Plan: 0 to add, 1 to change, 1 to destroy.`（`aws_iam_role_policy.chat_lambda_secrets` の削除 1 件、`aws_lambda_function.chat` の更新 1 件：`source_code_hash` が元の値へ戻り、`GEMINI_API_KEY_SECRET_ARN` 削除・`MODEL_ID` 復元）
  - apply の最後の行：`Apply complete! Resources: 0 added, 1 changed, 1 destroyed.`
  - 画面から質問して Bedrock からの回答が返ること、Lambda ログの `Using model:` が `us.amazon.nova-lite-v1:0` に戻ったことを確認した。

```text
2026-12-04T01:30:19.614000+00:00 2026/12/04/[$LATEST]9ae7d027f52e47e09354323906a9e04c Using model: us.amazon.nova-lite-v1:0
2026-12-04T01:30:23.197000+00:00 2026/12/04/[$LATEST]9ae7d027f52e47e09354323906a9e04c Bedrock response: {"output": {"message": {"content": [{"text": "素晴らしいですね、晴れた日には外出やアクティビティを楽しむのに最適な天気です。...（中略）..."}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 11, "outputTokens": 116, "totalTokens": 127, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-04T01:30:23.215000+00:00 2026/12/04/[$LATEST]9ae7d027f52e47e09354323906a9e04c REPORT RequestId: 02558024-f4a9-47bf-b905-f1c9728735c5        Duration: 5428.88 msBilled Duration: 5797 ms        Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 367.56 ms
```

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：Destroy complete! Resources: 36 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました
- 発展1 の Secrets Manager シークレットの削除：`simplechat/gemini-api-key` を `--force-delete-without-recovery` で削除済み（`DeletionDate: 2026-12-04T01:40:20.772000+00:00`）
