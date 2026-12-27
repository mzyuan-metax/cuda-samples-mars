#!/usr/bin/env python3
"""Generate coverage markdown from harness result JSONLs + curated reasons.

Usage:
  python3 gen_readme.py <workdir> <tag> [<tag2> ...]

Reads:
  <workdir>/analysis/<tag>.jsonl        (harness results; copied from remote)
  <workdir>/analysis/reasons.json       (curated: case -> {status, reason, group})

Writes:
  <workdir>/analysis/readme_<tag>.md    (per-branch coverage section)
  <workdir>/analysis/summary.md         (all-tag summary table, newest first)
"""
import json, sys
from collections import defaultdict
from pathlib import Path

# Status vocabulary:
#   build=pass/fail/waived ; run=pass/fail/timeout/waived_runtime/not_built/skipped_upstream
# reasons.json per case: {"status": one of fixed|unsupported|hw-waive|toolchain-gap|
#   third-party-dep|windows-only|headless|timeout|known-issue, "reason": str, "group": str}

GROUP_ORDER = ["0_Introduction", "1_Utilities", "2_Concepts_and_Techniques",
               "3_CUDA_Features", "4_CUDA_Libraries", "5_Domain_Specific",
               "6_Performance", "7_libNVVM", "8_VirtualMarketplace"]


def load(workdir: Path, tag: str):
    f = workdir / "analysis" / f"{tag}.jsonl"
    recs = {}
    for line in f.read_text().splitlines():
        line = line.strip()
        if line:
            r = json.loads(line)
            recs[r["case"]] = r
    rf = workdir / "analysis" / "reasons.json"
    reasons = json.loads(rf.read_text()) if rf.exists() else {}
    return recs, reasons


def pct(a, b):
    return f"{a*100.0/b:.1f}%" if b else "-"


def case_sort(c):
    cat = c.get("category", "z")
    try:
        i = GROUP_ORDER.index(cat)
    except ValueError:
        i = 99
    return (i, c.get("case", ""))


def gen_tag_section(tag: str, recs: dict, reasons: dict) -> str:
    total = len(recs)
    bp = [c for c, r in recs.items() if r.get("build") == "pass"]
    bw = [c for c, r in recs.items() if r.get("build") == "waived"]
    bf = [c for c, r in recs.items() if r.get("build") == "fail"]
    rp = [c for c, r in recs.items() if r.get("run") == "pass"]
    rw = [c for c, r in recs.items() if r.get("run") == "waived_runtime"]
    rt = [c for c, r in recs.items() if r.get("run") == "timeout"]
    rf_ = [c for c, r in recs.items() if r.get("run") == "fail"]
    rs = [c for c, r in recs.items() if r.get("run") == "skipped_upstream"]

    L = []
    L.append(f"### `{tag}` 分支覆盖率\n")
    L.append(f"| 指标 | 数量 | 比例（分母={total}） |")
    L.append(f"|---|---|---|")
    L.append(f"| case 总数 | {total} | 100% |")
    L.append(f"| 编译通过 | {len(bp)} | {pct(len(bp), total)} |")
    L.append(f"| 上游豁免（缺依赖，未编译） | {len(bw)} | {pct(len(bw), total)} |")
    L.append(f"| 编译失败 | {len(bf)} | {pct(len(bf), total)} |")
    built = len(bp)
    L.append(f"| 运行通过 | {len(rp)} | {pct(len(rp), total)}（占已编译 {pct(len(rp), built)}） |")
    L.append(f"| 运行失败 | {len(rf_)} | {pct(len(rf_), total)} |")
    L.append(f"| 运行超时 | {len(rt)} | {pct(len(rt), total)} |")
    L.append(f"| 运行时硬件豁免（EXIT_WAIVED） | {len(rw)} | {pct(len(rw), total)} |")
    L.append("")

    # category breakdown
    L.append("**按类别统计**（编译通过 / case 数）：\n")
    cats = defaultdict(lambda: [0, 0, 0])  # built, total, runpass
    for c, r in recs.items():
        cat = r.get("category", "?")
        cats[cat][1] += 1
        if r.get("build") == "pass":
            cats[cat][0] += 1
        if r.get("run") == "pass":
            cats[cat][2] += 1
    L.append("| 类别 | case 数 | 编译通过 | 运行通过 |")
    L.append("|---|---|---|---|")
    for cat in sorted(cats, key=lambda x: (GROUP_ORDER.index(x) if x in GROUP_ORDER else 99, x)):
        b, t, rp_ = cats[cat]
        L.append(f"| {cat} | {t} | {b} | {rp_} |")
    L.append("")

    def names(cs):
        byc = defaultdict(list)
        for c in cs:
            byc[recs[c].get("category", "?")].append(c)
        out = []
        for cat in sorted(byc, key=lambda x: (GROUP_ORDER.index(x) if x in GROUP_ORDER else 99, x)):
            out.append(f"- **{cat}**（{len(byc[cat])}）：" + "、".join(sorted(byc[cat])))
        return out

    L.append(f"**编译通过清单**（{len(bp)}）：\n")
    L.extend(names(sorted(bp, key=lambda c: case_sort(recs[c]))))
    L.append("")
    L.append(f"**运行通过清单**（{len(rp)}）：\n")
    L.extend(names(sorted(rp, key=lambda c: case_sort(recs[c]))))
    L.append("")

    # unsupported / not-passed with reasons
    L.append(f"**不支持 / 未通过清单**（{len(bw)+len(bf)+len(rf_)+len(rt)+len(rw)+len(rs)}）：\n")
    L.append("| case | 类别 | 状态 | 原因 |")
    L.append("|---|---|---|---|")
    notpass = []
    for c in sorted(set(bw) | set(bf) | set(rf_) | set(rt) | set(rw) | set(rs),
                    key=lambda c: case_sort(recs[c])):
        r = recs[c]
        info = reasons.get(c, {})
        if r.get("build") == "waived":
            st = "上游豁免"
        elif r.get("build") == "fail":
            st = "编译失败"
        elif r.get("run") == "pass":
            st = "-"
            continue
        elif r.get("run") == "waived_runtime":
            st = "硬件豁免"
        elif r.get("run") == "timeout":
            st = "超时"
        elif r.get("run") == "skipped_upstream":
            st = "上游跳过"
        else:
            st = "运行失败"
        reason = info.get("reason", "")
        if not reason:
            reason = str(r.get("build_note", "") or r.get("note", ""))[:150]
        L.append(f"| {c} | {r.get('category','?')} | {st} | {reason} |")
    L.append("")
    return "\n".join(L)


def main():
    workdir = Path(sys.argv[1])
    tags = sys.argv[2:]
    sections = []
    summary_rows = []
    for tag in tags:
        recs, reasons = load(workdir, tag)
        if not recs:
            print(f"!! no data for {tag}", file=sys.stderr)
            continue
        sections.append(gen_tag_section(tag, recs, reasons))
        total = len(recs)
        bp = sum(1 for r in recs.values() if r.get("build") == "pass")
        rp = sum(1 for r in recs.values() if r.get("run") == "pass")
        summary_rows.append((tag, total, bp, pct(bp, total), rp, pct(rp, total),
                             pct(rp, bp)))
        out = workdir / "analysis" / f"readme_{tag}.md"
        out.write_text(gen_tag_section(tag, recs, reasons))
        print(f"wrote {out}")
    S = ["| 分支 | case 总数 | 编译通过 | 编译通过率 | 运行通过 | 运行通过率(总) | 运行通过率(已编译) |",
         "|---|---|---|---|---|---|---|"]
    for row in summary_rows:
        S.append(f"| `{row[0]}` | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} | {row[6]} |")
    (workdir / "analysis" / "summary.md").write_text("\n".join(S) + "\n")
    print("wrote", workdir / "analysis" / "summary.md")


if __name__ == "__main__":
    main()
