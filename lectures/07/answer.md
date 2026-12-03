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
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：HTTP/2 401 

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

- どこまで進んだか：基礎 / 実装 / 発展1 / 発展2
- やったこと：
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
    |画面の配信（CDN）| aws_s3_object.config_js <br> aws_s3_object.frontend["assets/index-CcxwEGk7.css"] <br> aws_s3_object.frontend["assets/index-Y9S7VBKr.js"] <br>aws_s3_object.index_html  | 
    | 画面ファイルの保存 | aws_s3_bucket.website <br> aws_s3_bucket_cors_configuration.website  <br> aws_s3_bucket_policy.website  <br> aws_s3_bucket_public_access_block.website |
    | 利用者の認証| aws_cognito_user.allowed[0]<br>  aws_cognito_user_pool.chatbot<br> aws_cognito_user_pool_client.chatbot |
    | API の入口| aws_lambda_permission.api_gateway |
    | アプリの処理 | aws_lambda_function.chat |
    | 回答の生成 | aws_iam_role.chat_lambda <br> aws_iam_role_policy.chat_lambda_bedrock  <br> aws_iam_role_policy_attachment.chat_lambda_basic |
    | ログ | aws_cloudwatch_log_group.chat_lambda |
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
    |合計 | $43.46 |



- AI ツールを使った箇所と、自分で確かめた範囲：
- 気づき・疑問：

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方と、戻した結果：

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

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

- 片付けの状況：済 / 後で行う（予定の時期：　　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
