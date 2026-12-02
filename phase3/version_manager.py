# -*- coding: utf-8 -*-
"""标准版本感知更新与回滚（阶段三·创新③核心）。

数据基础：知识库 v2 中 ALT / Cr / WBC 已各有「新旧两版、区间不同」的数据，
其中新版本明确标注「模拟版本变更，仅用于演示」。

本模块把「版本生命周期」做成确定性状态机：
  propose（影响分析） -> apply（人工确认后生效） -> re-run（重跑同一样本）
  -> compare（新旧对比） -> rollback（回滚）
每次变更都写入 audit log，保证可审计。
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
PHASE1 = ROOT / "phase1"
MCP_DIR = PHASE1 / "mcp_server"
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

from range_parser import parse_range  # noqa: E402
from gate_engine import _judge_value, _select_range, evaluate as gate_evaluate  # noqa: E402

DATA_DIR = ROOT / "phase3" / "data"
STATE_FILE = DATA_DIR / "version_state.json"
REFERENCES_FILE = MCP_DIR / "data" / "references.json"

# 合成样本登记册：用于影响分析（全部为明确标注的合成数据）
DEMO_SAMPLES: List[Dict[str, Any]] = [
    {"id": "S-ALT-45-M", "indicator": "alt", "value": 45.0, "gender": "male",
     "label": "ALT 45 男（版本冲突边界）"},
    {"id": "S-ALT-30-M", "indicator": "alt", "value": 30.0, "gender": "male",
     "label": "ALT 30 男（两版结论一致）"},
    {"id": "S-CR-100-M", "indicator": "cr", "value": 100.0, "gender": "male",
     "label": "Cr 100 男（版本冲突边界）"},
    {"id": "S-CR-70-M", "indicator": "cr", "value": 70.0, "gender": "male",
     "label": "Cr 70 男（两版结论一致）"},
    {"id": "S-WBC-9.7", "indicator": "wbc", "value": 9.7, "gender": "",
     "label": "WBC 9.7（版本冲突边界）"},
    {"id": "S-WBC-6.0", "indicator": "wbc", "value": 6.0, "gender": "",
     "label": "WBC 6.0（两版结论一致）"},
]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_references() -> Dict[str, dict]:
    items = json.loads(REFERENCES_FILE.read_text(encoding="utf-8"))
    return {str(item["key"]): item for item in items}


def versions_for(indicator: str) -> List[dict]:
    """返回该指标的全部版本：主版本 + 并列的 alternate 版本。"""
    item = load_references().get(indicator.lower())
    if not item:
        return []
    primary = {
        "source_id": item.get("source_id") or item.get("source"),
        "source_version": item.get("source_version") or "v1",
        "effective_date": item.get("effective_date") or "",
        "reference_range": item.get("reference_range"),
        "note": item.get("note", "当前版本"),
    }
    alts = item.get("versions") or []
    if isinstance(alts, dict):
        alts = [alts]
    return [primary] + [
        {
            "source_id": alt.get("source_id"),
            "source_version": alt.get("source_version"),
            "effective_date": alt.get("effective_date"),
            "reference_range": alt.get("reference_range"),
            "note": alt.get("note", "候选版本"),
        }
        for alt in alts if isinstance(alt, dict)
    ]


def _default_state() -> dict:
    active = {}
    for key, item in load_references().items():
        versions = versions_for(key)
        if len(versions) > 1:
            active[key] = versions[0]["source_id"]
    return {"active": active, "history": [], "audit_log": []}


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    state = _default_state()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    return state


def save_state(state: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def active_version(indicator: str) -> Optional[dict]:
    key = indicator.lower()
    state = load_state()
    active_id = state.get("active", {}).get(key)
    for version in versions_for(key):
        if version["source_id"] == active_id:
            return version
    versions = versions_for(key)
    return versions[0] if versions else None


def _status_under(value: float, version: dict, gender: Optional[str]) -> str:
    """检测值在指定版本区间下的方位：within / below / above。"""
    range_map = parse_range(version.get("reference_range") or "")
    r, _dim = _select_range(range_map, gender)
    return _judge_value(value, r) if r else "within"


def evaluate(indicator: str, value: float, gender: str = "") -> dict:
    """按「当前生效版本」做单版本门控（无冲突时给出确定结论）。"""
    version = active_version(indicator)
    if not version:
        return gate_evaluate(indicator, value, gender=gender, references=[])
    ref = {
        "source_id": version["source_id"],
        "source_version": version["source_version"],
        "effective_date": version["effective_date"],
        "gender_range": parse_range(version.get("reference_range") or ""),
    }
    return gate_evaluate(indicator, value, gender=gender, references=[ref])


def compare(indicator: str, value: float, gender: str,
            source_a: str, source_b: str) -> dict:
    """同一样本在两个版本下的结论对比。"""
    versions = {v["source_id"]: v for v in versions_for(indicator)}
    version_a = versions.get(source_a)
    version_b = versions.get(source_b)
    if not version_a or not version_b:
        raise ValueError(f"未知版本：{source_a} / {source_b}")
    status_a = _status_under(value, version_a, gender)
    status_b = _status_under(value, version_b, gender)
    return {
        "indicator": indicator,
        "value": value,
        "gender": gender,
        "source_a": source_a,
        "source_b": source_b,
        "status_a": status_a,
        "status_b": status_b,
        "changed": status_a != status_b,
    }


def propose_update(indicator: str, source_id: str) -> dict:
    """候选更新影响分析：列出结论会改变的合成样本，等待人工确认。"""
    key = indicator.lower()
    current = active_version(key)
    if not current:
        raise ValueError(f"指标 {indicator} 没有多版本数据")
    versions = versions_for(key)
    target = next((v for v in versions if v["source_id"] == source_id), None)
    if not target:
        raise ValueError(f"候选版本不存在：{source_id}")
    if target["source_id"] == current["source_id"]:
        raise ValueError("候选版本与当前版本相同")
    affected = []
    unaffected = []
    for sample in DEMO_SAMPLES:
        if sample["indicator"] != key:
            continue
        old_status = _status_under(sample["value"], current, sample["gender"] or None)
        new_status = _status_under(sample["value"], target, sample["gender"] or None)
        entry = {**sample, "status_before": old_status, "status_after": new_status,
                 "changed": old_status != new_status}
        (affected if entry["changed"] else unaffected).append(entry)
    return {
        "indicator": key,
        "current": current,
        "candidate": target,
        "affected": affected,
        "unaffected": unaffected,
        "requires_confirmation": True,
        "simulated": "模拟" in str(target.get("note", "")),
    }


def apply_update(indicator: str, source_id: str, operator: str = "operator") -> dict:
    """人工确认后生效。propose 必须先执行过，避免跳过影响分析。"""
    key = indicator.lower()
    impact = propose_update(key, source_id)
    state = load_state()
    previous = state["active"].get(key)
    state["active"][key] = source_id
    entry = {
        "indicator": key,
        "applied": source_id,
        "previous": previous,
        "operator": operator,
        "applied_at": now_iso(),
        "affected_count": len(impact["affected"]),
        "restored_at": None,
    }
    state["history"].append(entry)
    state["audit_log"].append({
        "action": "apply_version",
        "indicator": key,
        "source_id": source_id,
        "operator": operator,
        "at": now_iso(),
    })
    save_state(state)
    return {"applied": entry, "impact": impact}


def rollback(indicator: str, operator: str = "operator") -> dict:
    """回滚到该指标上一次生效的版本。"""
    key = indicator.lower()
    state = load_state()
    candidates = [entry for entry in state["history"]
                  if entry["indicator"] == key and not entry.get("restored_at")]
    if not candidates:
        raise ValueError(f"{key} 没有可回滚的版本变更记录")
    entry = candidates[-1]
    state["active"][key] = entry["previous"]
    entry["restored_at"] = now_iso()
    state["audit_log"].append({
        "action": "rollback_version",
        "indicator": key,
        "source_id": entry["previous"],
        "operator": operator,
        "at": now_iso(),
    })
    save_state(state)
    return {"rolled_back": entry}


def reset_state() -> dict:
    state = _default_state()
    save_state(state)
    return state
