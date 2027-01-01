# cuda-samples-mars

[中文版](README_CN.md)

## 1. Overview

1. Upstream: the NVIDIA [cuda-samples](https://github.com/NVIDIA/cuda-samples)
   repository is the official example set for CUDA programming — compilable
   samples and reference implementations covering everything from the basics
   (vectorAdd, deviceQuery) to advanced topics (cuBLAS/cuFFT/NPP library usage,
   cooperative groups, textures and surfaces, IPC, graph launch, performance
   benchmarks); the de facto standard test set for the CUDA feature surface.
2. This repository: adapts it to the **Mars HTHPCC** software stack (htcc
   compiler + cu-bridge CUDA compatibility layer + Mars GPU) and runs per-case
   compile and run coverage testing; each branch README records coverage and the
   unsupported list.

> Upstream source: [NVIDIA/cuda-samples](https://github.com/NVIDIA/cuda-samples)
> (BSD 3-Clause, see [LICENSE](LICENSE)).

**Versions** (full matrix, newest first; support rates based on the adapted `-mars` branches):

| Version line | Branches (base / mars) | Cases | Compile | Run | Highlights |
|---|---|---|---|---|---|
| main | `main` / `main-mars` | 167 | 100 · 59.9% | 91 · 54.5% | upstream master line; bilingual README + full matrix |
| 13.2 | `13.2` / `13.2-mars` | 188 | 134 · 71.3% | 121 · 64.4% | CUDA-13 API surface; CTX/CUFFT/UMP/dynlink fixes |
| 12.9 | `12.9` / `12.9-mars` | 188 | 137 · 72.9% | 121 · 64.4% | zero-patch baseline; warp64 + env-layer fixes |
| 12.8 | `12.8` / `12.8-mars` | 189 | 135 · 71.4% | 120 · 63.5% | env-layer fixes reused; CUFFT family |
| 12.1 | `12.1` / `12.1-mars` | 207 | 145 · 70.0% | 122 · 58.9% | Makefile tree; warp64 reuse + link-closure fixes |
| 11.6 | `11.6` / `11.6-mars` | 205 | 148 · 72.2% | 130 · 63.4% | Makefile tree; 9 source fix groups |

> Compile / Run = pass counts (percent of all testable cases) on the adapted
> `-mars` branch; run-of-built is 84.1%–91.0% per line.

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

1. Per-case build + run of every sample in the upstream tree (167 testable
   samples on this line); failures isolated per case
2. Compile: 100/167 samples build (59.9%) on the adapted `main-mars` line
3. Run: 91/167 samples run clean on device (54.5% of total, 91.0% of built);
   four-state breakdown: 88 supported / 3 converted-to-supported / 55
   unsupported (21 initially-unsupported not counted in the denominator),
   coverage 91/146 = 54.5%
4. Itemized list and per-case reasons: `mars/reports/cli-coverage.md` (latest
   caliber lives on the `main-mars` branch; the copy on this branch carries a
   caliber note)
5. Branch content: this branch (`main`) carries the upstream sources unmodified;
   adaptation fixes live on `main-mars`

## 4. Prompts

```text
Detect Mars HTHPCC SDK (/opt/hpcc) and GPU; export the cu-bridge environment
(nvcc -> cucc -> htcc); build one sample: cmake -S Samples/0_Introduction/vectorAdd
-B build -G Ninja && cmake --build build; run it: ./build/vectorAdd
```

Full prompt and constraints: [mars/PROMPT.md](mars/PROMPT.md).

## 5. Build

```bash
source mars/scripts/env.sh.example
python3 mars/tests/harness.py build <tree-root> main --jobs 5
```

Details: [mars/QUICK_START.md](mars/QUICK_START.md).

## 6. Verify

```bash
python3 mars/tests/harness.py run <tree-root> main --jobs 2 --timeout 300
python3 mars/tests/harness.py agg main
```

Details: [mars/QUICK_START.md](mars/QUICK_START.md).

## 7. Run (Demo)

```bash
cd Samples/0_Introduction/vectorAdd && ./vectorAdd   # expect: Test PASSED
```

Demo walkthroughs: [mars/samples/README.md](mars/samples/README.md).

## 8. Requirements

- Hardware: Mars GPU
- Software: HTHPCC SDK ≥ 3.10.2 (cu-bridge toolchain included); gcc/g++;
  CMake + Ninja for the CMake tree
- Key dependencies:

| Component | Version |
|---|---|
| HTHPCC SDK (cu-bridge, htcc) | ≥ 3.10.2 |
| cmake / ninja | any recent (4.x tested) |

Dependency single source of truth: [mars/DEPS.md](mars/DEPS.md); installer:
[mars/scripts/install_deps.sh](mars/scripts/install_deps.sh).

## 9. Release

Released per tag (see [Releases](../../releases)); upstream license BSD 3-Clause
(see [LICENSE](LICENSE)).

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.
