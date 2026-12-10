# Turntables

WindowsのChromeまたはEdgeで使う、2デッキのターンテーブル試作です。GitHubをCodex、Claude Code、MUSEの共有作業場所にします。既存のdjay操作の調査は [Issue #2](https://github.com/nakanaka2386-bit/DJ-/issues/2) にあります。

## 試作を起動する

1. リポジトリを取得して `turntables` フォルダを開きます。
2. Pythonが使えるWindows環境で `py -3 -m http.server 8000 --bind 127.0.0.1` を実行し、ブラウザで `http://127.0.0.1:8000` を開きます。
3. ミックスに使える手元の音源を左右に読み込みます。再生・曲頭への移動、BPM入力・タップ計測、Bのテンポ調整、クロスフェード、全停止を試せます。拍位相やキーの自動同期は開発対象です。

## チームと進め方

- **Codex / PM**：到達条件と優先順位を決め、Issue・PRのやり取りをまとめ、実機結果を確認します。
- **Claude Code / エンジニア**（[Issue #3](https://github.com/nakanaka2386-bit/DJ-/issues/3)）：ターンテーブルの音声エンジン、拍位置・キュー、AIからの操作口、復旧・全停止とテストを実装します。
- **MUSE / DJ・情報収集**（[Issue #4](https://github.com/nakanaka2386-bit/DJ-/issues/4)）：Apple Musicで選曲し、曲のバージョン、カタログID、曲順、推定または実測のBPM・キー、キュー候補、つなぎ方を提案します。未確認の値は空欄にし、根拠を添えます。

最初の到達点は、左右2曲の読み込み、再生、テンポと拍位置の調整、クロスフェード、両デッキの停止です。MUSEのセット案を構造化し、Claude Codeが安全に再生できるアプリ操作を実装します。テストが通ったら30分セットと自然言語からの開始へ進みます。議論はGitHub Issue、実装はIssueを参照するPRに残します。

## Apple Music

初回候補は、日本向けApple Musicカタログで確認した OXIS「Flounder」と ear「Ceremony」です。選曲に使うカタログと、アプリでミックスに使う音源にはそれぞれ利用条件があります。Apple Musicの楽曲をデッキで同時再生し、テンポや音量を加工できるかは、公式APIと利用条件の検証事項です。条件を満たす公式手段が確認できるまで、試作は利用可能なローカル音源で実機を検証します。

追加費用は0円。課金やトライアルを開始せず、Apple Musicや他サービスのDRM・機能制限を回避しません。公開GitHubには音源、認証情報、個人情報を載せません。
