# MedTrace（开源仓库骨架）

华为 ICT 杯赛题 3 · 医疗检验报告解读与用药核查 demo。主打创新：
**证据冲突感知的安全决策门控（pass / review / abstain）**，附带版本更新回滚
与主动澄清。

> 所有演示数据均为明确标注的合成/脱敏数据；本仓库不包含真实患者信息。
> 结果仅作工程演示，不构成诊断或用药建议。

## 目录

```text
phase1/             Flask 前端 + 合成数据 + 接口文档
phase1/mcp_server/  query_reference / parse_report / normalize /
                    check_interaction / evidence_gate
phase2/             Nexent HTTP 客户端、真实图片两段式链路、报告与证据
phase3/             版本更新回滚、可复用 Skill 模板、开源仓库骨架
docs/               架构图与复现步骤
```

## 快速开始

见 [docs/REPRODUCTION.md](docs/REPRODUCTION.md)。无真实 Nexent 时可用 Mock
模式跑通全部三态演示。

## 状态

- 阶段二（联调与创新攻坚）：已完成，见 `phase2/reports/PHASE2_COMPLETION.md`。
- 阶段三（进阶创新与包装）：进行中，见 `phase3/README.md`。

## 许可与归属

许可证文件待定稿；架构图等素材来源见 `docs/`。项目内置的 Nexent 适配说明
对应 Nexent v2.8.1，与 ModelEngine-Group/nexent 无代码包含关系。
