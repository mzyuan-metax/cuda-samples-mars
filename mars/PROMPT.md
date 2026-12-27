# 完整提示词（cuda-samples-mars 移植/验证）

```text
目标：将 NVIDIA cuda-samples <tag> 适配到 Mars HTHPCC 并做全 case 覆盖测试。
1. 环境：source cu-bridge 环境（HPCC_PATH=/opt/hpcc；CUDA_PATH 指向兼容工具包；
   HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3）。
2. 构建：逐 sample 独立 configure+build（harness build，jobs≤5）；mock 工具包的
   nvcc/g++ 须替换/包装（真实 cu-bridge 链 + hc* 链接闭包 + -no-pie）。
3. 运行：harness run（jobs≤2，对齐 2 卡；timeout 分级 300/900）；simpleIPC 跳过。
4. 判定：编译=产物生成；运行=退出码 0；EXIT_WAIVED(2)=硬件豁免单列。
5. 失败归因：可修→最小侵入源码补丁（warp64/头守卫/asm 等价/链接标志）；
   硬缺口→四态清单记录原因（初判不支持/不支持/转支持流转）。
6. 发布：孤儿基线导入 + 适配增量提交；tag=v<上游版本>；审计门禁；Projects 回写。
约束：禁厂商标识/GPU 型号/SDK 版本号入 README；编译运行一律真卡机执行。
```
