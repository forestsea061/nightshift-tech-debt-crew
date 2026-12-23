# 反馈表终局草稿（字段待与提交表单对齐，数字截 21:45 快照 round-21）

- 项目：Night Shift Tech-Debt Crew
- 仓库：https://github.com/forestsea061/nightshift-tech-debt-crew（main=a00dd58 最终版已落仓）
- SonarQube Cloud：https://sonarcloud.io/project/overview?id=forestsea061_nightshift-tech-debt-crew（272 ncloc、bugs 0、vulnerabilities 0、code_smells 2、open issues 2、quality gate OK；静态分析快照，非逐轮门）
- 用到的工具：SonarQube Cloud（每轮公开 API 快照，20 次成功 5 次超时，共 25 次与 25 次 round_start 对应）、Omega / Future AGI（编排计划，glm-4.5-flash 显式、gemini-3.5-flash-lite fallback，5 次 model_switch 入日志（round-10/12/18/21/22），round-10 实际计划出自 fallback）、Tirion / Sonar（无头改码，完成行自报 gemini-3.5-flash-lite）
- 做了什么：队列化技术债任务逐轮执行，测试套件为逐轮门（3→4→5 pass），checkpoint 原子落盘，watchdog + ensure 钩子拉起，events.jsonl 全量未编辑日志，morning report 每轮更新。
- 运行时长（诚实版）：run2 2026-12-23 15:16:50 CST 启动，21:45:02 快照墙钟 23292s（6h28m12s）= 计划内轮间等待 14366s + 意外死区 7405s + 轮内执行 1521s；process_start 18 次；人工干预 3 次（两次 chmod 因 VM 重启重置 home 权限致 Tirion 失败）。run1 因 6h09m 死区无恢复钩子被放弃重跑。不声称连续计算或零干预。
- 完成轮次：21 步 checkpoint，round_done 16、失败 5（PATH 缺 npx）；全流程真成功 4/21，Tirion rc=1 共 12 轮（home 权限被 host 重启重置）。21:45 截证据非 24 轮全完成（round-22 进行中、23/24 未做）。完成率明说。
- 遇到的真问题：①watchdog 防 crew 退出、防不了 host 重启，必须有 ensure 钩子；②host 重启重置 PATH 与 home 权限，Omega/Tirion 静默 rc=1 而测试门照常放行、checkpoint 记 done——空转只能靠全量日志看见；③checkpoint done ≠ 改码成功，提交叙事必须逐轮核 rc。
- 反馈建议：Omega trust / Tirion workspace 与权限要求在 host/卷变更后应有可脚本化的非交互恢复路径；无头模式工具失败应让调用方区分「没干活」与「干完」；SonarQube Cloud 快照 API 超时应有明确重试语义。
- Demo：见 demo-script.md（≤3 分钟）；drill.sh 脚本在仓但演练未执行，自恢复证据为 18 次 process_start。
