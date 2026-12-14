# EIK 端到端预跑 · 2026-12-11

本机阶段通过。种子 `664217976` 重新生成 12,900 个计分输入及 32,768 个目标抽样字，输入哈希与官方回执一致。公开冠军 #50、整数 exp 候选及共享舍入候选用本机 GCC 编译两个分支，与固定官方模板做 77,400 次输出比较，零差异。[本机回执](preflight-20261211-host.json)

上次核对的官方总榜冠军为 #56，最近公开的总榜冠军源码为 #50。本次预跑把 #50 与自身配对，检查固定官方工具链、三个榜的计分比值、同种子输入哈希、三个函数的主机 sanitizer 分片，以及 RV32IM、Thumbv6-M、Thumbv7E-M 的 QEMU 分片。 [官方榜单](https://conjectures.io/competitions/exact-integer-kernels?board=overall)

远端预跑分支为 `codex/eik-preflight-20261211`，相对原 `main` 的提交 `0e831676f941fe6bb9329ace6bcdcb09aeeeb29d` 只新增两份 CI 文件。第一次分支推送触发 GitHub 的配置错误记录，零 job。已将 `runner.temp` 从作业级变量移至步骤级，修正后的文件已从远端读回验证。 [预跑分支](https://github.com/HuanHuanHuanFFF/Miner/tree/codex/eik-preflight-20261211) · [配置错误记录](https://github.com/HuanHuanHuanFFF/Miner/actions/runs/48645268026)

经用户确认，`main` 快进到 `0e831676f941fe6bb9329ace6bcdcb09aeeeb29d`，只合入上述两份评测文件。2026-12-11 05:19:36（北京时间）通过已登录的普通本地 PowerShell 调用 `gh workflow run`，GitHub 确认首次手动预跑已进入执行。源文件留空，种子为 `664217976`。工作流使用公开仓库的免费 `ubuntu-24.04`，限制 45 分钟，首次只测公开 #50。无参赛上传、钱包或付费操作。 [运行 48650059488](https://github.com/HuanHuanHuanFFF/Miner/actions/runs/48650059488)

GitHub 于北京时间 05:21:46 报告成功。官方计分和主机、QEMU 分片通过。综合、RV32IM、Cortex-M0+ 的 S 为 `33.863913005465704`、`28.43400501514444`、`40.330744945390656`，三个配对比值均为 1。输入 SHA-256 为 `6c2fd53a155205bf43ecf890dcf6cdd85fa44e00913977f89ec76251407da026`。实验候选完整官方计分及全域验证待做。 [评测产物 16458890157](https://github.com/HuanHuanHuanFFF/Miner/actions/runs/48650059488/artifacts/16458890157)
