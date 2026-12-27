# AGENTS.md — cuda-samples-mars（12.1）

## 1. 仓库概述

- 项目：NVIDIA cuda-samples 的 Mars HTHPCC 适配与全 case 编译/运行覆盖测试。
- 上游：[NVIDIA/cuda-samples](https://github.com/NVIDIA/cuda-samples)（BSD 3-Clause）。
- 目标栈：Mars HTHPCC（htcc + cu-bridge CUDA 兼容层 + hc_runtime），Mars GPU。
- 分支拓扑：双分支模型：`<ver>`（上游源码原样）+ `<ver>-mars`（适配修复）；main/main-mars 为上游 master 线（最新）。
- 本分支：`12.1`（上游源码原样，仅文档/目录规范文件新增）。

## 2. 迁移规则与工具

- 适配原则见 `mars-hpcc-cuda-samples` 技能（warp64、头守卫顺序、asm 等价、链接闭包）。
- 本分支源码补丁：无（上游原样）。
- 测试工具：`mars/tests/harness.py`（enumerate/build/run/agg）+ `gen_reports.py`（四态清单）。

## 3. 目录结构

- `Samples/`：上游示例源码（原始结构，make 树：逐 sample 目录 Makefile）。
- `Common/`：示例公共辅助头。
- `mars/`：移植工程资产（README/QUICK_START/ENV/PROMPT/DEPS/docs/reports/tests/scripts/samples）。
- 上游文件保留/裁剪：无 CI/治理文件需裁剪（v12.1 计数 0）；`.vscode/` 全部保留
  （784 文件，上游原样，与 11.6 线一致；判断与理由见 mars/docs/PORT-DIFF.md）。

## 4. 构建指南

环境：`mars/scripts/env.sh.example`（HPCC_PATH / CUDA_PATH / cu-bridge 包装器 /
HTCC_TOOLCHAIN_PROGRAM_TIMEOUT）。逐 sample 独立 make（失败隔离）；
编译并发 ≤5、运行并发 ≤2（对齐 2 卡）。make 树前提：兼容工具包 `CUDA_PATH/bin/nvcc`
须为真实 cu-bridge 包装器（nvcc→cucc→htcc），mock 探测版 nvcc 不产目标文件
（11.6 线实证坑）。细节与踩坑见 §5 与 `mars/QUICK_START.md`。

## 5. 已知问题与规避

见 `mars/docs/KNOWN-ISSUES.md`（现象→根因→规避→状态）。

## 6. 验证状态

### 测试覆盖明细

- 编译 137/207（66.2%）；运行 113/207（54.6%，已编译口径 82.5%）。
- 四态清单：`mars/reports/cli-coverage.md`；复现 runner：`mars/tests/`。

### 审计记录

| 日期 | 场景 | 对象 | 结论 | 命中/误报定性 | 处理 |
|---|---|---|---|---|---|
| 2026-12-27 | 推送前全树审计 | 12.1 | AUDIT PASS | 零真命中（禁串/CI/运维/GPU 型号/SDK 版本全过） | ledger：本表 + mars-hpcc-agents CHANGELOG |

## 7. 已知限制/边界

见 `mars/reports/cli-coverage.md` 不支持清单与 `mars/docs/KNOWN-ISSUES.md`。

## 8. 相关技能

`mars-hpcc-cuda-samples`、`mars-hpcc-github`、`mars-hpcc-offline-build`、
`mars-hpcc-audit`、`mars-hpcc-dev-cpp`、`mars-hpcc-dev-libraries`。
