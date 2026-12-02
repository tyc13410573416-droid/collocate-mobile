# -*- coding: utf-8 -*-
"""把版本回滚 demo 记录渲染成证据页（供 Edge 无头截图归档）。"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "phase3" / "reports" / "rollback_demo_alt.json"
OUT = ROOT / "phase3" / "reports" / "rollback_evidence.html"
PNG = ROOT / "phase3" / "reports" / "rollback_demo.png"


def main() -> None:
    data = json.loads(RECORD.read_text(encoding="utf-8"))
    before, after = data["before"], data["after"]
    restored = data["restored"]
    diff = data["diff"]
    candidate = data["candidate"]
    affected = data["impact"]["affected"]
    audit = json.dumps({
        "rollback": data["rollback"]["rolled_back"],
        "diff": diff,
    }, ensure_ascii=False, indent=2)
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>版本回滚 demo</title>
<style>
body{{margin:0;background:#0f172a;color:#e2e8f0;font:16px/1.7 'Microsoft YaHei',sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:36px 44px}}
h1{{font-size:30px;margin:0 0 4px}}.sub{{color:#94a3b8;margin-bottom:24px}}
.card{{background:#111c33;border:1px solid #263653;border-radius:14px;padding:18px 22px;margin-bottom:16px}}
.step{{color:#93c5fd;font-weight:700;margin-bottom:6px}}
.big{{font-size:22px;font-weight:700}}
.green{{color:#4ade80}}.orange{{color:#fdba74}}.dim{{color:#94a3b8}}
pre{{white-space:pre-wrap;background:#0a1222;border:1px solid #263653;border-radius:10px;padding:14px;font:13px/1.55 Consolas,monospace;color:#bfdbfe}}
table{{width:100%;border-collapse:collapse;font-size:15px}}th,td{{border-bottom:1px solid #263653;padding:8px 6px;text-align:left}}th{{color:#93c5fd}}
</style></head><body><main>
<h1>标准版本更新与回滚 demo（合成数据）</h1>
<div class="sub">MedTrace · 阶段三创新③ · ALT 45 男 · 当前版本 WS/T 404.1-2012 ↔ 模拟 2023 修订版</div>

<div class="card"><div class="step">1 当前版本评估</div>
<div class="big"><span class="green">{before['decision_gate']}</span> / {before['evidence_status']}
&nbsp;<span class="dim">{html.escape(before['next_action'])}</span></div></div>

<div class="card"><div class="step">2 候选更新影响分析（{html.escape(candidate['source_id'])}，{html.escape(candidate['note'])}）</div>
<table><tr><th>样本</th><th>更新前</th><th>更新后</th><th>结论改变</th></tr>
{''.join(f"<tr><td>{html.escape(s['label'])}</td><td>{s['status_before']}</td><td>{s['status_after']}</td><td>{'是' if s['changed'] else '否'}</td></tr>" for s in affected)}
{''.join(f"<tr><td>{html.escape(s['label'])}</td><td>{s['status_before']}</td><td>{s['status_after']}</td><td>{'是' if s['changed'] else '否'}</td></tr>" for s in data['impact']['unaffected'])}
</table></div>

<div class="card"><div class="step">3 人工确认后生效（audit 已记录）</div>
<div class="big">operator 确认 → 候选版本成为当前版本</div></div>

<div class="card"><div class="step">4 重跑同一样本</div>
<div class="big"><span class="orange">{after['decision_gate']}</span> / {after['evidence_status']}
&nbsp;<span class="dim">{html.escape(after['next_action'])}</span></div></div>

<div class="card"><div class="step">5 新旧对比</div>
<div class="big">{diff['status_a']} → {diff['status_b']} <span class="orange">（结论改变）</span></div></div>

<div class="card"><div class="step">6-7 回滚并再评估</div>
<div class="big">回滚到 {data['rollback']['rolled_back']['previous']} 后：
<span class="green">{restored['decision_gate']}</span> · {html.escape(restored['next_action'])}</div>
<pre>{html.escape(audit)}</pre></div>

<div class="sub">模拟版本变更仅用于演示；合成/脱敏数据，不构成诊断或用药建议。</div>
</main></body></html>"""
    OUT.write_text(page, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
