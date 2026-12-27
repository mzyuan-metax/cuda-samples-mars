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

## 转支持记录

| 项名 | 初判日期/版本 | 转支持日期/版本 | 根因 | 适配方案 | 验证结果 | 提交 |
|---|---|---|---|---|---|---|
| stereoDisparity | 官方源码基线（vabsdiff4 asm 缺口，编译失败） | 2026-12-24 / 12.9-mars | vabsdiff4 SIMD asm 目标工具链不支持 + 长基准波动 | 逐字节绝对差 C++ 等价实现（适配增量提交） | 真机 run exit 0（复测稳定通过） | 12.9 分支增量提交 |

## mars/samples/ result.txt 缺位记录（2026-12-27）

- **事实**：各 demo 案例的运行结果文件 `result.txt` 全仓缺位——各分支
  `mars/samples/{vectorAdd,deviceQuery,matrixMul}/` 均仅含 `README.md` + `run.sh`，
  无已入库的 `result.txt`。抽查核实（2026-12-27，`git ls-tree` 全树扫描）：
  origin/main、origin/main-mars、origin/11.6、origin/11.6-mars、origin/12.1、
  origin/12.1-mars、origin/12.8、origin/12.9、origin/13.2、origin/13.2-mars
  同样全部缺位（12.1/12.8 线的 `bin/.../result.dat` 为上游二进制产物，与本项无关）。
- **规范依据**：`mars-hpcc-github` §6A.10——demo 案例一案例一文件夹，含可运行入口、
  输入数据与**运行结果**（结果文件记录一次真机运行的真实输出）；仓内声明：
  `mars/samples/README.md`（「每个案例文件夹含可运行入口（run.sh）、案例 README 与
  一次真机运行的真实结果（result.txt）」）、各案例 README（「预期输出见 result.txt
  （真机实测记录）」）、各案例 `run.sh`（`tee "$HERE/result.txt"` 落盘）。
- **状态**：待补——择机真机运行各案例 `run.sh` 生成并入库 `result.txt`；本次不
  真机重跑、不造文件（Boss 裁决 2026-12-27：记录在案，择机再生）。
- **影响面**：全仓各版本线（main/main-mars 与 11.6/12.8/12.9/13.2/12.1 双分支）；
  各案例 README 对「预期输出见 result.txt」的指向暂全线无实物兑现。
