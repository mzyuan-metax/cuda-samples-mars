# 相对上游差异（12.1 分支）

12.1 分支上游源码**零修改**（`git diff` 仅文档/mars 目录新增）。适配修复全部在
伴生适配分支 `12.1-mars`（见该分支 AGENTS.md 与 mars/docs/PORT-DIFF.md）。

## 上游文件保留/裁剪清单（12.1 线判断）

- **裁剪**：无。v12.1 全树无 .github/、.gitlab-ci.yml、.travis.yml、azure-pipelines、
  .pre-commit-config.yaml 等 CI/治理文件（计数 0），无需按零 CI 红线裁剪。
- **`.vscode/` 全部保留**（784 文件：c_cpp_properties/extensions/launch/tasks 各 196）：
  基线红线「上游源码原样、仅新增规范文档」，.vscode 属上游树内容；make 世代先例
  11.6 线保留全部 776 个；全树审计在 .vscode 在树状态下 AUDIT PASS。存量各线处置
  不一致（12.9 删 launch.json、13.2 部分保留、main 0）且 12.9 无文档化判据，
  12.1 线不沿用无据裁剪。
- 上游 README.md 原位替换为十节规范版，原文备份 `mars/README.orig.md`（§6A.2）。

适配（12.1-mars 分支）落在环境/构建/源码最小侵入层，要点：
warp64 修复集（与 11.6/12.8/13.2 线逐字节一致）、头守卫顺序、curand 声明、
内联 PTX 可移植替代、链接闭包（-lhccompiler -lruntime_cu -lsymbol_cu
-lToolsExt_cu + -no-pie）、`__grid_constant__` 空宏（平台补丁
`mars-hpcc-sdk-patches` recipe 维护）。

历史版本分支（11.6/12.8/12.9/13.2/main）的源码补丁清单见各分支 AGENTS.md 与
docs/PORT-DIFF.md。
