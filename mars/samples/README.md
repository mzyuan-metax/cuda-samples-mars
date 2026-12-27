# Demo 案例总述

| 案例 | 说明 | 运行 |
|---|---|---|
| [vectorAdd](vectorAdd/) | 最简运行时示例：host 分配/拷贝、kernel 启动、校验 | `bash vectorAdd/run.sh <tree-root>` |
| [deviceQuery](deviceQuery/) | 设备属性查询（验证运行时设备面） | `bash deviceQuery/run.sh <tree-root>` |
| [matrixMul](matrixMul/) | 矩阵乘示例（验证计算与库面基础） | `bash matrixMul/run.sh <tree-root>` |

每个案例文件夹含可运行入口（run.sh）、案例 README 与一次真机运行的真实结果
（result.txt）。`<tree-root>` 为上游源码树根目录。
