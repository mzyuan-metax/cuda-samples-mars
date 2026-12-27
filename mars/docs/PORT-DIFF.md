# 相对上游差异（12.1-mars 分支）

12.1-mars 分支 = 上游 v12.1 源码 + 最小侵入适配（14 文件：9 源码 + 5 Makefile）。
warp64 修复集与 11.6/12.8/13.2 线逐字节一致（跨分支 md5 核验），直接复用。

## 源码修复（9 文件）

| 文件 | 修复 | 类别 |
|---|---|---|
| `Samples/0_Introduction/simpleOccupancy/simpleOccupancy.cu` | warp64 归约/ occupancy 查询适配 | warp64 |
| `Samples/0_Introduction/simpleVoteIntrinsics/simpleVoteIntrinsics.cu` | vote 64-lane 等价重写 + 头守卫顺序 | warp64 + 头守卫 |
| `Samples/0_Introduction/simpleVoteIntrinsics/simpleVote_kernel.cuh` | vote kernel 64-lane 等价重写 | warp64 |
| `Samples/2_Concepts_and_Techniques/inlinePTX/inlinePTX.cu` | `%%laneid`/vabsdiff4 等内联 PTX → 可移植 C++ 等价 | asm 等价 |
| `Samples/2_Concepts_and_Techniques/shfl_scan/shfl_scan.cu` | shfl 扫描 warp64 重写（tiled_partition/64 位掩码） | warp64 |
| `Samples/4_CUDA_Libraries/MersenneTwisterGP11213/MersenneTwister.cpp` | 头守卫顺序（先 cuda_runtime.h/cuda.h）+ `curandCreateGeneratorHost` extern 声明（SDK curand 头缺口） | 头守卫 + SDK 声明缺口 |
| `Samples/4_CUDA_Libraries/conjugateGradientMultiDeviceCG/conjugateGradientMultiDeviceCG.cu` | asm/`l` 约束等价替代 + 头守卫顺序 | asm 等价 + 头守卫 |
| `Samples/5_Domain_Specific/MonteCarloMultiGPU/MonteCarlo_gold.cpp` | 头守卫顺序 + `curandCreateGeneratorHost` extern 声明 | 头守卫 + SDK 声明缺口 |
| `Samples/5_Domain_Specific/stereoDisparity/stereoDisparity_kernel.cuh` | vabsdiff4 SIMD asm → 逐字节绝对差 C++ 等价 | asm 等价 |

## 构建/链接修复（4 Makefile）

| 文件 | 修复 |
|---|---|
| `Samples/0_Introduction/simpleMPI/Makefile` | 链接闭包 `-lhccompiler -lruntime_cu -lsymbol_cu -lToolsExt_cu`（-L $(HPCC_PATH)/lib64）+ `-no-pie`（cu-bridge 设备桩非 PIC） |
| `Samples/4_CUDA_Libraries/MersenneTwisterGP11213/Makefile` | `-lcurand_static -lculibos` → `-lcurand`（SDK 无静态 curand/culibos 对应物） |
| `Samples/4_CUDA_Libraries/conjugateGradientMultiDeviceCG/Makefile` | 移除 `-ewp`（目标工具链不接受） |
| `Samples/6_Performance/LargeKernelParameter/Makefile` | `NVCCFLAGS -D__grid_constant__=` 空宏 |
| `Samples/4_CUDA_Libraries/cuSolverDn_LinearSolver/Makefile` | 移除 `-lnvJitLink`（SDK 无 libnvJitLink；样例源码未用任何 nvJitLink API，纯遗留链接标志。12.8/12.9/13.2 cmake 树无此标志、该样例均通过——12.1 make 树特有） |

## 平台补丁归属（mars-hpcc-sdk-patches 维护）

- **`__grid_constant__` 空宏**：此部分在平台补丁 `mars-hpcc-sdk-patches` 中维护
  （recipe `htcc-grid-constant-keyword`，GAPS #15；补丁族/版本分支 `sdk-3.10.2.6`，
  安装路径 `/opt/hpcc-patches`）。htcc 不识别 CUDA 11.7+ 的 kernel 参数限定符
  `__grid_constant__`（`unknown type name` 错误），但原生支持大 kernel 参数
  （>4KB，至 32KB），故以空宏吞掉关键字即可。本分支仅在 make 树接线点
  （LargeKernelParameter Makefile）引用该 recipe，不含补丁实现本体。
- **`<cuda/cmath>` 兼容头**（GAPS #14，补丁族 `mars-compat-headers`）：本线无样例使用，
  不适用；如后续版本线需要，同样在 `mars-hpcc-sdk-patches` 中维护。

## 上游文件保留/裁剪清单（12.1 线判断）

- **裁剪**：无。v12.1 全树无 .github/、.gitlab-ci.yml、.travis.yml、azure-pipelines、
  .pre-commit-config.yaml 等 CI/治理文件（计数 0），无需按零 CI 红线裁剪。
- **`.vscode/` 全部保留**（784 文件：c_cpp_properties/extensions/launch/tasks 各 196）：
  基线红线「上游源码原样、仅新增规范文档」，.vscode 属上游树内容；make 世代先例
  11.6 线保留全部 776 个；全树审计在 .vscode 在树状态下 AUDIT PASS（无禁串/凭据命中）。
  存量各线处置不一致（12.9 删 launch.json 留 567、13.2 留 378、main 0）且 12.9 无
  文档化判据，12.1 线不沿用无据裁剪。
- 上游 README.md 原位替换为十节规范版，原文备份 `mars/README.orig.md`（§6A.2）。

## 环境层修复（不入源码树，harness 承载）

- 兼容工具包 `bin/nvcc` 须为真实 cu-bridge 包装器（mock 探测版不产目标文件，
  make 树实证坑）；cucc 中间目录 `$HOME/_nvcc/` 可写。
- 运行编排：并发 ≤2；simpleIPC 永久跳过（运行致 GPU 掉线）；EXIT_WAIVED(2) 硬件豁免单列。
