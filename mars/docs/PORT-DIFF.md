# 相对上游差异（v12.9 分支）

v12.9 分支上游源码**零修改**（勘察确认无 CUDA-13 API 增量、helper_cuda.h 无新枚举、
UMP 预取为 3 参调用）。适配全部落在环境/构建层（不入源码树）：

| 层 | 改动 | 位置 |
|---|---|---|
| 构建编排 | mock nvcc→真实 cu-bridge 包装器替换；bin/g++ 包装（hc* 链接闭包+-no-pie+climits）；SDK hcr 头整树补链（标准库头名排除）；culibos 空桩库 | mars/tests/harness.py |
| 编译标志 | -DCMAKE_CUDA_FLAGS=--threads=4；OpenMP 缓存注入（libgomp.so.1）；CMAKE_CUDA_ARCHITECTURES=80 | mars/tests/harness.py |
| 运行编排 | 并发≤2；simpleIPC 跳过；EXIT_WAIVED 分类 | mars/tests/harness.py |

历史版本分支（11.6/12.8/13.2/main-mars）的源码补丁清单见各分支 AGENTS.md 与
docs/README-template 覆盖率节（不在此重复）。
