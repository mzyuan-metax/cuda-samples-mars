# 上游同步追踪

| 日期 | 上游 commit/tag | 本次同步/取舍 | 对拍结论 | 对应分支 |
|---|---|---|---|---|
| 2026-12-27 | v12.1（755892b，2023-05-31） | 新增版本线；make 树（逐 sample Makefile，无根 CMake）；207 可测 case；`__grid_constant__` 仅 LargeKernelParameter 一处；无 `<cuda/cmath>` 用例 | 编译 137/207、运行 113/207（基线实证） | 12.1 / 12.1-mars |
