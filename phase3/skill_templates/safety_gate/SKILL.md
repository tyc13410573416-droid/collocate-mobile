# 安全门控（Safety Gate）可复用工作流模板

## 一句话说明

在“有结论风险”的环节前加一道**确定性规则门控**：规则先行，模型只做说明。

## 三态

| decision_gate | 触发 | 行为 |
| --- | --- | --- |
| `pass` | 证据唯一、字段齐全、置信度 ≥ 阈值 | 允许展示带来源结论 |
| `review` | 来源冲突 / 关键字段缺失 / 置信度不足 | 只给说明与预警，不给确定性结论 |
| `abstain` | 查无此物 / 没有任何数值 | 拒答并给出替代行动 |

## 冻结输出字段

```json
{
  "decision_gate": "pass|review|abstain",
  "confidence": 0.0,
  "evidence_status": "found|conflict|missing_info|low_confidence|missing",
  "conflicts": [],
  "next_action": "",
  "source_versions": []
}
```

## 判定顺序（规则引擎，不依赖模型）

1. 无数值 / 无依据 → `abstain`。
2. 关键字段缺失（如分性别的指标缺性别）→ `review/missing_info`，附澄清字段。
3. 置信度低于阈值 → `review/low_confidence`。
4. 多来源版本下同一数值结论相反 → `review/conflict`，列出两个来源与差异。
5. 否则 → `pass`，并给出数值相对区间的方位。

## 接入步骤

1. 用 MCP 暴露 `evidence_gate` 工具（确定性 Python 规则）。
2. Agent 提示词写入三态行为约束：`review/abstain` 时禁止生成确定性结论。
3. 前端只按 `decision_gate` 渲染颜色与提示，不改写门控结论。
4. 每次调用保留 `trace_log` 与来源编号，保证可审计。

## 复用到新场景的检查表

- [ ] 冻结字段与前后端一致
- [ ] 每个状态至少 8 条测试用例
- [ ] 冲突样例必须医学/业务上说得通，模拟数据明确标注
- [ ] 免责声明与“仅辅助参考”表述齐全
