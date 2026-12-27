# AGENTS.md — cuda-samples-mars（main）

## 1. 仓库概述

- 项目：NVIDIA cuda-samples 的 Mars HTHPCC 适配与全 case 编译/运行覆盖测试。
- 上游：[NVIDIA/cuda-samples](https://github.com/NVIDIA/cuda-samples)（BSD 3-Clause）。
- 目标栈：Mars HTHPCC（htcc + cu-bridge CUDA 兼容层 + hc_runtime），Mars GPU。
- mars 版本标识：`cuda-samplesmain-hpcc3.10.2.6`。
- 分支拓扑：main/main-mars 为上游 master 线（最新）；双分支模型同各版本线。
- 本分支：`main`（上游源码原样，仅文档/目录规范文件新增）。

## 2. 迁移规则与工具

- 适配原则见 `mars-hpcc-cuda-samples` 技能（warp64、头守卫顺序、asm 等价、链接闭包）。
- 本分支源码补丁：无（上游原样）。
- 测试工具：`mars/tests/harness.py`（enumerate/build/run/agg）+ `gen_reports.py`（四态清单）。

## 3. 目录结构

- `Samples/` 或 `cpp/`：上游示例源码（原始结构）。
- `Common/`：示例公共辅助头。
- `mars/`：移植工程资产（README/QUICK_START/ENV/PROMPT/DEPS/docs/reports/tests/scripts/samples）。

## 4. 构建指南

环境：`mars/scripts/env.sh.example`（HPCC_PATH / CUDA_PATH / cu-bridge 包装器 /
HTCC_TOOLCHAIN_PROGRAM_TIMEOUT）。逐 sample 独立 configure+build（失败隔离）；
编译并发 ≤5、运行并发 ≤2（对齐 2 卡）；htcc 线程经 `--threads=4` 限流。
细节与踩坑见 §5 与 `mars/QUICK_START.md`。

## 5. 已知问题与规避

见 `mars/docs/KNOWN-ISSUES.md`（现象→根因→规避→状态）。

## 6. 验证状态

### 测试覆盖明细

- 编译 72/167（43.1%）；运行 64/167（已编译口径 88.9%）。
- 四态清单：`mars/reports/cli-coverage.md`；复现 runner：`mars/tests/`。
- **口径注记（2026-12-27）**：上述数字与 `mars/reports/cli-coverage.md`（64/123）
  均为**早期 harness 世代口径**，已过时；最新口径见 `main-mars` 分支现行报告
  （2026-12-27 实读 origin/main-mars：四态覆盖率 91/146 = 54.5%，编译 100/167，
  运行 91/167、已编译口径 91.0%）。「择机再生」待办登记于
  `mars/docs/KNOWN-ISSUES.md`。

### 审计记录

| 日期 | 场景 | 对象 | 结论 | 命中/误报定性 | 处理 |
|---|---|---|---|---|---|
| 2026-12-25 | 推送前全树审计 | main | AUDIT PASS | 零真命中（禁串/CI/运维/GPU 型号/SDK 版本全过） | ledger：本表 + mars-hpcc-agents CHANGELOG |
| 2026-12-27 | 推送前全树审计 | main（版本矩阵增量） | AUDIT PASS | 零真命中（禁串/CI/运维/GPU 型号/SDK 版本全过） | ledger：本表 + mars-hpcc-agents CHANGELOG |

## 7. 已知限制/边界

见 `mars/reports/cli-coverage.md` 不支持清单与 `mars/docs/KNOWN-ISSUES.md`。

## 8. 相关技能

`mars-hpcc-cuda-samples`、`mars-hpcc-github`、`mars-hpcc-offline-build`、
`mars-hpcc-audit`、`mars-hpcc-dev-cpp`、`mars-hpcc-dev-libraries`。
