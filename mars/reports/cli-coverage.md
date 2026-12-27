# CLI 覆盖四态清单（main）

> **口径注记（2026-12-27）**：本文件数字（覆盖率 64/123 = 38.3% 等）为**早期
> harness 世代口径**，已过时，不代表本仓当前适配状态，请勿据此判断支持面。
> 最新口径见 `main-mars` 分支现行报告（2026-12-27 实读 origin/main-mars）：
> 四态覆盖率 91/146 = 54.5%（支持 88｜转支持 3｜不支持 55｜初判不支持 21），
> 编译 100/167（59.9%）、运行 91/167（已编译口径 91.0%）。
> 本文件「择机再生」待办已登记于 `mars/docs/KNOWN-ISSUES.md`。

- case 总数：167
- 覆盖率 =（支持+转支持）/（支持+转支持+不支持）= 64/123 = **38.3%**（初判不支持不计入分母）
- 支持 63 ｜ 转支持 1 ｜ 不支持 59 ｜ 初判不支持 44

## 支持（63）

- BlackScholes：build+run 通过（run exit 0，0.6s）
- FDTD3d：build+run 通过（run exit 0，2.8s）
- HSOpticalFlow：build+run 通过（run exit 0，2.7s）
- MC_EstimatePiInlineP：build+run 通过（run exit 0，0.1s）
- MC_EstimatePiInlineQ：build+run 通过（run exit 0，0.1s）
- MC_EstimatePiP：build+run 通过（run exit 0，0.1s）
- MC_EstimatePiQ：build+run 通过（run exit 0，0.1s）
- MC_SingleAsianOptionP：build+run 通过（run exit 0，0.1s）
- NV12toBGRandResize：build+run 通过（run exit 0，9.6s）
- SobolQRNG：build+run 通过（run exit 0，0.1s）
- StreamPriorities：build+run 通过（run exit 0，0.8s）
- UnifiedMemoryStreams：build+run 通过（run exit 0，2.5s）
- asyncAPI：build+run 通过（run exit 0，0.2s）
- bf16TensorCoreGemm：build+run 通过（run exit 0，3.2s）
- binaryPartitionCG：build+run 通过（run exit 0，0.3s）
- binomialOptions：build+run 通过（run exit 0，5.0s）
- cdpBezierTessellation：build+run 通过（run exit 0，0.1s）
- cdpSimplePrint：build+run 通过（run exit 0，0.1s）
- cdpSimpleQuicksort：build+run 通过（run exit 0，0.1s）
- clock：build+run 通过（run exit 0，0.1s）
- conjugateGradientCudaGraphs：build+run 通过（run exit 0，2.5s）
- convolutionSeparable：build+run 通过（run exit 0，0.6s）
- convolutionTexture：build+run 通过（run exit 0，0.4s）
- cudaOpenMP：build+run 通过（run exit 0，0.1s）
- dct8x8：build+run 通过（run exit 0，0.2s）
- deviceQuery：build+run 通过（run exit 0，0.1s）
- deviceQueryDrv：build+run 通过（run exit 0，0.1s）
- dmmaTensorCoreGemm：build+run 通过（run exit 0，3.7s）
- dwtHaar1D：build+run 通过（run exit 0，0.1s）
- eigenvalues：build+run 通过（run exit 0，1.6s）
- fastWalshTransform：build+run 通过（run exit 0，0.8s）
- globalToShmemAsyncCopy：build+run 通过（run exit 0，1.8s）
- graphMemoryFootprint：build+run 通过（run exit 0，0.3s）
- graphMemoryNodes：build+run 通过（run exit 0，1.6s）
- histogram：build+run 通过（run exit 0，1.1s）
- immaTensorCoreGemm：build+run 通过（run exit 0，0.8s）
- jacobiCudaGraphs：build+run 通过（run exit 0，0.7s）
- matrixMul：build+run 通过（run exit 0，0.3s）
- newdelete：build+run 通过（run exit 0，0.4s）
- quasirandomGenerator：build+run 通过（run exit 0，0.4s）
- radixSortThrust：build+run 通过（run exit 0，0.2s）
- scalarProd：build+run 通过（run exit 0，0.1s）
- scan：build+run 通过（run exit 0，0.5s）
- simpleAWBarrier：build+run 通过（run exit 0，0.4s）
- simpleAssert：build+run 通过（run exit 0，1.1s）
- simpleCallback：build+run 通过（run exit 0，0.1s）
- simpleCooperativeGroups：build+run 通过（run exit 0，0.1s）
- simpleCubemapTexture：build+run 通过（run exit 0，0.1s）
- simpleLayeredTexture：build+run 通过（run exit 0，0.1s）
- simpleMPI：build+run 通过（run exit 0，0.6s）
- simpleMultiGPU：build+run 通过（run exit 0，0.6s）
- simpleP2P：build+run 通过（run exit 0，0.2s）
- simplePitchLinearTexture：build+run 通过（run exit 0，0.2s）
- simplePrintf：build+run 通过（run exit 0，0.1s）
- simpleStreams：build+run 通过（run exit 0，0.1s）
- simpleSurfaceWrite：build+run 通过（run exit 0，0.1s）
- simpleTexture：build+run 通过（run exit 0，0.1s）
- simpleZeroCopy：build+run 通过（run exit 0，0.1s）
- streamOrderedAllocation：build+run 通过（run exit 0，0.1s）
- streamOrderedAllocationIPC：build+run 通过（run exit 0，0.2s）
- tf32TensorCoreGemm：build+run 通过（run exit 0，3.9s）
- topologyQuery：build+run 通过（run exit 0，1.6s）
- warpAggregatedAtomicsCG：build+run 通过（run exit 0，1.8s）

## 转支持（1）

- simpleIPC：⬆️ 前序版本线初判不支持，本版本实测通过（根因见 PORT-HISTORY 转支持记录）

## 不支持（59）

- EGLStream_CUDA_CrossGPU：EGLStream 互操作：SDK 兼容层未提供 cuEGLStreamConsumerAcquireFrame（宏指向不存在的 wcuEGLStreamConsumerAcquireFrame），编译失败
- EGLStream_CUDA_Interop：EGLStream 互操作：SDK 兼容层未提供 cuEGLStreamConsumerAcquireFrame（宏指向不存在的 wcuEGLStreamConsumerAcquireFrame），编译失败
- FunctionPointers：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- LargeKernelParameter：内核参数超过目标工具链上限（LargeKernelParameter 内核参数区过大），编译失败
- Mandelbrot：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- SobelFilter：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- Tegra：Tegra 嵌入式平台专用样例，目标平台不适用
- UnifiedMemoryPerf：长时性能基准，900s 超时不收敛（目标栈上该基准行为异常）
- bicubicTexture：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- bilateralFilter：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- bindlessTexture：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- boxFilter：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- cdpAdvancedQuicksort：动态并行（CDP）+ 内联汇编不被目标工具链支持；CDP 设备端启动在目标栈不可用（参见 cdpQuadtree）
- cdpQuadtree：动态并行（CDP）：设备端内核启动失败，目标栈不支持 CDP
- conjugateGradientMultiBlockCG：运行超时（900s/300s 不收敛）
- conjugateGradientMultiDeviceCG：-ewp 标志与 system-scope ld.acquire/st.release 内联汇编不被目标工具链支持（-mars 已改可移植 volatile 回退并通过编译）；双 GPU 协同网格同步在目标栈上主机侧挂起（300s/900s 均不收敛），运行不支持
- cuda-c-linking：依赖 libNVVM/设备链接工具链（目标栈未提供）
- cuda-shared-memory：样例脚本依赖 libNVVM 工具链（目标栈未提供）
- cudaCompressibleMemory：设备不支持通用内存压缩，样例自行 EXIT_WAIVED
- cudaGraphsPerfScaling：内联汇编输出约束（invalid output constraint）不被 htcc 支持
- cudaNvSci：依赖 NvSci 栈（libnvscibuf 缺失）
- device-side-launch：libNVVM 系列样例，NVVM_LIB 缺口
- fluidsGL：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- graphConditionalNodes：CUDA Graph 条件节点（if/while 节点）不被目标运行时支持
- imageDenoising：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- interval：内核私有内存（本地栈）需求 19KB/线程 > 驱动 4KB/线程 上限；该栈寄存器溢出区受限，无法通过源码降低
- jitLto：依赖 libnvJitLink.so（目标 SDK 未提供）
- marchingCubes：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- matrixMulDynlinkJIT：驱动 API PTX JIT 模块加载失败（ModuleLoad 数据类型错误）：PTX JIT 路径缺口
- memMapIPCDrv：同上：依赖 nvcc -ptx 生成的内核 PTX/cubin，目标工具链无 PTX 输出
- nbody：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- oceanFFT：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- particles：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- postProcessGL：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- ptxgen：工具链无 -ptx 输出能力
- ptxjit：工具链不支持 -ptx 输出（生成 ptx_kernel.ptx 失败），运行时 JIT 加载无 PTX 可用
- randomFog：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- recursiveGaussian：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- reduction：cooperative_groups::block_tile_memory 模板在 SDK 兼容头中缺失（CG 新版 API 未随 SDK 发布），编译失败
- simple：libNVVM 系列样例，NVVM_LIB 缺口
- simpleAttributes：设备不支持持久 L2 缓存，样例自行 EXIT_WAIVED
- simpleCUDA2GL：OpenGL 互操作样例：无 libGL 开发链接且无显示环境（headless）
- simpleD3D11：Direct3D 11 样例仅 Windows
- simpleD3D11Texture：Direct3D 11 样例仅 Windows
- simpleD3D12：Direct3D 12 样例仅 Windows
- simpleGL：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- simpleTexture3D：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- simpleVoteIntrinsics：warp_size 硬编码 32 与 64-lane warp 不符；-mars 改为查询设备属性。kernel3 的 __any_sync/__all_sync 在 64-lane warp 上仅观测低 32 lane（32 位掩码限制），-mars 以共享内存归约等价重写
- simpleVulkan：无 Vulkan loader/ICD（libvulkan 缺失）
- simpleVulkanMMAP：无 Vulkan loader/ICD
- smokeParticles：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- sortingNetworks：900s 超时不收敛
- streamOrderedAllocationP2P：无支持内存池 P2P 的多 GPU，样例自行 EXIT_WAIVED
- syscalls：依赖 CUDA  syscall 运行时接口（目标栈缺口）
- systemWideAtomics：900s 超时不收敛
- uvmlite：libNVVM 系列样例，NVVM_LIB 缺口
- volumeFiltering：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- volumeRender：OpenGL 互操作缺口：SDK 兼容层未提供 CUDA-GL 互操作 API（cudaGraphicsGLRegisterBuffer/wcudaGraphicsGLRegisterBuffer 符号缺失），链接失败；X11/GL/GLU/FreeImage 运行库与头文件已就位
- vulkanImageCUDA：无 Vulkan loader/ICD

## 初判不支持（待深挖，44）

- MonteCarloMultiGPU：FAILED: [code=1] CMakeFiles/MonteCarloMultiGPU.dir/MonteCarlo_gold.cpp.o ; /home/test/cs-mars/main/cpp/5_Domain_Specific
- alignedTypes：FAILED: [code=1] alignedTypes ; collect2: error: ld returned 1 exit status
- cftUnicastPut：CONFIGURE: CMake Error:
- convolutionFFT2D：FAILED: [code=1] CMakeFiles/convolutionFFT2D.dir/main.cpp.o ; /home/test/cs-mars/main/cpp/5_Domain_Specific/convolutionF
- cubDeviceFind：CONFIGURE: CMake Error at cccl-subbuild/cccl-populate-prefix/tmp/cccl-populate-gitclone.cmake:55 (message):; FAILED: [co
- cubDeviceSegmentedScan：CONFIGURE: CMake Error at cccl-subbuild/cccl-populate-prefix/tmp/cccl-populate-gitclone.cmake:55 (message):; FAILED: [co
- cubDeviceTransform：CONFIGURE: CMake Error at cccl-subbuild/cccl-populate-prefix/tmp/cccl-populate-gitclone.cmake:55 (message):; FAILED: [co
- cudaTensorCoreGemm：FAILED: [code=1] cudaTensorCoreGemm ; collect2: error: ld returned 1 exit status
- dmabufInterop：FAILED: [code=1] CMakeFiles/dmabufInterop.dir/dmabufInterop.cu.o ; /home/test/cs-mars/main/cpp/3_CUDA_Features/dmabufInt
- dxtc：FAILED: [code=1] dxtc ; collect2: error: ld returned 1 exit status
- fp16ScalarProduct：FAILED: [code=1] fp16ScalarProduct ; collect2: error: ld returned 1 exit status
- helloTile：no binary produced
- inlinePTX：FAILED: [code=1] CMakeFiles/inlinePTX.dir/inlinePTX.cu.o ; /home/test/cs-mars/main/cpp/2_Concepts_and_Techniques/inlineP
- libcuxxMdspan：CONFIGURE: CMake Error at cccl-subbuild/cccl-populate-prefix/tmp/cccl-populate-gitclone.cmake:55 (message):; FAILED: [co
- libcuxxRandom：CONFIGURE: CMake Error at cccl-subbuild/cccl-populate-prefix/tmp/cccl-populate-gitclone.cmake:55 (message):; FAILED: [co
- lineOfSight：FAILED: [code=1] lineOfSight ; collect2: error: ld returned 1 exit status
- localityDomains：FAILED: [code=1] CMakeFiles/localityDomains.dir/localityDomains.cu.o ; /home/test/cs-mars/main/cpp/3_CUDA_Features/local
- localityDomainsDrv：FAILED: [code=1] CMakeFiles/localityDomainsDrv.dir/localityDomainsDrv.cpp.o ; /home/test/cs-mars/main/cpp/3_CUDA_Feature
- matrixMulDrv：FAILED: [code=1] CMakeFiles/matrixMulDrv.dir/matrixMulDrv.cpp.o ; /home/test/cs-mars/main/cpp/0_Introduction/matrixMulDr
- reductionMultiBlockCG：FAILED: [code=1] reductionMultiBlockCG ; collect2: error: ld returned 1 exit status
- segmentationTreeThrust：FAILED: [code=1] CMakeFiles/segmentationTreeThrust.dir/segmentationTree.cu.o ; /opt/hpcc/include/hccub/block/specializat
- sharedCtx：CONFIGURE: CMake Error:
- shfl_scan：FAILED: [code=1] shfl_scan ; collect2: error: ld returned 1 exit status
- simpleAtomicIntrinsics：FAILED: [code=1] CMakeFiles/simpleAtomicIntrinsics.dir/simpleAtomicIntrinsics.cu.o ; /home/test/cs-mars/main/cpp/0_Intro
- simpleCudaGraphs：FAILED: [code=1] CMakeFiles/simpleCudaGraphs_explicit.dir/simpleCudaGraphs_explicit.cu.o ; /home/test/cs-mars/main/cpp/3
- simpleDrvRuntime：FAILED: [code=1] CMakeFiles/simpleDrvRuntime.dir/simpleDrvRuntime.cpp.o ; /home/test/cs-mars/main/cpp/0_Introduction/sim
- simpleMultiCopy：FAILED: [code=1] simpleMultiCopy ; collect2: error: ld returned 1 exit status
- simpleTextureDrv：FAILED: [code=1] CMakeFiles/simpleTextureDrv.dir/simpleTextureDrv.cpp.o ; /home/test/cs-mars/main/cpp/0_Introduction/sim
- stereoDisparity：FAILED: [code=1] CMakeFiles/stereoDisparity.dir/stereoDisparity.cu.o ; /home/test/cs-mars/main/cpp/5_Domain_Specific/ste
- threadFenceReduction：FAILED: [code=1] threadFenceReduction ; collect2: error: ld returned 1 exit status
- threadMigration：FAILED: [code=1] CMakeFiles/threadMigration.dir/threadMigration.cpp.o ; /home/test/cs-mars/main/cpp/2_Concepts_and_Techn
- tileBmm：no binary produced
- tileLayerNorm：no binary produced
- tileMatmul：no binary produced
- tileMatmulAutotuner：no binary produced
- tileRope：no binary produced
- tileSpMV：no binary produced
- tileTranspose：no binary produced
- tileVectorAdd：no binary produced
- transpose：FAILED: [code=1] transpose ; collect2: error: ld returned 1 exit status
- vectorAdd：FAILED: [code=1] CMakeFiles/vectorAdd.dir/vectorAdd.cu.o ; /home/test/cs-mars/main/cpp/0_Introduction/vectorAdd/vectorAd
- vectorAddDrv：FAILED: [code=1] CMakeFiles/vectorAddDrv.dir/vectorAddDrv.cpp.o ; /home/test/cs-mars/main/cpp/0_Introduction/vectorAddDr
- vectorAddMMAP：FAILED: [code=1] CMakeFiles/vectorAddMMAP.dir/vectorAddMMAP.cpp.o ; /home/test/cs-mars/main/cpp/0_Introduction/vectorAdd
- vectorAdd_nvrtc：FAILED: [code=1] CMakeFiles/vectorAdd_nvrtc.dir/vectorAdd.cpp.o ; /home/test/cs-mars/main/cpp/0_Introduction/vectorAdd_n
