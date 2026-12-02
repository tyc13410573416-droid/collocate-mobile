# -*- coding: utf-8 -*-
"""构建阶段三 JSON 终版：submission_final.json。"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PHASE2 = ROOT / "phase2"
PHASE3 = ROOT / "phase3"
sys.path.insert(0, str(ROOT))

from phase2.multimodal_consistency import demo_alt_68_vs_86  # noqa: E402
from phase3.multihop_demo import run as multihop_run  # noqa: E402

TANG = PHASE2 / "reports" / "tang_payloads"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def compact_sample(name: str) -> dict:
    data = load(TANG / f"{name}.json")
    return {
        "sample_id": name,
        "report_id": data.get("report_id"),
        "decision_gate": data.get("decision_gate"),
        "evidence_status": data.get("evidence_status"),
        "confidence": data.get("confidence"),
        "conflicts": data.get("conflicts"),
        "next_action": data.get("next_action"),
        "source_versions": data.get("source_versions"),
    }


def main() -> None:
    cases = load(PHASE2 / "reports" / "phase2_test_cases.json")
    distribution = {"pass": 0, "review": 0, "abstain": 0}
    for item in cases:
        distribution[item["actual"]["decision_gate"]] += 1
    rollback = load(PHASE3 / "reports" / "rollback_demo_alt.json")
    real_image = load(PHASE2 / "reports" / "flask_image_result.json")
    graph = load(PHASE2 / "reports" / "call_graph.json")
    screenshots = sorted(path.name for path in (PHASE3 / "screenshots").glob("ch*.png"))

    bundle = {
        "project": "MedTrace",
        "competition": "华为ICT杯赛题3",
        "stage": "阶段三 · JSON 终版",
        "exported_at": date.today().isoformat(),
        "frozen_fields": ["decision_gate", "confidence", "evidence_status",
                          "conflicts", "next_action", "source_versions"],
        "compliance": {
            "synthetic_data": "全部演示数据为明确标注的合成/脱敏数据，不含真实患者信息。",
            "simulated_version": "2023修订为模拟版本，仅用于演示版本冲突/更新回滚流程。",
            "disclaimer": "结果仅供辅助参考，不构成诊断或用药建议。",
        },
        "tools": [
            {"name": "query_reference", "summary": "查参考区间（来源/版本/性别）"},
            {"name": "parse_report", "summary": "解析检验单文本与 confidence"},
            {"name": "normalize", "summary": "确定性单位换算，未知换算进入 review"},
            {"name": "check_interaction", "summary": "用药与异常指标规则核查，仅复核提示"},
            {"name": "evidence_gate", "summary": "三态门控，输出冻结 6 字段"},
        ],
        "three_state_samples": [
            compact_sample("sample_pass"),
            compact_sample("sample_review"),
            compact_sample("sample_abstain"),
        ],
        "conflict_samples": [
            compact_sample("cr100_conflict"),
            compact_sample("unknown_abstain"),
        ],
        "test_cases": {
            "total": len(cases),
            "matched": sum(1 for item in cases if item.get("matched")),
            "distribution": distribution,
            "source": "phase2/reports/phase2_test_cases.json",
        },
        "multimodal_consistency": demo_alt_68_vs_86(),
        "multihop_trace": multihop_run(),
        "version_rollback": {
            "indicator": rollback.get("indicator"),
            "value": rollback.get("value"),
            "gender": rollback.get("gender"),
            "candidate": rollback.get("candidate"),
            "before": rollback.get("before"),
            "after": rollback.get("after"),
            "diff": rollback.get("diff"),
            "rollback_audit": rollback.get("rollback"),
            "source": "phase3/reports/rollback_demo_alt.json",
        },
        "real_image_pipeline": {
            "decision_gate": real_image.get("decision_gate"),
            "evidence_status": real_image.get("evidence_status"),
            "lab_results_count": len(real_image.get("lab_results", [])),
            "uncertain_fields": real_image.get("image_transcription", {}).get("uncertain_fields"),
            "source": "phase2/reports/flask_image_result.json",
        },
        "call_graph": graph,
        "screenshots_manifest": {
            "count": len(screenshots),
            "files": screenshots,
            "index": "phase3/screenshots/INDEX.md",
        },
    }
    out = PHASE3 / "reports" / "submission_final.json"
    out.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
