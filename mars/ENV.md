# 真卡机环境快照

| 项 | 值 |
|---|---|
| SDK | HTHPCC 3.10.2.6（/opt/hpcc → /opt/hpcc-3.10.2） |
| 编译器 | htcc（/opt/hpcc/htgpu_llvm/bin）；cu-bridge：nvcc/gnu → cucc → htcc |
| GPU | Mars GPU ×2（ht-smi 3.100.2） |
| 宿主 | Ubuntu 22.04，gcc 11.4，CMake 4.5（venv），Ninja 1.13 |
| 兼容工具包 | CUDA_PATH=~/cu-bridge/CUDA_DIR（bin/nvcc + include + lib64，库为 hc* 软链） |
| 环境变量 | 见 scripts/env.sh.example（HPCC_PATH/CUCC_PATH/CUDA_PATH/PATH/LD_LIBRARY_PATH/HTCC_TOOLCHAIN_PROGRAM_TIMEOUT） |
| 图形依赖 | libGL/libGLU/libXi/libglut/FreeImage/X11-dev（jammy 版 deb，离线安装） |
| 已知环境坑 | 系统 libxcb 需 GLIBC≤2.35 兼容版（jammy-updates 版依赖 2.38 致链接失败）；libgomp 无 .so dev 符号链接（OpenMP 缓存注入） |

凭据/内网地址不在本文件记录（红线）。
