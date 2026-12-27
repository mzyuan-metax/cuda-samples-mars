# 依赖清单（单一事实源）

| 依赖 | 版本/口径 | 说明 |
|---|---|---|
| HTHPCC SDK | ≥ 3.10.2 | cu-bridge 编译链 + hc* 运行时/库 |
| gcc/g++ | 11.x（宿主） | host 编译 |
| make | GNU make | 逐 sample Makefile（本线为 make 树） |
| Python 3 | ≥3.10 | harness 工具链 |

上游样例自身无第三方 Python 依赖；C++ 面仅链接 SDK 兼容库。
部分样例需宿主图形库（libGL/libGLU/libXi/libglut/FreeImage/X11-dev）参与编译
探测（运行面仍受平台互操作缺口限制，见 mars/reports/）。
