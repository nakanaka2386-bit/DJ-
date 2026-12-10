# MUSE → GitHub → Windows djay

MUSEへの作業依頼と今後の相談は [連携方針](COLLABORATION.md) と [Issue #1](https://github.com/nakanaka2386-bit/DJ-/issues/1) を参照してください。

MUSE はこのディレクトリの `command.json` だけを更新します。自然言語の開始指示は `start-test`、中止指示は `stop` に変換し、対象ブランチにコミットします。毎回新しい UUID と現在の UTC 時刻を使います。

```json
{"id":"6f92b8e6-a12a-4f75-8d13-2c4e6194739a","action":"start-test","issued_at":"2026-12-10T18:00:00Z"}
```

上の日時は例です。受信側を起動し Ready が出たあと、新しい時刻でコミットしてください。コマンドの有効時間は2分です。公開リポジトリでは指示の履歴が公開されます。認証情報や個人情報をコマンドに含めないでください。これは最新1件の受け渡しです。短時間に連続してコミットすると途中の指示を取り逃すことがあります。

## Windows

1. Git for Windows と Python 3.11 以上を用意します。公開リポジトリの受信はログイン不要です。非公開リポジトリを使う場合は Git Credential Manager などでログインしてください。
2. 既存の AutoHotkey v2 テスト用スクリプトを起動し、2曲をデッキに入れて操作位置を登録します。開始キーは Ctrl+Alt+F8、中止キーは Ctrl+Alt+F9 です。
3. まず `py -3 relay.py nakanaka2386-bit/DJ- --branch main` で受信を試します。入力を送るには `--arm` を追加し、djay を手前に表示します。1回の起動につき開始は1回です。
4. Windows のコンソールで結果を確認します。hotkey sent は入力送信の記録です。再生状態は実機で確認してください。

GitHub 上のコードは定期取得だけで、自動実行しません。Windows から GitHub への結果書き戻しは未実装です。ローカルの Ctrl+Alt+F9 を優先してください。既存スクリプトのクロスフェード完了後は djay の再生ボタンで右デッキを停止してください。
