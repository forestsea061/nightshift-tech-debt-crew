# Night Shift 声称→证据对照表（终局版，2026-12-23 21:00 CST 备包，数字截 21:45 快照 round-21）

| 声称 | 证据 | 状态 |
|---|---|---|
| Omega 读 SonarQube Cloud 快照并计划 | crew/night.py omega_plan() 注入 sonar_snapshot；events.jsonl sonar_snapshot 20 次 + model_call(omega_plan, zai:glm-4.5-flash) 尝试轮次全 rc=0；5 次 model_switch 到 google:gemini-3.5-flash-lite（round-10/12/18/21/22，events.jsonl 原文核对）；round-10 实际计划出自 fallback；round-22 主调用 glm rc=0 但带 429 标记触发切换，切换事件为快照末条（21:45:02），fallback 调用 21:45:52 rc=1 在快照后不计 | 已实证，含失败/切换原样日志 |
| Tirion 无头改代码 | model_call(tirion_fix)；rc=0 仅 round-01/02/03/11 共 4 轮，done 轮中 rc=1 共 12 轮（home 权限被 VM 重启重置为主因）；冒烟 TIRION_SMOKE_OK，模型名以完成行日志为证（gemini-3.5-flash-lite），代码标签 tirion-default | 部分实证：全流程真成功 4/21，明说完成率，不以 checkpoint done 冒充；21:45 截证据非 24 轮全完成（round-22 进行中、23/24 未做；round-22 21:45:54 后 checkpoint done、Tirion rc=1） |
| Sonar 质量门 | 只声称静态分析快照：272 ncloc、bugs/vuln/code_smells 0/0/2、open issues 2（shell:S7688 ×2）、gate OK、revision 663f817（2026-12-23 晚 API 回读）；逐轮门是 target 测试套件（3→4→5 pass 演进）；sonar_snapshot 20 + sonar_error 5 = 25 次尝试，与 25 次 round_start 一一对应（含 round-10 重复启动与 round-12 三次在途启动） | 如实限定，不写 0 issues、不声称逐轮 Sonar 门 |
| ≥6h 运行 | run2 15:16:50 CST 启动，21:45:02 快照跨度 23292s（6h28m12s），process_start 18 次；23292s 三类拆分（events.jsonl 分区计算）：计划内轮间等待 14366s（900s 节奏 sleep_until_next_round 至声明唤醒时刻，等待中 host 死亡仍计计划内）+ 意外死区 7405s（进程不在且超计划唤醒、或轮内 >120s 事件间隔）+ 轮内执行 1521s = 23292s；旧口径 14383s（>120s 间隔）混算计划等待已废弃；人工干预 3 次（17:30 PATH 修复重启、17:34 与 20:58 chmod go-w ~，后两次均因 VM 重启重置 home 权限致 Tirion rc=1） | 只声称墙钟 >6h + 反复重启恢复，不声称连续计算/零干预 |
| 拔插头不重做 | 改述「checkpoint 使已完成步骤通常不重做，run2 观察到 1 次例外」；证据：18 次 process_start 后续跑、21 个 checkpoint 步；唯一例外 round-10 完成后再启动并失败（17:43:48/17:44:18）；round-12 三次启动是未 checkpoint 在途重跑，与 round-10 区分；drill.sh 脚本在仓但演练未执行，无 drill.log，自恢复证据来自 18 次 process_start，不声称演练通过 | 改述成立，演练声称删除 |
| 模型与 fallback | Omega glm-4.5-flash 显式；429/错误切 google:gemini-3.5-flash-lite 且 model_switch 入日志；Tirion 模型名以日志完成行为证 | 已实证 |
| morning report | runs/morning-report.md 每轮更新，终局版随提交包 | 已实证 |
| run1 | 08:46 启动，VM 重启死区约 6h09m 无恢复钩子，forest 拍板放弃、15:16 重跑 run2 | 一句交代，不隐藏 |
| 宿主 | 长跑在 Muse VM；Daytona 仅备用实证（sandbox started），未承载长跑 | 口径统一 |
| 公开仓 | forestsea061/nightshift-tech-debt-crew 最终版已落仓 main=a00dd58（forest 批准 push）；本地 run-night.sh 原版内嵌字面密钥绝不入仓，只推脱敏版 | 已落仓，待 peer 确认 |


## 轮次汇总表（21:45 快照，CST）

| 轮次 | 开始 | 结束 | Omega | Tirion | 测试 | 状态 |
|---|---|---|---|---|---|---|
| round-01 | 15:16:51 | 15:18:00 | glm-4.5-flash rc=0 | rc=0 | 3 pass | round_done |
| round-02 | 15:31:51 | 15:33:12 | glm-4.5-flash rc=0 | rc=0 | 4 pass | round_done |
| round-03 | 15:46:51 | 15:48:27 | glm-4.5-flash rc=0 | rc=0 | 4 pass | round_done |
| round-04 | 15:58:30 | 16:00:29 | glm-4.5-flash rc=0 | rc=1 | 4 pass | round_done |
| round-05 | 16:04:20 | 16:04:31 | - | - | - | round_failed |
| round-06 | 16:17:03 | 16:17:13 | - | - | - | round_failed |
| round-07 | 16:35:51 | 16:36:01 | - | - | - | round_failed |
| round-08 | 17:17:13 | 17:17:24 | - | - | - | round_failed |
| round-09 | 17:28:48 | 17:28:59 | - | - | - | round_failed |
| round-10 | 17:30:22,17:43:48 | 17:32:42 | gemini-3.5-flash-lite rc=0 | rc=1 | 4 pass | round_done +dup round_failed 17:44:18 |
| round-11 | 17:45:22 | 17:46:28 | glm-4.5-flash rc=0 | rc=0 | 5 pass | round_done |
| round-12 | 17:53:55,18:05:09,18:17:02（未 checkpoint 在途重跑） | 18:18:00 | gemini-3.5-flash-lite rc=0 | rc=1 | 5 pass | round_done |
| round-13 | 18:40:36 | 18:42:02 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-14 | 19:13:20 | 19:15:09 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-15 | 19:41:42 | 19:43:36 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-16 | 19:56:42 | 19:57:41 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-17 | 20:17:04 | 20:17:36 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-18 | 20:41:58 | 20:48:26 | gemini-3.5-flash-lite rc=0 | rc=1 | 5 pass | round_done |
| round-19 | 20:56:58 | 20:58:31 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-20 | 21:17:08 | 21:18:39 | glm-4.5-flash rc=0 | rc=1 | 5 pass | round_done |
| round-21 | 21:28:20 | 21:33:45 | gemini-3.5-flash-lite rc=0 | rc=1 | 5 pass | round_done |
| round-22 | 21:43:20 | -（21:45:54 done，快照后） | glm-4.5-flash rc=0 带429标记→model_switch 至 gemini（快照末条 21:45:02；fallback 21:45:52 rc=1 快照后不计） | -（快照后 rc=1） | -（快照后 5 pass） | in_progress at snapshot |

## 附带材料入口

- `demo-script.md`（≤3 分钟演示脚本）、`feedback-form.md`（提交反馈表）随仓附带；数字口径与上表一致（21:45 快照）。
