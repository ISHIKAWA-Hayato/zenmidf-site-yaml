"""DF（公開スプレッドシート）の xlsx から、照合に使うシートだけを CSV にする。

Actions（.github/workflows/df-snapshot.yml）が毎日、DF を xlsx で落としてこれを走らせ、
出来た CSV を df-snapshot ブランチに置く（中身が変わったときだけコミット）。check_df.py はそれを読む。

xlsx をそのまま置かないのは、落とすたびにバイト列が変わって毎日コミットが積もるため。
CSV なら中身が同じなら差分が出ず、DF のどこが変わったかも git の履歴で読める。

使い方: python tools/df_snapshot.py zenmidf.xlsx 出力先フォルダ
"""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_df import DF_SHEETS, read_xlsx  # noqa: E402

README = """# DF の写し（自動）

このブランチは Actions（`.github/workflows/df-snapshot.yml`）が毎日書き換える。手で直さない。

- 中身：公開スプレッドシート（DF）のうち、`tools/check_df.py` が照合に使うシートの値だけを CSV にしたもの
- 使い方：`python tools/check_df.py` が照合のたびにこのブランチを取ってきて読む
- 中身が変わった日だけコミットされるので、コミットの差分が「DF のどこが変わったか」になる
- サイトの生成・公開には使っていない（main とは無関係）
"""


def cell(v):
    return "" if v is None else str(v)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if src.read_bytes()[:2] != b"PK":
        sys.exit(f"{src} は xlsx ではありません（共有設定が変わってログイン画面が返ってきた可能性）")
    sheets = read_xlsx(src)
    missing = [sh for sh in DF_SHEETS if sh not in sheets]
    if missing:
        sys.exit(f"シートがありません: {'、'.join(missing)}（DF のシート名が変わった？ check_df.py の DF_SHEETS も直す）")
    out.mkdir(parents=True, exist_ok=True)
    for sh in DF_SHEETS:
        rows = [[cell(v) for v in r] for r in sheets[sh]]
        while rows and not any(rows[-1]):          # 末尾の空行を落とす
            rows.pop()
        width = max((i + 1 for r in rows for i, v in enumerate(r) if v), default=0)
        rows = [r[:width] for r in rows]           # どの行でも空の右端の列を落とす
        with open(out / f"{sh}.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print(f"{sh}: {len(rows)} 行 × {width} 列")
    (out / "README.md").write_text(README, encoding="utf-8")


if __name__ == "__main__":
    main()
