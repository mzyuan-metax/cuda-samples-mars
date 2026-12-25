# cuda-samples-mars

[English](README.md)

## 1. 概述

NVIDIA [cuda-samples](https://github.com/NVIDIA/cuda-samples) 是 CUDA 编程的官方示例集：
覆盖从基础（vectorAdd、deviceQuery）到高级主题（cuBLAS/cuFFT/NPP 库用法、协作组、纹理/表面、
IPC、图启动、性能基准）的可编译示例与参考实现，是 CUDA 功能面的事实标准测试集。

本仓库将其适配到 **Mars HTHPCC** 软件栈（htcc 编译器 + cu-bridge CUDA 兼容层 + Mars GPU），
逐 case 执行编译与运行覆盖测试；各分支 README 记录覆盖率与不支持清单。

> 上游源：[NVIDIA/cuda-samples](https://github.com/NVIDIA/cuda-samples)
> （BSD 3-Clause，见 [LICENSE](LICENSE)）。

**版本**（全版本矩阵，新版本在前）：

| Branch pair | Upstream | Compile (base→mars) / Run (base→mars) | Highlights |
|---|---|---|---|
| main / main-mars | master (latest) | 72→97 / 64→88 | upstream master line; bilingual README + full matrix |
| 13.2 / 13.2-mars | v13.2 | 89→133 / 80→120 | CUDA-13 API surface; CTX/CUFFT/UMP/dynlink fixes |
| v12.9 / v12.9-mars | v12.9 | 131→136 / 112→120 | zero-patch baseline; warp64 + env-layer fixes |
| 12.8 / 12.8-mars | v12.8 | 106→134 / 94→119 | env-layer fixes reused; CUFFT family |
| 11.6 / 11.6-mars | v11.6 | 142→148 / 121→130 | Makefile tree; 9 source fix groups |

## 2. 特性

**支持**：
- CUDA 运行时 API 核心面（设备/流/事件/内存/内核启动）经 cu-bridge 兼容层运行于 Mars GPU
- 库示例：cuBLAS（hcBLAS 后端）、cuRAND（hcRAND）、cuFFT（hcFFT）、稠密 cuSolver（hcSolver）、
  NPP（兼容库），按 SDK 兼容面工作
- 语言/编程模型特性：共享内存、warp 级原语（适配 64-lane warp 语义）、协作组
  （`tiled_partition`）、纹理/表面、UM/zero-copy、streams/events、C++11/14/17

**不支持 / 已知限制**（逐 case 清单与原因见 `mars/reports/`）：
- 图形 API 互操作示例（Direct3D*、OpenGL*、GLES、EGL、Vulkan）：平台无显示环境/相应栈
- 动态并行（CDP）、PTX JIT / NVRTC 驱动模块加载、`-ptx` 生成：目标工具链缺口
- cuSolver 稀疏（`cusolverSp*`）、libNVVM 系列：SDK 兼容层缺口
- 依赖第三方库的示例（FreeImage、NvSci、Vulkan loader）：平台未提供
- cuDLA（无 DLA 硬件）、cuHook（上游 glibc 约束）、硬件特性自豁免样例

## 3. 功能

- 逐 case 编译 + 运行（本分支 167 个可测示例），失败逐 case 隔离
- 编译：97/167 通过（58.1%）
- 运行：88/167 真机干净通过（总口径 52.7%，已编译口径 90.7%）；
  四态逐项清单：`mars/reports/cli-coverage.md`
- 分支内容：Mars-adapted sources (minimal-invasion fix set)

## 4. 提示词

```text
检测 Mars HTHPCC SDK（/opt/hpcc）与 GPU；导出 cu-bridge 环境（nvcc → cucc → htcc）；
编译单个示例：cmake -S Samples/0_Introduction/vectorAdd -B build -G Ninja &&
cmake --build build；运行：./build/vectorAdd
```

完整提示词与约束：[mars/PROMPT.md](mars/PROMPT.md)。

## 5. 编译

```bash
source mars/scripts/env.sh.example
python3 mars/tests/harness.py build <tree-root> main-mars --jobs 5
```

详见：[mars/QUICK_START.md](mars/QUICK_START.md)。

## 6. 验证

```bash
python3 mars/tests/harness.py run <tree-root> main-mars --jobs 2 --timeout 300
python3 mars/tests/harness.py agg main-mars
```

详见：[mars/QUICK_START.md](mars/QUICK_START.md)。

## 7. 运行（Demo）

```bash
cd Samples/0_Introduction/vectorAdd && ./vectorAdd   # 预期：Test PASSED
```

Demo 案例：[mars/samples/README.md](mars/samples/README.md)。

## 8. Requirements

- 硬件：Mars GPU
- 软件：HTHPCC SDK ≥ 3.10.2（含 cu-bridge 工具链）；gcc/g++；CMake + Ninja
- 关键依赖：

| 组件 | 版本 |
|---|---|
| HTHPCC SDK（cu-bridge、htcc） | ≥ 3.10.2 |
| cmake / ninja | 任意近期版本（实测 4.x） |

依赖单一事实源：[mars/DEPS.md](mars/DEPS.md)；安装脚本：
[mars/scripts/install_deps.sh](mars/scripts/install_deps.sh)。

## 9. Release 情况

按 tag 发布（见 [Releases](../../releases)）；上游许可 BSD 3-Clause（见 [LICENSE](LICENSE)）。

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.
