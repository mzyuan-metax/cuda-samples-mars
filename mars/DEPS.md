# 依赖清单（单一事实源）

| 依赖 | 版本/口径 | 说明 |
|---|---|---|
| HTHPCC SDK | ≥ 3.10.2 | cu-bridge 编译链 + hc* 运行时/库 |
| gcc/g++ | 11.x（宿主） | host 编译 |
| CMake | ≥ 3.20（4.x 实测） | 逐 sample 工程 |
| Ninja | 1.11+ | 构建后端 |
| Python 3 | ≥3.10 | harness 工具链 |

上游样例自身无第三方 Python 依赖；C++ 面仅链接 SDK 兼容库。
