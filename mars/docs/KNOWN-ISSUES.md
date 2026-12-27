# 已知问题与规避

| 现象 | 根因 | 规避 | 影响版本 | 上游缺陷 | 状态 |
|---|---|---|---|---|---|
| GL/GLUT 样例编译过但链接缺 wcudaGraphicsGLRegisterBuffer | SDK 兼容层无 CUDA-GL 互操作 API | 记录不支持（11.6 线已装 GL 全家桶仍链接失败） | 全版本 | 否（平台缺口） | 已规避（记录） |
| interval 内核私有内存 19KB/线程 > 4KB 上限 | 驱动 pri_mem_sz 只读 | 记录不支持 | 全版本 | 否 | 已规避（记录） |
| conjugateGradientMultiDeviceCG 双 GPU 主机侧挂起 | 多 GPU 协同网格同步缺口 | 记录不支持 | 全版本 | 否 | 已规避（记录） |
| UnifiedMemoryPerf/sortingNetworks/systemWideAtomics 900s 不收敛 | 长时基准在目标栈行为异常 | 记录超时 | 全版本 | 否 | 已规避（记录） |
| simpleIPC 运行致 GPU 掉线 | 平台 IPC 语义缺口 | harness 永久跳过名单 | 全版本 | 否 | 已规避 |
| 系统 libxcb 依赖 GLIBC_2.38 致 GL 样例链接失败 | jammy-updates 版 libxcb 与宿主 glibc 2.35 不匹配 | 以 miniconda 兼容版 libxcb 覆盖（已备份原文件） | 11.6 线 | 否 | 已规避 |
| thrust/limits.h 劫持 <limits.h>（UINT_MAX 未定义） | mock include 扁平化引入 SDK 标准库同名头 | flatten 排除标准库头名清单 | cmake 树全版本 | 否 | 已规避 |
| htcc 无限线程致宿主机过载/sshd 饿死 | nvcc --threads 0 默认 | 构建 jobs≤5 + CMAKE_CUDA_FLAGS=--threads=4 | 全版本 | 否 | 已规避 |
