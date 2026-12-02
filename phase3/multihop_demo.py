# -*- coding: utf-8 -*-
"""跨文档三跳推理 demo（合成数据）：指标 → 疾病提示 → 用药复核。

对应评分点“跨文档多跳知识推理、决策链路可溯源”。每一跳都带来源编号：
  第1跳 parse_report + query_reference：血肌酐 130 μmol/L（男）
  第2跳 疾病提示：肌酐偏高 → 可能提示肾功能不全（WS/T 404.5-2012 临床意义）
  第3跳 check_interaction：正在服用二甲双胍 → 肾功能相关复核提示（说明书规则）
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MCP_DIR = ROOT / "phase1" / "mcp_server"
sys.path.insert(0, str(MCP_DIR))

import server as mcp_server  # noqa: E402

REPORTS_DIR = ROOT / "phase3" / "reports"


def run() -> dict:
    text = "合成数据：患者男性，服用二甲双胍。血肌酐（Cr）为 130 μmol/L。"
    parsed = mcp_server.parse_report(text)
    item = next(x for x in parsed.get("items", []) if x.get("indicator") == "Cr")
    reference = mcp_server.query_reference("Cr")
    gate = mcp_server.evidence_gate("Cr", float(item["value"]), "male")
    interaction = mcp_server.check_interaction(
        [{"drug_name": "二甲双胍"}],
        [{"abbreviation": "Cr", "status": "high"}],
    )
    trace = [
        {"hop": 1, "step": "指标抽取与参考区间", "result": {
            "indicator": "Cr", "value": item["value"], "unit": item["unit"],
            "source_id": reference.get("source_id"),
            "source_version": reference.get("source_version"),
            "reference_range": reference.get("reference_range"),
        }},
        {"hop": 2, "step": "疾病提示（非诊断）", "result": {
            "clinical_significance": reference.get("clinical_significance"),
            "inference": "偏高：可能提示肾功能不全或肾小球滤过率下降（需结合临床，非诊断结论）",
            "source_id": reference.get("source_id"),
        }},
        {"hop": 3, "step": "用药与异常指标规则核查", "result": {
            "warnings": interaction.get("warnings"),
            "next_action": interaction.get("next_action"),
        }},
    ]
    return {
        "demo": "跨文档三跳推理（合成数据）",
        "exported_at": date.today().isoformat(),
        "input": text,
        "decision_gate": gate.get("decision_gate"),
        "evidence_status": gate.get("evidence_status"),
        "trace": trace,
        "sources": [value for value in dict.fromkeys(
            [step["result"].get("source_id") for step in trace]
            + [w.get("source_id") for w in interaction.get("warnings", [])]
        ) if value],
        "disclaimer": "仅用于工程演示，不构成诊断或用药建议。",
    }


if __name__ == "__main__":
    result = run()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORTS_DIR / "multihop_demo.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
