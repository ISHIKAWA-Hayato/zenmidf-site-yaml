# DF の写し（自動）

このブランチは Actions（`.github/workflows/df-snapshot.yml`）が毎日書き換える。手で直さない。

- 中身：公開スプレッドシート（DF）のうち、`tools/check_df.py` が照合に使うシートの値だけを CSV にしたもの
- 使い方：`python tools/check_df.py` が照合のたびにこのブランチを取ってきて読む
- 中身が変わった日だけコミットされるので、コミットの差分が「DF のどこが変わったか」になる
- サイトの生成・公開には使っていない（main とは無関係）
