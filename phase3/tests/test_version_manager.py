# -*- coding: utf-8 -*-
"""版本更新回滚状态机的单元测试（合成数据）。"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from phase3.version_manager import (  # noqa: E402
    active_version,
    apply_update,
    evaluate,
    propose_update,
    reset_state,
    rollback,
    versions_for,
)

ALT_V2 = "WS/T 404.1-2023修订"


class VersionManagerTest(unittest.TestCase):
    def setUp(self):
        reset_state()

    def test_versions_exist(self):
        versions = versions_for("alt")
        self.assertGreaterEqual(len(versions), 2)
        self.assertTrue(any("模拟" in str(v.get("note", "")) for v in versions))

    def test_default_active_is_primary(self):
        self.assertEqual(active_version("alt")["source_id"], "WS/T 404.1-2012")

    def test_propose_marks_boundary_sample_affected(self):
        impact = propose_update("alt", ALT_V2)
        self.assertTrue(impact["requires_confirmation"])
        self.assertIn("S-ALT-45-M", [s["id"] for s in impact["affected"]])
        self.assertIn("S-ALT-30-M", [s["id"] for s in impact["unaffected"]])

    def test_apply_changes_evaluation_then_rollback_restores(self):
        before = evaluate("alt", 45.0, "male")
        self.assertEqual(before["decision_gate"], "pass")
        self.assertIn("处于参考区间内", before["next_action"])
        apply_update("alt", ALT_V2, operator="tester")
        self.assertEqual(active_version("alt")["source_id"], ALT_V2)
        after = evaluate("alt", 45.0, "male")
        self.assertIn("高于参考上限", after["next_action"])
        rollback("alt", operator="tester")
        self.assertEqual(active_version("alt")["source_id"], "WS/T 404.1-2012")
        restored = evaluate("alt", 45.0, "male")
        self.assertIn("处于参考区间内", restored["next_action"])

    def test_rollback_without_history_raises(self):
        with self.assertRaises(ValueError):
            rollback("alt")

    def test_unknown_version_rejected(self):
        with self.assertRaises(ValueError):
            propose_update("alt", "NO-SUCH-VERSION")

    def test_same_version_rejected(self):
        with self.assertRaises(ValueError):
            propose_update("alt", "WS/T 404.1-2012")

    def test_audit_log_has_both_actions(self):
        apply_update("alt", ALT_V2, operator="tester")
        rollback("alt", operator="tester")
        state = __import__("phase3.version_manager", fromlist=["load_state"]).load_state()
        actions = [entry["action"] for entry in state["audit_log"]]
        self.assertIn("apply_version", actions)
        self.assertIn("rollback_version", actions)


if __name__ == "__main__":
    unittest.main()
