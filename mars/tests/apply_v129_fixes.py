#!/usr/bin/env python3
"""Apply the Mars adaptation fix set to a v12.9-era tree (in-place, idempotent).

Fix groups (all validated on 11.6/12.8/13.2/main lines; anchors re-verified
for v12.9 before writing):
1. shfl_scan: warp-64-safe scan via cooperative_groups tiled_partition<32>
2. inlinePTX: %%laneid inline asm -> threadIdx.x % warpSize (+ CPU ref)
3. simpleVoteIntrinsics: device warp-size query + kernel3 shared-mem reduction
4. simpleOccupancy: unsigned wrap in verification (signed overflow UB)
5. stereoDisparity: vabsdiff4 SIMD asm -> portable per-byte C++ emulation
6. conjugateGradientMultiDeviceCG: system-scope asm -> portable volatile
   fallback under __HPCC__
7. MonteCarloMultiGPU: helper_cuda.h guard order + curandCreateGeneratorHost decl
"""
import re, sys
from pathlib import Path

TREE = Path(sys.argv[1])
S = TREE / "Samples"
n = 0

def rd(p): return Path(p).read_text()
def wr(p, t): Path(p).write_text(t)

# ---- 1. shfl_scan: splice fixed kernel from v11.6-mars ----
src = Path("/home/yuanmingzhuo/dsh-space-torch/cuda-samples-mars-work/work/v11.6-mars/Samples/2_Concepts_and_Techniques/shfl_scan/shfl_scan.cu")
dst = S / "2_Concepts_and_Techniques/shfl_scan/shfl_scan.cu"
if dst.exists():
    t, s = rd(dst), rd(src)
    m0, m1 = "__global__ void shfl_scan_test", "// Uniform add"
    i0, i1 = t.find(m0), t.find(m1)
    j0, j1 = s.find(m0), s.find(m1)
    if i0 > 0 and i1 > i0 and j0 > 0 and j1 > j0:
        t = t[:i0] + s[j0:j1] + t[i1:]
        if "cooperative_groups" not in t:
            t = t.replace('#include "shfl_integral_image.cuh"',
                          '#include <cooperative_groups.h>\n#include "shfl_integral_image.cuh"', 1)
            t = t.replace('#include <helper_functions.h>',
                          '#include <helper_functions.h>\n\nnamespace cg = cooperative_groups;', 1)
        wr(dst, t); n += 1; print("shfl_scan: kernel spliced")

# ---- 2. inlinePTX ----
p = S / "2_Concepts_and_Techniques/inlinePTX/inlinePTX.cu"
if p.exists():
    t = rd(p); orig = t
    t = t.replace('''        unsigned int laneid;
        //This command gets the lane ID within the current warp
        asm("mov.u32 %0, %%laneid;" : "=r"(laneid));
        d_ptr[elemID] = laneid;''',
'''        // Mars: inline PTX (%%laneid) unsupported by target toolchain;
        // derive lane index from the hardware warp size.
        unsigned int laneid = threadIdx.x % warpSize;
        d_ptr[elemID] = laneid;''')
    t = t.replace("void sequence_cpu(int *h_ptr, int length)",
                  "void sequence_cpu(int *h_ptr, int length, int warp_size)")
    t = t.replace("        h_ptr[elemID] = elemID % 32;",
                  "        h_ptr[elemID] = elemID % warp_size;")
    t = t.replace("    sequence_cpu(h_ptr, N);",
"""    // Mars: reference uses the device warp size.
    int warp_size = 32;
    checkCudaErrors(cudaDeviceGetAttribute(&warp_size, cudaDevAttrWarpSize, dev));
    sequence_cpu(h_ptr, N, warp_size);""")
    if t != orig: wr(p, t); n += 1; print("inlinePTX: laneid portable")

# ---- 3. simpleVoteIntrinsics ----
p = S / "0_Introduction/simpleVoteIntrinsics/simpleVote_kernel.cuh"
if p.exists():
    s = rd(Path("/home/yuanmingzhuo/dsh-space-torch/cuda-samples-mars-work/work/v11.6-mars/Samples/0_Introduction/simpleVoteIntrinsics/simpleVote_kernel.cuh"))
    t = rd(p)
    m0 = "__global__ void VoteAnyKernel3"
    i0, j0 = t.find(m0), s.find(m0)
    i1 = t.find("#endif", i0)
    j1 = s.find("#endif", j0)
    if i0 > 0 and i1 > i0 and j0 > 0 and j1 > j0:
        t = t[:i0] + s[j0:j1] + t[i1:]
        wr(p, t); n += 1; print("vote kernel3: spliced")
p = S / "0_Introduction/simpleVoteIntrinsics/simpleVoteIntrinsics.cu"
if p.exists():
    t = rd(p); orig = t
    m = re.search(r"devID = findCudaDevice\(argc, \(const char \*\*\)argv\);", t)
    if m:
        t = t[:m.end()] + ("\n\n  // Mars: warp size is device-dependent; query it.\n"
                           "  checkCudaErrors(cudaDeviceGetAttribute(&warp_size, cudaDevAttrWarpSize, devID));") + t[m.end():]
    if t != orig: wr(p, t); n += 1; print("vote: warp_size query")

# ---- 4. simpleOccupancy ----
p = S / "0_Introduction/simpleOccupancy/simpleOccupancy.cu"
if p.exists():
    t = rd(p)
    old = "    if (array[i] != i * i) {"
    new = ("    // Mars: unsigned arithmetic so the wrap is deterministic\n"
           "    // (signed overflow is UB; the device kernel wraps the same way).\n"
           "    if ((unsigned)array[i] != (unsigned)i * (unsigned)i) {")
    if old in t: wr(p, t.replace(old, new, 1)); n += 1; print("occupancy: unsigned cmp")

# ---- 5. stereoDisparity ----
p = S / "5_Domain_Specific/stereoDisparity/stereoDisparity_kernel.cuh"
if p.exists():
    t = rd(p)
    old = '''  asm(
      "vabsdiff4.u32.u32.u32.add"
      " %0, %1, %2, %3;"
      : "=r"(result)
      : "r"(A), "r"(B), "r"(C));

  return result;'''
    new = '''  // Mars: vabsdiff4 SIMD video instruction unavailable on target
  // toolchain; emulate per-byte absolute differences summed with .add.
  result = C;
#pragma unroll
  for (int i = 0; i < 4; i++) {
    unsigned int a = (A >> (8 * i)) & 0xffu;
    unsigned int b = (B >> (8 * i)) & 0xffu;
    result += (a >= b) ? (a - b) : (b - a);
  }

  return result;'''
    if old in t: wr(p, t.replace(old, new, 1)); n += 1; print("stereoDisparity: vabsdiff4 portable")

# ---- 6. conjugateGradientMultiDeviceCG ----
p = S / "4_CUDA_Libraries/conjugateGradientMultiDeviceCG/conjugateGradientMultiDeviceCG.cu"
if p.exists():
    t = rd(p); orig = t
    t = t.replace("""  __device__ unsigned char load_arrived(unsigned char *arrived) const {
#if __CUDA_ARCH__ < 700""",
"""  __device__ unsigned char load_arrived(unsigned char *arrived) const {
#if __CUDA_ARCH__ < 700 || defined(__HPCC__)
    // Mars: system-scope ld.acquire asm unsupported; volatile fallback.""")
    t = t.replace("""  __device__ void store_arrived(unsigned char *arrived,
                                unsigned char val) const {
#if __CUDA_ARCH__ < 700""",
"""  __device__ void store_arrived(unsigned char *arrived,
                                unsigned char val) const {
#if __CUDA_ARCH__ < 700 || defined(__HPCC__)
    // Mars: system-scope st.release asm unsupported; volatile fallback.""")
    if t != orig: wr(p, t); n += 1; print("CGM: asm portable fallback")

# ---- 7. MonteCarloMultiGPU ----
p = S / "5_Domain_Specific/MonteCarloMultiGPU/MonteCarlo_gold.cpp"
if p.exists():
    t = rd(p); orig = t
    m = re.search(r'#include "helper_cuda\.h"', t)
    if m and "cuda_runtime.h" not in t.split(m.group(0))[0][-400:]:
        ins = ('// Mars: helper_cuda.h guards checkCudaErrors on __DRIVER_TYPES_H__\n'
               '// (pulled in by cuda_runtime.h); include it before helper_cuda.h.\n'
               '#include <cuda_runtime.h>\n\n'
               '// Mars: SDK curand headers predate this host-side generator API decl.\n'
               'extern "C" curandStatus_t curandCreateGeneratorHost(curandGenerator_t *generator,\n'
               '                                                    curandRngType_t rngType);\n\n')
        t = t[:m.start()] + ins + t[m.start():]
    if t != orig: wr(p, t); n += 1; print("MonteCarlo: include order + curand decl")

print(f"applied {n} fix groups to {TREE}")
