# -*- coding: utf-8 -*-
"""为 JSON 终版与用例汇总生成代码视图页（供无头浏览器截图归档）。"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "phase2" / "reports"
TANG = REPORTS / "tang_payloads"
OUT = ROOT / "phase3" / "reports" / "html"

JSON_FILES = [
    ("pass", ROOT / "phase2" / "reports" / "submission_export.json", "三态 JSON 导出"),
    ("review", TANG / "sample_review.json", "review 版本冲突样例"),
    ("abstain", TANG / "sample_abstain.json", "abstain 拒答样例"),
    ("cr100", TANG / "cr100_conflict.json", "肌酐 100 版本冲突"),
    ("unknown", TANG / "unknown_abstain.json", "AFP 未收录拒答"),
    ("cases46", REPORTS / "phase2_test_cases.json", "46 条用例判定记录"),
]


def render_code(name: str, path: Path, title: str) -> Path:
    data = json.loads(path.read_text(encoding="utf-8"))
    pretty = json.dumps(data, ensure_ascii=False, indent=2).splitlines()
    rows = [f'<div class="row"><span class="ln">{n:03d}</span><span class="code">{html.escape(line)}</span></div>'
            for n, line in enumerate(pretty, start=1)]
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{title}</title>
<style>
body{{margin:0;background:#0b1020;font-family:'Microsoft YaHei',sans-serif;color:#dbeafe}}
.wrap{{padding:26px 32px}}.title{{font-size:24px;font-weight:700;color:#f8fafc;margin-bottom:4px}}
.sub{{color:#7c8aa5;margin-bottom:16px}}
.codebox{{background:#050a12;border:1px solid #1f2d45;border-radius:12px;padding:12px 0}}
.row{{display:flex;font:13.5px/19px Consolas,monospace;white-space:pre}}
.ln{{width:52px;flex:none;text-align:right;padding-right:12px;color:#475569;user-select:none}}
.code{{color:#bfdbfe;white-space:pre-wrap;word-break:break-word;padding-right:16px}}
</style></head><body><div class="wrap">
<div class="title">{html.escape(title)}</div><div class="sub">{len(pretty)} 行 · 合成/脱敏数据 · 仅用于工程演示</div>
<div class="codebox">{''.join(rows)}</div></div></body></html>"""
    out = OUT / f"{name}.html"
    out.write_text(page, encoding="utf-8")
    return out


def render_summary() -> Path:
    cases = json.loads((REPORTS / "phase2_test_cases.json").read_text(encoding="utf-8"))
    distribution = {"pass": 0, "review": 0, "abstain": 0}
    for item in cases:
        distribution[item["actual"]["decision_gate"]] = distribution.get(item["actual"]["decision_gate"], 0) + 1
    total = len(cases)
    mismatches = sum(1 for item in cases if not item.get("matched", True))
    bars = "".join(
        f'<div style="display:flex;align-items:center;gap:10px;margin:8px 0">'
        f'<span style="width:64px;color:#93c5fd">{gate}</span>'
        f'<span style="flex:1;background:#111c33;border:1px solid #263653;border-radius:8px;height:22px;display:block;overflow:hidden">'
        f'<span style="display:block;height:100%;width:{count / total * 100:.1f}%;background:{color}"></span></span>'
        f'<span style="color:#cbd5e1">{count}</span></div>'
        for gate, count, color in [
            ("pass", distribution["pass"], "#22c55e"),
            ("review", distribution["review"], "#f97316"),
            ("abstain", distribution["abstain"], "#64748b"),
        ])
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>用例汇总</title>
<style>body{{margin:0;background:#0b1020;color:#e2e8f0;font:16px/1.7 'Microsoft YaHei',sans-serif}}
.wrap{{padding:34px 42px;max-width:980px}}h1{{font-size:26px;margin:0 0 4px}}.sub{{color:#7c8aa5;margin-bottom:22px}}
.kpi{{display:flex;gap:14px;margin-bottom:18px}}.k{{flex:1;background:#111c33;border:1px solid #263653;border-radius:12px;padding:14px 18px}}
.k .n{{font-size:30px;font-weight:700}}.k .l{{color:#7c8aa5;font-size:13px}}</style></head><body><div class="wrap">
<h1>三态门控 46 条用例汇总</h1><div class="sub">phase2/tests/run_phase2_cases.py · 全链路（indicator + report 两级）</div>
<div class="kpi">
<div class="k"><div class="n">{total}</div><div class="l">用例总数</div></div>
<div class="k"><div class="n">{total - mismatches}</div><div class="l">与期望一致</div></div>
<div class="k"><div class="n">{mismatches}</div><div class="l">坏例</div></div>
</div>{bars}
<div class="sub">evidence_status：found 13 · conflict 11 · missing 11 · missing_info 10 · low_confidence 1</div>
</div></body></html>"""
    out = OUT / "summary.html"
    out.write_text(page, encoding="utf-8")
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, path, title in JSON_FILES:
        print(render_code(name, path, title))
    print(render_summary())
