# -*- coding: utf-8 -*-
"""版本更新回滚 demo 脚本（创新③，合成案例级演示）。

场景：ALT 男 45 落在 WS/T 404.1-2012（男 9–50）与模拟 2023 修订版（男 9–40）
的差异区间。流程：当前版本评估 -> 候选更新影响分析 -> 人工确认 -> 重跑 ->
新旧对比 -> 回滚 -> 再评估。全程记录 audit log。

用法：
  python phase3/rollback_demo.py              # 只做影响分析，等待人工确认
  python phase3/rollback_demo.py --confirm    # 人工确认后完整走完并回滚
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from phase3.version_manager import (  # noqa: E402
    active_version,
    apply_update,
    compare,
    evaluate,
    propose_update,
    reset_state,
    rollback,
    versions_for,
)

REPORTS_DIR = ROOT / "phase3" / "reports"
STATUS_TEXT = {"within": "处于区间内（大致正常）", "below": "低于下限（偏低）",
               "above": "高于上限（偏高）"}


def show_eval(title: str, indicator: str, value: float, gender: str) -> dict:
    result = evaluate(indicator, value, gender)
    version = active_version(indicator)
    print(f"[{title}] {indicator.upper()} {value} {gender or '-'} "
          f"版本 {version['source_id']}：{result['decision_gate']}/{result['evidence_status']} "
          f"-> {result['next_action']}")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirm", action="store_true", help="人工确认后应用候选版本")
    parser.add_argument("--indicator", default="alt")
    parser.add_argument("--value", type=float, default=45.0)
    parser.add_argument("--gender", default="male", choices=["male", "female", ""])
    parser.add_argument("--no-reset", action="store_true", help="不重置版本状态")
    args = parser.parse_args()

    key = args.indicator.lower()
    versions = versions_for(key)
    if len(versions) < 2:
        print(f"{key} 没有两版数据，无法演示版本回滚")
        return 1
    candidate = next(v for v in versions[1:] if "模拟" in str(v.get("note", ""))) \
        if any("模拟" in str(v.get("note", "")) for v in versions[1:]) else versions[1]

    if not args.no_reset:
        reset_state()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 64)
    print("MedTrace 版本更新回滚 demo（合成数据，仅用于演示）")
    print("=" * 64)
    before = show_eval("1.当前版本评估", key, args.value, args.gender)

    impact = propose_update(key, candidate["source_id"])
    print(f"\n2.候选更新影响分析（{candidate['source_id']}，"
          f"{candidate.get('note','')}）")
    for sample in impact["affected"]:
        print(f"   受影响 {sample['id']} {sample['label']}: "
              f"{STATUS_TEXT[sample['status_before']]} -> {STATUS_TEXT[sample['status_after']]}")
    for sample in impact["unaffected"]:
        print(f"   不受影响 {sample['id']} {sample['label']}")
    print(f"   影响样本数：{len(impact['affected'])}，需人工确认后生效")

    record = {
        "indicator": key,
        "value": args.value,
        "gender": args.gender,
        "candidate": candidate,
        "before": before,
        "impact": impact,
    }
    if not args.confirm:
        print("\n3.等待人工确认：加 --confirm 再执行，或由运维在管理界面确认。")
        record["stage"] = "awaiting_confirmation"
        out = REPORTS_DIR / f"rollback_demo_{key}_pending.json"
        out.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        print(f"已写 {out}")
        return 2

    applied = apply_update(key, candidate["source_id"], operator="operator")
    print("\n3.人工确认通过，候选版本生效（audit 已记录）")
    after = show_eval("4.重跑同一样本", key, args.value, args.gender)

    diff = compare(key, args.value, args.gender,
                   applied["applied"]["previous"], candidate["source_id"])
    print(f"\n5.新旧对比：{diff['status_a']} -> {diff['status_b']} "
          f"（结论改变：{diff['changed']}）")

    rolled = rollback(key, operator="operator")
    print(f"\n6.回滚到 {rolled['rolled_back']['previous']}（audit 已记录）")
    restored = show_eval("7.回滚后再评估", key, args.value, args.gender)

    record.update({
        "stage": "completed",
        "applied": applied["applied"],
        "after": after,
        "diff": diff,
        "rollback": rolled,
        "restored": restored,
    })
    out = REPORTS_DIR / f"rollback_demo_{key}.json"
    out.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"\n完整记录已写 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
