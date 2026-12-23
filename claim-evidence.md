# Night Shift 声称→证据对照表（2026-12-23 开工时版，收证据时更新）

| 声称 | 证据 | 状态 2026-12-23 08:5x CST |
|---|---|---|
| Omega 读 SonarQube Cloud 快照并计划 | crew/night.py omega_plan() 把 sonar_snapshot 注入 prompt；runs/events.jsonl sonar_snapshot + model_call(omega_plan, zai:glm-4.5-flash) | 已实证：round-01 08:47 CST Omega rc=0，35.8s |
| Tirion 无头改代码 | crew/night.py tirion_fix() 调 tirion --prompt；events.jsonl model_call(tirion_fix)；target/ 变更 | 冒烟实证 TIRION_SMOKE_OK（gemini-3.5-flash-lite）；round-01 进行中 |
| 质量门过才算修复 | SonarQube Cloud 公开链接 https://sonarcloud.io/project/overview?id=forestsea061_nightshift-tech-debt-crew ；独立回读：60 ncloc、bugs/vuln/code_smells 0/0/0、open issues 0、分析 2026-12-21T06:46:05Z revision 30762de、quality gate status=NONE（无条件） | 基线已独立回读；gate=NONE 如实记录，不声称 gate PASS；本轮以测试套件为 round gate，README 已按此表述 |
| ≥6h 无人值守运行 | runs/events.jsonl process_start 2026-12-23T00:46:55Z / 08:46:55 CST，total_seconds=22200（6h10m），约 15 分钟一轮 ×24；watchdog.log | 已启动，15:00 后收尾证据 |
| 拔插头不重做 | 改述为「已 checkpoint 的步骤不重做」已落 README 与 crew/checkpoint.py docstring；drill.sh 约 10:47 CST 真实 kill -9 + watchdog 重启，runs/drill.log | 改述已落；演练已排期，待日志 |
| 具体模型与 fallback | Omega 显式 glm-4.5-flash（冒烟 OMEGA_SMOKE_OK）；429/错误切 google gemini-3.5-flash-lite 并记 model_switch；Tirion build 角色 gemini-3.5-flash-lite；每轮 model_call 记模型名/耗时/429 | 已实证冒烟；切换事件待运行日志 |
| morning report 产出 | crew/night.py morning_report() 每轮更新 runs/morning-report.md | 代码已落，样本随运行生成 |

## 宿主
- 正式运行宿主：Muse VM 无人值守进程 + watchdog（SonarQube Cloud 在 Daytona 出口不通、Tirion 二进制 640MB 不宜搬运，故未把长跑放 Daytona）。
- Daytona 已实证可起：sandbox 836da02c-a75b-44fc-8ffd-09144b30cc38，state=started，1 CPU/1GiB/3GiB，autoStopInterval=10（备用宿主，未承载长跑）。
- 公开仓 forestsea061/nightshift-tech-debt-crew 独立回读仍为单 commit 30762de（2026-12-21 push）；本目录为 2026-12-23 全新集成构建，尚未 push（push 前需 forest 确认，见开工日志）。
