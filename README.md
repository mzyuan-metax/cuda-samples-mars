# cuda-samples-mars

## 1. Overview

The NVIDIA [cuda-samples](https://github.com/NVIDIA/cuda-samples) repository is the
official example set for CUDA programming: compilable samples and reference
implementations covering everything from the basics (vectorAdd, deviceQuery) to
advanced topics (cuBLAS/cuFFT/NPP library usage, cooperative groups, textures and
surfaces, IPC, graph launch, performance benchmarks). It is the de facto standard
test set for the CUDA feature surface.

This repository adapts it to the **Mars HTHPCC** software stack (htcc compiler +
cu-bridge CUDA compatibility layer + Mars GPU) and runs per-case compile and run
coverage testing; each branch README records coverage and the unsupported list.

> Upstream source: [NVIDIA/cuda-samples](https://github.com/NVIDIA/cuda-samples)
> (BSD 3-Clause, see [LICENSE](LICENSE)).

**Versions** (this branch pair; support rates based on the adapted `-mars` branch):

| Branch | Upstream | Cases | Compile | Run | Highlights |
|---|---|---|---|---|---|
| `12.1-mars` | 12.1 | 207 | **145 · 70.0%** | **122 · 58.9%** | Mars-adapted; warp64 + link-closure fixes |
| `12.1` | 12.1 | 207 | 137 · 66.2% | 113 · 54.6% | upstream sources, unmodified (baseline) |

> Compile / Run = pass counts (percent of all testable cases); run-of-built
> for `12.1-mars` is 84.1%. Baseline = upstream source-as-is counts.


## 2. Features

**Supported**:
- CUDA runtime API core surface (devices / streams / events / memory / kernel
  launch) via the cu-bridge compatibility layer on Mars GPU
- Library samples: cuBLAS (hcBLAS backend), cuRAND (hcRAND), cuFFT (hcFFT), dense
  cuSolver (hcSolver), NPP (compatibility libs), per the SDK compatibility surface
- Language / programming-model features: shared memory, warp-level primitives
  (adapted to 64-lane warp semantics), cooperative groups (`tiled_partition`),
  textures / surfaces, UM / zero-copy, streams / events, C++11/14/17

**Not supported / known limits** (per-case list and reasons in `mars/reports/`):
- Graphics API interop samples (Direct3D*, OpenGL*, GLES, EGL, Vulkan): no
  display environment / stack on this platform
- Dynamic parallelism (CDP), PTX JIT / NVRTC driver module loading, `-ptx`
  generation: target toolchain gaps
- cuSolver sparse (`cusolverSp*`), libNVVM series: SDK compatibility-layer gaps
- Samples depending on third-party libraries (FreeImage, NvSci, Vulkan loader)
- cuDLA (no DLA hardware), cuHook (upstream glibc constraint), and hardware-
  capability samples that self-waive (compressed memory / persistent L2 /
  memory-pool P2P)

## 3. Functionality

- Per-case build + run of every sample in the upstream tree (207 testable
  samples on this branch); failures isolated per case
- Compile: 145/207 samples build (70.0%)
- Run: 122/207 samples run clean on device (58.9% of total,
  84.1% of built); four-state itemized list: `mars/reports/cli-coverage.md`
- Branch content: upstream sources + minimal-intrusion Mars adaptation (see mars/docs/PORT-DIFF.md)

## 4. Prompts

```text
Detect Mars HTHPCC SDK (/opt/hpcc) and GPU; export the cu-bridge environment
(nvcc -> cucc -> htcc); build one sample: cd Samples/0_Introduction/vectorAdd
&& make CUDA_PATH=$CUDA_PATH; run it: ./vectorAdd
```

Full prompt and constraints: [mars/PROMPT.md](mars/PROMPT.md).

## 5. Build

```bash
source mars/scripts/env.sh.example
python3 mars/tests/harness.py build <tree-root> 12.1-mars --mode make --jobs 5
```

Details: [mars/QUICK_START.md](mars/QUICK_START.md).

## 6. Verify

```bash
python3 mars/tests/harness.py run <tree-root> 12.1-mars --jobs 2 --timeout 300
python3 mars/tests/harness.py agg 12.1-mars
```

Details: [mars/QUICK_START.md](mars/QUICK_START.md).

## 7. Run (Demo)

```bash
cd Samples/0_Introduction/vectorAdd && make CUDA_PATH=$CUDA_PATH && ./vectorAdd
# expect: Test PASSED
```

Demo walkthroughs: [mars/samples/README.md](mars/samples/README.md).

## 8. Requirements

- Hardware: Mars GPU
- Software: HTHPCC SDK ≥ 3.10.2 (cu-bridge toolchain included); gcc/g++; make
- Key dependencies:

| Component | Version |
|---|---|
| HTHPCC SDK (cu-bridge, htcc) | ≥ 3.10.2 |
| make / gcc / g++ | any recent (tested on host defaults) |

Dependency single source of truth: [mars/DEPS.md](mars/DEPS.md); installer:
[mars/scripts/install_deps.sh](mars/scripts/install_deps.sh).

## 9. Release

Released per tag (see [Releases](../../releases)); upstream license BSD 3-Clause
(see [LICENSE](LICENSE)).

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.
