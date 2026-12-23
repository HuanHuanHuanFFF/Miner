# 技术奖励调研（2026 年 10 月 7–8 日）

本目录保留 37 个项目的任务、门槛、成本假设、来源和当时的判断。可在 build/catalogue.mjs 查看逐项记录。19 个子网的测算用区块 9232156，早期 10 个子网样本用区块 9231678。两组快照时间不同。305 USD/TAO 是情景假设，正收益样本不能代表新参与者的预期收入。

## 离线复现

在本目录使用 Node.js 24 运行以下命令，无需安装依赖。

    node build/catalogue.mjs
    node evidence/summarize-roi.mjs
    node evidence/analyze-economics.mjs

前两条分别生成 evidence/reward-catalogue-2026-10-08.json 和 evidence/subnet-roi-scenarios-2026-10-07.json。第三条在终端展示早期样本分析。

可选的 Excel 导出需要环境另行提供 @oai/artifact-tool（验证版本 2.8.129）。生成目录数据后运行 node build/workbook.mjs，工作簿写入 outputs/，预览图写入 build/。

## 数据来源与更新

保留链上快照、历史兑换模拟和 Olas 公开合约数据。子网所有者地址已从快照移除，重算时按区块从链上读取，仅在内存中比较。挑战配置中的密钥是环境变量占位符。

联网脚本需先运行 npm install。calculate-full-roi.mjs 和 calculate-roi.mjs 需要支持相应历史区块的 RPC。read-*.mjs 会读取外部数据，部分会用最新值覆盖固定日期文件，请在独立副本中运行。更新研究时也需调整目录脚本中的日期、区块和价格假设。
