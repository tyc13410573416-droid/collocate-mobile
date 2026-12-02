# -*- coding: utf-8 -*-
"""Demo 连演冒烟脚本：三态 + 版本回滚 + 多模态 + 三跳推理，全过才可开演。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PHASE1 = ROOT / "phase1"
sys.path.insert(0, str(PHASE1))
sys.path.insert(0, str(PHASE1 / "mcp_server"))
sys.path.insert(0, str(ROOT))

import server as mcp_server  # noqa: E402
from phase2.multimodal_consistency import demo_alt_68_vs_86  # noqa: E402
from phase3 import multihop_demo  # noqa: E402
from phase3 import version_manager  # noqa: E402


def check(name: str, cond: bool, detail: str = "") -> None:
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    if not cond:
        raise SystemExit(1)


def main() -> None:
    version_manager.reset_state()

    g_pass = mcp_server.evidence_gate("ALT", 200, "male")
    check("三态 pass", g_pass["decision_gate"] == "pass", g_pass["next_action"])
    g_conflict = mcp_server.evidence_gate("ALT", 45, "male")
    check("三态 review/conflict", g_conflict["evidence_status"] == "conflict")
    g_abstain = mcp_server.evidence_gate("AFP", 8, "")
    check("三态 abstain", g_abstain["decision_gate"] == "abstain")

    impact = version_manager.propose_update("alt", "WS/T 404.1-2023修订")
    check("回滚·影响分析", impact["affected"][0]["changed"] is True)
    version_manager.apply_update("alt", "WS/T 404.1-2023修订")
    after = version_manager.evaluate("alt", 45.0, "male")
    check("回滚·新版生效", "高于参考上限" in after["next_action"])
    version_manager.rollback("alt")
    restored = version_manager.evaluate("alt", 45.0, "male")
    check("回滚·恢复", "处于参考区间内" in restored["next_action"])

    multimodal = demo_alt_68_vs_86()
    check("多模态一致性", multimodal["consistent"] is False and multimodal["conflicts"])

    multihop = multihop_demo.run()
    check("三跳推理溯源", len(multihop["trace"]) == 3 and len(multihop["sources"]) >= 2)

    print("demo smoke: ALL PASS")


if __name__ == "__main__":
    main()
