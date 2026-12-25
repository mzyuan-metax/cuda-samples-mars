# QUICK_START

## 编译

前置：Mars HTHPCC SDK（/opt/hpcc，含 cu-bridge）+ gcc/g++ + CMake/Ninja。
编译链：nvcc → cucc → htcc（cu-bridge 包装器）。

```bash
source mars/scripts/env.sh.example        # HPCC_PATH / CUDA_PATH / PATH / LD_LIBRARY_PATH
# 逐 sample 独立 configure+build（失败隔离；mock 工具包每 sample 独立 CUCC_BRIDGE_HOME）
python3 mars/tests/harness.py build <tree-root> v12.9 --jobs 5
```

注意事项（详见 AGENTS.md §4/§5）：
- 编译并发 ≤5（htcc 默认无限线程会过订阅宿主机）；
- mock CUDA_DIR 的 bin/nvcc 仅用于 CMake 探测，构建前由 harness 替换为真实
  cu-bridge 包装器；bin/g++ 包装注入 hc* 链接闭包与 -no-pie；
- SDK hcr 头需整树补链进 mock -isystem 根（标准库头名除外，防 thrust/limits.h 劫持）。

## 验证

```bash
python3 mars/tests/harness.py run <tree-root> v12.9 --jobs 2 --timeout 300
python3 mars/tests/harness.py agg v12.9
```

运行并发 ≤2（对齐 2 卡）。`simpleIPC` 在 harness 跳过名单（运行致 GPU 掉线）。
多 GPU 样例需双卡可见；MPI 样例经 mpirun -np 2。

## 运行

```bash
cd Samples/0_Introduction/vectorAdd && ./vectorAdd    # expect: Test PASSED / Done
cd Samples/1_Utilities/deviceQuery && ./deviceQuery   # expect: device info dump
```

Demo 案例详见 samples/README.md。
