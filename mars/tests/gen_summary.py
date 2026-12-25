#!/usr/bin/env python3
"""Generate the all-branch summary table (newest version first) for main README."""
import json
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ORDER = ["v12.9", "main", "main-mars", "13.2", "13.2-mars",
         "12.8", "12.8-mars", "11.6", "11.6-mars"]


def pct(a, b):
    return f"{a*100.0/b:.1f}%" if b else "-"


def main():
    rows = ["| 分支 | case 总数 | 编译通过 | 编译通过率 | 运行通过 | 运行通过率(总) | 运行通过率(已编译) |",
            "|---|---|---|---|---|---|---|"]
    for tag in ORDER:
        f = WORK / "analysis" / f"{tag}.jsonl"
        if not f.exists():
            rows.append(f"| `{tag}` | - | - | - | - | - | - |")
            continue
        recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        total = len(recs)
        bp = sum(1 for r in recs if r.get("build") == "pass")
        rp = sum(1 for r in recs if r.get("run") == "pass")
        rows.append(f"| `{tag}` | {total} | {bp} | {pct(bp,total)} | {rp} | {pct(rp,total)} | {pct(rp,bp)} |")
    out = WORK / "analysis" / "summary-all.md"
    out.write_text("\n".join(rows) + "\n")
    print(out.read_text())


if __name__ == "__main__":
    main()
