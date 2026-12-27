# 版本移植记录

| 日期 | 上游版本/基线 | SDK 版本 | 适配改动 | 性能优化项 | 验证结论 | 分支/tag |
|---|---|---|---|---|---|---|
| 2026-12-22 | 11.6 | 3.10.2.6 | warp64 扫描重写（shfl_scan）、vote 64-lane 等价、%%laneid/vabsdiff4 可移植化、头守卫顺序、curand 声明、MPI 链接闭包（9 文件） | — | 编译 148/205、运行 130/205 | 11.6 / 11.6-mars |
| 2026-12-22 | 12.8 | 3.10.2.6 | 环境层修复复用（头 flatten/mathlib/culibos/包装器） | — | 编译 134/189、运行 119/189 | 12.8 / 12.8-mars |
| 2026-12-22 | 13.2 | 3.10.2.6 | CTX 4 参→3 参、CUFFT 枚举守卫、UMP cudaMemLocation→4 参、dynlink extern "C" | — | 编译 133/188、运行 120/188 | 13.2 / 13.2-mars |
| 2026-12-22 | main | 3.10.2.6 | 同 13.2 修复集（幂等复用） | — | 编译 97/167、运行 88/167 | main / main-mars |
| 2026-12-24 | v12.9 | 3.10.2.6 | 基线（未适配）编译 131/188、运行 112/188；适配增量提交 8 组源码修复（shfl_scan warp64 重写、inlinePTX laneid、vote×2、occupancy、stereoDisparity、CGM asm、MonteCarlo 头序）+ 环境层（culibos 桩入 harness） | — | 编译 136/188、运行 120/188（覆盖率 63.8%，四态见 reports/cli-coverage.md） | 12.9（源码版）/ 12.9-mars（适配版） |
| 2026-12-25 | 全版本线 | 3.10.2.6 | 新规范落地：十节 README + mars/ 目录 + 四态报告 + 审计 ledger；双分支模型补全（12.9 源码版 + 12.9-mars 适配版）；main 中英双版 README + 全版本矩阵（新版本在前） | — | 10 分支全树审计 AUDIT PASS | 10 分支（11.6/12.8/12.9/13.2/main 各双分支） |

| 2026-12-25 | —（命名调整） | — | 分支/tag 更名：v12.9→12.9、v12.9-mars→12.9-mars（与 11.6/12.8/13.2 存量命名风格对齐，用户决定）；全树引用同步更新 | — | 双端分支/tag/Release 对齐核验 | 12.9 / 12.9-mars |
| 2026-12-27 | v12.1（755892b） | 3.10.2.6 | 基线（未适配）编译 137/207、运行 113/207；适配分支 12.1-mars 复用 11.6/12.8/13.2 线 warp64 修复集（逐字节一致）+ 4 处 Makefile 链接/标志修复 + `__grid_constant__` 空宏（平台补丁 `mars-hpcc-sdk-patches` recipe `htcc-grid-constant-keyword` 维护，make 树经 LargeKernelParameter Makefile 接线） | — | 适配后编译 145/207、运行 122/207（四态见 reports/cli-coverage.md） | 12.1 / 12.1-mars |

## 转支持记录

| 项名 | 初判日期/版本 | 转支持日期/版本 | 根因 | 适配方案 | 验证结果 | 提交 |
|---|---|---|---|---|---|---|
| stereoDisparity | 官方源码基线（vabsdiff4 asm 缺口，编译失败） | 2026-12-24 / 12.9-mars | vabsdiff4 SIMD asm 目标工具链不支持 + 长基准波动 | 逐字节绝对差 C++ 等价实现（适配增量提交） | 真机 run exit 0（复测稳定通过） | 12.9 分支增量提交 |
| MersenneTwisterGP11213 | 2026-12-27 / 12.1 基线（编译失败，初判不支持） | 2026-12-27 / 12.1-mars | helper_cuda.h 头守卫顺序（checkCudaErrors/findCudaDevice 未声明）+ curandCreateGeneratorHost 声明缺失 + -lcurand_static/-lculibos 链接失败 | 头文件包含顺序修正 + extern 声明补充 + 改 -lcurand（Makefile） | 真机 build+run 双 pass | 12.1-mars 分支导入提交 |
| inlinePTX | 2026-12-27 / 12.1 基线（编译失败，初判不支持） | 2026-12-27 / 12.1-mars | %%laneid 内联 PTX 目标工具链不支持 | 改 threadIdx.x % warpSize，CPU 参考按设备 warp 宽度校验 | 真机 build+run 双 pass | 12.1-mars 分支导入提交 |
| simpleMPI | 2026-12-27 / 12.1 基线（编译失败，初判不支持） | 2026-12-27 / 12.1-mars | 链接闭包缺失（cu-bridge 编译对象引用 hc* 运行时入口）+ mpicxx PIE 冲突 | -lhccompiler/-lruntime_cu/-lsymbol_cu/-lToolsExt_cu + -no-pie（Makefile） | 真机 build+run 双 pass（mpirun） | 12.1-mars 分支导入提交 |
| stereoDisparity | 2026-12-27 / 12.1 基线（编译失败，初判不支持） | 2026-12-27 / 12.1-mars | vabsdiff4 SIMD 视频指令内联汇编目标工具链不支持 | 逐字节绝对差可移植 C++ 等价实现（复用 11.6/12.8/13.2 线修复集，逐字节一致） | 真机 build+run 双 pass | 12.1-mars 分支导入提交 |
| shfl_scan | 2026-12-27 / 12.1 基线（运行失败） | 2026-12-27 / 12.1-mars | 64-lane warp 下 __shfl_up_sync 32 位掩码与硬编码 32 假设导致结果错误 | cooperative_groups tiled_partition<32> 重写（复用 warp64 修复集，逐字节一致） | 真机 run exit 0 | 12.1-mars 分支导入提交 |
| simpleOccupancy | 2026-12-27 / 12.1 基线（运行失败） | 2026-12-27 / 12.1-mars | 验证代码 i*i 有符号溢出（UB）在 clang 系前端下行为不一致 | 改无符号回绕比较（与内核位模式一致） | 真机 run exit 0 | 12.1-mars 分支导入提交 |
| simpleVoteIntrinsics | 2026-12-27 / 12.1 基线（运行失败） | 2026-12-27 / 12.1-mars | warp_size 硬编码 32 与 64-lane warp 不符；kernel3 __any_sync/__all_sync 32 位掩码仅观测低 32 lane | 查询设备属性 + 共享内存归约等价重写（复用 warp64 修复集，逐字节一致） | 真机 run exit 0 | 12.1-mars 分支导入提交 |
