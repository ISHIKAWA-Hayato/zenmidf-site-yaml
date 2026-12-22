"""DFの写し（df_snapshot.py の CSV）を2つ比べ、増えた・消えた・変わった行を Markdown にまとめる。

Actions（df-snapshot.yml）が、写しの中身が変わった日に走らせて Issue にする。手元でも使える。

使い方:
  python tools/df_diff.py 前のフォルダ 今のフォルダ [--stations 駅一覧の出力先]

行は「シート × No × 駅名」で突き合わせる（三島【北口】のように No を共有する行は駅名で分ける）。
--stations を付けると、差分に出た駅を「所属会社<TAB>駅名」で書き出す（check_df.py --df-stations に渡す）。
"""
import argparse
import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_df import DF_SHEETS, df_rows, nfkc, norm_name, read_csv_dir  # noqa: E402


def val(v):
    """比べるための値（全角半角・空白の違いは無視）"""
    return " ".join(nfkc(v).split()) if v is not None else ""


def raw(v):
    """表示する値（DFの表記のまま。改行は空白にする）"""
    return " ".join(str(v).split()) if v is not None else ""


def keyed(sheets):
    """{シート: {キー: 行}}。キーは (No, 駅名)、同じキーが続くときは連番を足す"""
    out = collections.defaultdict(dict)
    for sheet, d in df_rows(sheets):
        base = (d["_no"], norm_name(d.get("駅名")))
        k, n = base, 1
        while k in out[sheet]:
            n += 1
            k = (*base, n)
        out[sheet][k] = d
    return out


def label(d):
    return f"No.{d['_no']} {raw(d.get('所属会社'))} {raw(d.get('駅名'))}"


def short(s, n=40):
    return s if len(s) <= n else s[: n - 1] + "…"


def clip(path, limit=60000):
    """Issue の本文の上限（65,536 文字）に収まるよう切る（Actions 用）"""
    p = pathlib.Path(path)
    s = p.read_text(encoding="utf-8")
    if len(s) > limit:
        s = s[:limit]
        s += ("\n```" if s.count("```") % 2 else "") + "\n\n…（長すぎるので途中で切りました。全体は Actions の実行結果の Summary にあります）\n"
        p.write_text(s, encoding="utf-8")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--clip":
        return clip(sys.argv[2])
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--stations", help="差分に出た駅の一覧（所属会社<TAB>駅名）の出力先")
    a = ap.parse_args()

    old, new = keyed(read_csv_dir(a.old)), keyed(read_csv_dir(a.new))
    lines, touched, counts = [], set(), collections.Counter()
    for sheet in DF_SHEETS:
        o, n = old.get(sheet, {}), new.get(sheet, {})
        added = [n[k] for k in n if k not in o]
        removed = [o[k] for k in o if k not in n]
        changed = []
        for k in n.keys() & o.keys():
            cols = [c for c in dict.fromkeys([*o[k], *n[k]]) if c != "_no" and val(o[k].get(c)) != val(n[k].get(c))]
            if cols:
                changed.append((n[k], [f"{c}「{short(raw(o[k].get(c)))}」→「{short(raw(n[k].get(c)))}」" for c in cols]))
        if not (added or removed or changed):
            continue
        counts.update({"追加": len(added), "削除": len(removed), "変更": len(changed)})
        lines.append(f"\n### {sheet}")
        for title, rows in (("追加", added), ("削除", removed)):
            if rows:
                lines.append(f"**{title}**（{len(rows)}）")
                lines += [f"- {label(d)}" for d in rows]
        if changed:
            lines.append(f"**変更**（{len(changed)}）")
            changed.sort(key=lambda x: x[0]["_no"])
            lines += [f"- {label(d)}：" + "、".join(cs) for d, cs in changed]
        for d in added + removed + [d for d, _ in changed]:
            touched.add((val(d.get("所属会社")), val(d.get("駅名"))))

    if not lines:
        print("差分なし")
    else:
        print(f"追加 {counts['追加']} 行・削除 {counts['削除']} 行・変更 {counts['変更']} 行（{len(touched)} 駅）")
        print("\n".join(lines))
    if a.stations:
        pathlib.Path(a.stations).write_text("".join(f"{c}\t{s}\n" for c, s in sorted(touched)), encoding="utf-8")


if __name__ == "__main__":
    main()
