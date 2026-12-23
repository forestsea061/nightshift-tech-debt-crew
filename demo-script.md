# Demo 脚本终局版（≤3 分钟，数字截 21:45 快照 round-21，录制时以终局回读为准）

录制方案：终端录屏，全程只展示公开仓与日志文件，不出现本地 run-night.sh 原版与任何密钥。

- 0:00–0:25 问题与架构：无人值守技术债 crew——SonarQube Cloud 静态快照 → Omega（glm-4.5-flash 显式）计划 → Tirion 无头改码 → 测试套件逐轮门 → checkpoint。展示公开仓 README 与 crew/。
- 0:25–0:50 SonarQube Cloud 实页：272 ncloc、bugs/vuln 0/0、code_smells 2、open issues 2、gate OK；说明它只是每轮快照输入，逐轮门是测试套件。
- 0:50–1:35 一轮真实日志：round-01（或 round-11）sonar_snapshot → omega_plan rc=0 → tirion_fix rc=0 → verify 5 tests → round_done → checkpoint。
- 1:35–2:30 故障与恢复（最实的一段）：run1 死区 6h09m 被放弃；run2 host 反复重启、18 次 process_start、23292s 中计划等待 14366s/意外死区 7405s/轮内执行 1521s，checkpoint 通常不重做（round-10 一次例外）；round-05..09 PATH 失败、Tirion 权限 rc=1 共 12 轮、全流程真成功 4/21——失败不删、日志未编辑、完成率明说。
- 2:30–3:00 morning report 与限定声称：checkpoint 通常不重做（1 次例外明说）；墙钟 6h28m 但非连续计算、干预 3 次、21:45 截证据非 24 轮全完成；卖点是可恢复 + 全量可审计。
