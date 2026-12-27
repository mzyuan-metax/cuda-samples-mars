# QUICK_START

## 编译

前置：Mars HTHPCC SDK（/opt/hpcc，含 cu-bridge）+ gcc/g++ + make。
编译链：nvcc → cucc → htcc（cu-bridge 包装器）。

```bash
source mars/scripts/env.sh.example        # HPCC_PATH / CUDA_PATH / PATH / LD_LIBRARY_PATH
# 逐 sample 独立 make（失败隔离）
python3 mars/tests/harness.py build <tree-root> 12.1 --mode make --jobs 5
```

注意事项（详见 AGENTS.md §4/§5）：
- 编译并发 ≤5（htcc 默认无限线程会过订阅宿主机）；
- **make 树前提**：兼容工具包 `CUDA_PATH/bin/nvcc` 必须是真实 cu-bridge 包装器
  （nvcc→cucc→htcc）。cmake 树的 mock nvcc 仅响应探测、真实编译 no-op（退出码 0
  假成功）；make 树直用 `CUDA_PATH/bin/nvcc`，未晋升时 .o 不生成、链接空产物
  （11.6 线实证坑，2026-12-25）；
- cucc 中间脚本写 `$HOME/_nvcc/`，受限 HOME 场景须可写重定向。

## 验证

```bash
python3 mars/tests/harness.py run <tree-root> 12.1 --jobs 2 --timeout 300
python3 mars/tests/harness.py agg 12.1
```

运行并发 ≤2（对齐 2 卡）。`simpleIPC` 在 harness 跳过名单（运行致 GPU 掉线）。
多 GPU 样例需双卡可见；MPI 样例经 mpirun -np 2。
真机排队纪律：经 `~/gpu-run.sh -g 1 -t <秒>` 排队（`-t` 覆盖排队+全套，建议 ≥1800）；
测试前 `ht-smi` 查目标卡占用，测试后按 Process 段 PID 精确 kill 释放（禁 pkill -f）。

## 运行

```bash
cd Samples/0_Introduction/vectorAdd && make CUDA_PATH=$CUDA_PATH && ./vectorAdd
# expect: Test PASSED / Done
cd Samples/1_Utilities/deviceQuery && make CUDA_PATH=$CUDA_PATH && ./deviceQuery
# expect: device info dump
```

Demo 案例详见 samples/README.md。
