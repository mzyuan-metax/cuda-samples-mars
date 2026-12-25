# mars/ 目录说明

本目录存放 cuda-samples-mars 移植过程中新增的全部项目文件（上游源码树保持原样）。

| 子目录/文件 | 职责 |
|---|---|
| `QUICK_START.md` | 详细编译/验证/运行步骤（根 README 只留代码块） |
| `ENV.md` | 真卡机构建/运行环境快照（无 IP/凭据） |
| `PROMPT.md` | 完整提示词（README「提示词」节入口） |
| `DEPS.md` | 依赖清单（单一事实源） |
| `docs/` | 逐项清单、PORT-HISTORY、KNOWN-ISSUES、PORT-DIFF、UPSTREAM-TRACK |
| `reports/` | 测试覆盖率摘要与四态清单（支持/不支持/初判不支持/转支持） |
| `tests/` | 可复现测试代码（harness 四阶段工具） |
| `samples/` | Demo 案例（一案例一文件夹：入口+数据+结果+README） |
| `scripts/` | 环境模板与依赖安装脚本 |

维护技能：`mars-hpcc-cuda-samples`（项目）、`mars-hpcc-github`（规范）、
`mars-hpcc-offline-build`（真卡构建）。与根目录 README / AGENTS.md 的分工：
README 面向用户（十节门面），AGENTS.md 承载约束/踩坑/验证数据，本目录承载
移植工程资产与逐项明细。
