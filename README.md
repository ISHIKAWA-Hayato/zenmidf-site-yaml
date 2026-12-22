<div align="center">

# 全国マルス情報データファイル

**zenmidf.jp の駅別ページを、駅データ（YAML）から生成して公開するリポジトリ**

[![サイト](https://img.shields.io/badge/site-zenmidf.jp-2b6cb0)](https://www.zenmidf.jp)
[![公開](https://github.com/ISHIKAWA-Hayato/zenmidf-site-yaml/actions/workflows/deploy.yml/badge.svg)](https://github.com/ISHIKAWA-Hayato/zenmidf-site-yaml/actions/workflows/deploy.yml)
[![駅データ](https://img.shields.io/badge/data-CC%20BY--NC%204.0-lightgrey)](LICENSE.md)

[収録状況](#収録状況) ・ [しくみ](#しくみ) ・ [編集に参加する](#編集に参加する) ・ [手元で動かす](#手元で動かす) ・ [フォルダ構成](#フォルダ構成) ・ [ライセンス](#ライセンス)

</div>

---

JR 6社と私鉄・三セクの駅ごとに、窓口・営業時間・券売機・マルス端末の設置状況を 1駅1ファイルの YAML で持ち、テンプレートからページを作って自動で公開します。

> [!IMPORTANT]
> **このリポジトリが駅別ページの正本です。** サーバー上の HTML を FTP で直接直しても、次の公開で上書きされます。

## 収録状況

<sub>2026-12-01 時点</sub>

| 会社 | フォルダ | 駅数 |
|---|---|--:|
| JR北海道 | [`01-Hokkaido`](data/01-Hokkaido) | 96 |
| JR東日本 | [`02-East-Japan`](data/02-East-Japan) | 761 |
| JR東海 | [`03-Central-Japan`](data/03-Central-Japan) | 153 |
| JR西日本 | [`04-West-Japan`](data/04-West-Japan) | 252 |
| JR四国 | [`05-Shikoku`](data/05-Shikoku) | 36 |
| JR九州 | [`06-Kyushu`](data/06-Kyushu) | 204 |
| 私鉄・三セク 9社 | [`99-Others`](data/99-Others) | 63 |
| **計** | | **1,565** |

## しくみ

```mermaid
flowchart LR
    A["駅データを直す<br/>data/*.yaml"] --> B["PR"]
    B --> C{"PR の確認<br/>（build）"}
    C -- 通過 --> D["代表が承認<br/>してマージ"]
    D --> E["Actions<br/>生成"]
    E --> F[("ロリポップ<br/>zenmidf.jp")]
    P["駅写真<br/>共有ドライブ「受付」"] -- GAS・1時間おき --> Q["inbox/"]
    Q --> E
```

- **`main` は保護されています。** PR・承認1件・確認「build」の通過が必須で、強制 push と削除はできません
- **駅写真** は `inbox/` に届くと、Actions が 800×600 の PNG にして駅データの `画像:` も直し、そのまま公開します。名前がない写真も位置情報・OCR で駅を当てます

## 編集に参加する

| やりたいこと | 読むもの |
|---|---|
| 駅データの書き方・決まりごと（AI に頼むときも） | [`AGENTS.md`](AGENTS.md) |
| PR の出し方・まとめ方 | [`docs/pr-guide.md`](docs/pr-guide.md) |
| 駅写真の送り方・ファイル名のルール | [`docs/images-guide.md`](docs/images-guide.md) |

> [!TIP]
> PR は1ファイルごとではなく、**1回の報告分をまとめて1つ** にしてください。

## 手元で動かす

```sh
pip install pyyaml jinja2 beautifulsoup4 html5lib pillow openpyxl
python tools/build.py        # data/ → dist/ に生成（Actions と同じもの）
```

<details>
<summary><b>道具の一覧</b></summary>

| コマンド | 内容 |
|---|---|
| `python tools/build.py` | `data/` から `dist/` に生成 |
| `python tools/check_df.py --changed` | origin/main から変えた駅を DF と照合（`-s 駅ID`、`-c 会社フォルダ`、`--missing` で未実装の駅も） |
| `python tools/import_images.py` | `inbox/` の写真を取り込む（ふだんは Actions が動かす） |
| `python tools/make_coords.py <N02のzip>` | 国土数値情報から駅の座標表 `data/_coords.csv` を作る（写真の駅の自動判定用） |
| `python tools/html2yaml.py <駅ページのフォルダ> <出力フォルダ>` | 旧 HTML の駅ページ → 駅データ |
| `python tools/index2yaml.py <一覧HTML> <駅データフォルダ> <会社コード> <アイコン規則YAML>` | 旧 HTML の会社一覧 → `_index.yaml` |
| `python tools/compare.py <元HTMLのフォルダ> <dist の会社フォルダ>` | 元ページと生成ページの `<main>` を見た目の単位で比較 |
| `python tools/fetch_live.py <出力フォルダ> <会社フォルダ>...` | 本番の駅別ページを会社ごとに取ってくる（compare.py で見比べるとき） |

</details>

<details>
<summary><b>DF スプレッドシートとの照合</b></summary>

DF は Actions（`df-snapshot.yml`）が毎日 3:17 に落として、照合に使うシートだけを CSV にし、`df-snapshot` ブランチに置いています（中身が変わった日だけコミット。main とは無関係で、サイトの公開には使いません）。中身が変わった日は、前回との差分（増えた・消えた・変わった行）と、その駅の YAML との食い違いを Issue「DF の変更 日付」に立てます（`tools/df_diff.py`）。`check_df.py` は照合のたびにこのブランチを取ってきて読むので、手元に何かを置く必要はありません。手元に落とした DF で照合したいときは `--xlsx zenmidf.xlsx` を付けます。

`check_df.py` は駅×シート単位で、設備の有無・機種・端末数・営業時間・営業形態・駅員配置・廃止済／掲載外との矛盾を報告します。YAML もシートも書き換えません。私鉄・三セクの自社 POS は DF の対象外なので照合しません。

新しい駅の実装や大きな変更のあとに使います。

</details>

## フォルダ構成

```
data/
├── 01-Hokkaido/ … 06-Kyushu/   JR各社：1駅1ファイル ＋ 一覧 _index.yaml ＋ images/（駅写真）
├── 99-Others/                   私鉄・三セク（会社フォルダを足すと入口ページ _portal.yaml に並ぶ。
│                                入口での会社名は各社 _index.yaml の 入口表示名 で変えられる）
└── _coords.csv                  写真の駅判定用の座標表
pages/          ホーム・About US・サポート・DF検索などトップ階層のページ（本文は HTML のまま、
                メニューだけ site.yaml から入る。images/ に置いた画像はサーバーの html/images/ へ）
templates/      ページの型（base 共通の外枠／station 駅／company 会社一覧／portal 入口）
site.yaml       メニュー・サイト名など全ページ共通の設定
inbox/          駅写真の受け口（取り込めなかったものは _error/ に理由付きで残る）
tools/          生成・照合・変換の道具
gas/            共有ドライブ → inbox/ の GAS（GAS 側に貼って使う控え）
docs/           手引き
original/       JR四国の YAML 化のときに比較に使った公開中ページ（2026-11-09時点）
.github/        PR の確認（check.yml）・公開（deploy.yml）・DF の写しの取得（df-snapshot.yml）
```

`dist/`（生成結果）と、手元に落とした `zenmidf.xlsx` は GitHub には送りません。

<details>
<summary><b>運用メモ（代表・管理者向け）</b></summary>

### 作業の前に必ず pull
GAS（駅写真の送信）と Actions（写真の取り込み結果）は、代表のトークンで `main` に直接コミットします。Actions が使うのは Secrets の `WRITEBACK_TOKEN`（このリポジトリの Contents 読み書きだけの、期限付きのトークン）。期限が切れたら作り直して Secrets を入れ替えます。`main` の保護（ルールセット「main の保護」）を迂回できるのは代表だけです。

### 会社を増やすとき
1. 旧 HTML を `html2yaml.py` で駅データに、`index2yaml.py` で `_index.yaml` に変換（アイコン規則は既存の会社を参考に。機種で分けるなら5つ目の要素）
2. `build.py` で生成し、`compare.py` で元ページと全ページ比較。食い違いは「直す」か「意図した変更として記録する」かを決める
3. `check_df.py` の会社対応表（DF の「所属会社」→ フォルダ）に足す
4. 他社の一覧からその会社の駅へのリンクがあれば `{他社駅: <会社フォルダ>/<駅ID>}` に置き換える
5. 以後その会社のページは旧フォルダで直さない

### 関連する手引き
- [`docs/deploy-guide.md`](docs/deploy-guide.md) … 自動アップロードの設定・FTP パスワードを変えたとき・戻し方
- [`docs/migration-log.md`](docs/migration-log.md) … 旧 HTML から切り替えたときの検証記録（2026-11-16 に全社が YAML 管理に）

</details>

## ライセンス

| 部分 | 扱い |
|---|---|
| 駅データ（`data/` の YAML・CSV） | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.ja)：出典を示し、非営利なら再利用可 |
| 駅写真 | 著作権は撮影者。転載には撮影者の許諾が必要 |
| コード・テンプレート・ページ・デザイン | 対象外（著作権は運営チーム） |

詳しくは [`LICENSE.md`](LICENSE.md)、サイトの[利用規約](https://www.zenmidf.jp/terms.html)・[プライバシーポリシー](https://www.zenmidf.jp/privacy.html)を見てください。写真の提供条件も利用規約にあります。

<div align="center"><sub>© 全国マルス情報データファイル（zenmidf）運営チーム</sub></div>
