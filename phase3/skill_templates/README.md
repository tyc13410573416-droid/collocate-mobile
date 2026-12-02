# 可复用 Skill 工作流模板（阶段三沉淀）

两个模板都从 MedTrace 的实际实现中抽象出来，去掉医学专用内容后，
任何「多来源证据 + 确定性判定」的场景都可复用。Nexent 里可作为
Skill/提示词模板导入，配套工具用 MCP 提供。

| 目录 | 模板 | 解决什么 |
| --- | --- | --- |
| `safety_gate/` | 安全门控 | 证据冲突/缺失时阻止确定性结论（pass/review/abstain） |
| `clarification/` | 主动澄清 | 只追问一个关键字段，补充后重跑，全程记录 |

冻结字段（改字段需团队一致同意）：
`decision_gate / confidence / evidence_status / conflicts / next_action / source_versions`。
