#!/usr/bin/env python3
"""Generate four-state coverage reports (mars/reports/) for a cuda-samples branch.

States (mars-hpcc-github §5A):
  支持      build=pass & run=pass
  不支持    build=waived (upstream dep waiver) or build/run failure with a
            triaged hard-gap reason (reasons.json), incl. triaged source-level
            defects fixed on the adapted line (status=fixed)
  初判不支持 failure without a triaged reason (pending deep-dive)
  转支持    case failed on a previous version line but passes here

Usage: gen_reports.py <workdir> <branch> [--prev b1 b2 ...]
Writes <workdir>/reports_<branch>/cli-coverage.md (+ prints summary).
"""
import json, os, sys
from collections import Counter
from pathlib import Path

HARD_GAP_GROUPS = {"interop-gap", "toolchain-gap", "sdk-gap", "hw-cap",
                   "third-party-dep", "upstream-constraint", "perf-hang",
                   "timing", "windows-only", "headless"}


def load(workdir: Path, branch: str):
    override = os.environ.get("RESULTS_FILE")
    f = Path(override) if override else workdir / "analysis" / f"{branch}.jsonl"
    return {r["case"]: r for r in (json.loads(l) for l in f.read_text().splitlines() if l.strip())}


def main():
    workdir = Path(sys.argv[1]); branch = sys.argv[2]
    prev = sys.argv[3:]
    recs = load(workdir, branch)
    reasons = json.loads((workdir / "analysis" / "reasons.json").read_text())

    # previous-line results for 转支持 detection
    prev_fail = set()
    for p in prev:
        try:
            prev_fail |= {c for c, r in load(workdir, p).items()
                          if r.get("run") not in ("pass", None)}
        except FileNotFoundError:
            pass

    supported, unsupported, pending, converted = [], [], [], []
    for case, r in sorted(recs.items()):
        info = reasons.get(case, {})
        grp = info.get("group", "")
        b, run = r.get("build"), r.get("run")
        if b == "pass" and run == "pass":
            (converted if case in prev_fail else supported).append(case)
        elif b == "waived":
            unsupported.append((case, "上游依赖检查豁免（未编译）"))
        elif grp in HARD_GAP_GROUPS:
            unsupported.append((case, info.get("reason", "")[:160] or grp))
        elif info.get("status") == "fixed":
            # Triaged source-level defect fixed on the adapted line: a confirmed
            # gap on this branch with a known reason, not pending deep-dive.
            unsupported.append((case, info.get("reason", "")[:160] or
                                "源码级缺陷（适配分支已修复）"))
        elif b == "pass" and run in ("fail", "timeout"):
            unsupported.append((case, info.get("reason", "")[:160] or
                                ("运行超时（900s/300s 不收敛）" if run == "timeout" else "运行失败")))
        else:
            pending.append((case, str(r.get("build_note", ""))[:120]))

    total = len(recs)
    cov_n = len(supported) + len(converted)
    pct = f"{cov_n * 100.0 / total:.1f}%" if total else "-"
    L = []
    L.append(f"# CLI 覆盖四态清单（{branch}）\n")
    L.append(f"- case 总数：{total}")
    L.append(f"- 覆盖率 =（支持+转支持）/（支持+转支持+不支持）= {cov_n}/"
             f"{cov_n + len(unsupported)} = **{pct}**（初判不支持不计入分母）")
    L.append(f"- 支持 {len(supported)} ｜ 转支持 {len(converted)} ｜ 不支持 {len(unsupported)} ｜ "
             f"初判不支持 {len(pending)}\n")
    L.append(f"## 支持（{len(supported)}）\n")
    for c in supported:
        r = recs[c]
        L.append(f"- {c}：build+run 通过（run exit 0，{r.get('run_secs','?')}s）")
    if converted:
        L.append(f"\n## 转支持（{len(converted)}）\n")
        for c in converted:
            L.append(f"- {c}：⬆️ 前序版本线初判不支持，本版本实测通过（根因见 PORT-HISTORY 转支持记录）")
    L.append(f"\n## 不支持（{len(unsupported)}）\n")
    for c, why in unsupported:
        L.append(f"- {c}：{why}")
    if pending:
        L.append(f"\n## 初判不支持（待深挖，{len(pending)}）\n")
        for c, why in pending:
            L.append(f"- {c}：{why}")
    out = workdir / "reports" / "cli-coverage.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n")
    print(f"wrote {out}: supported={len(supported)} converted={len(converted)} "
          f"unsupported={len(unsupported)} pending={len(pending)}")


if __name__ == "__main__":
    main()
