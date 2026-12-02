# -*- coding: utf-8 -*-
"""HTTP 适配层：把 phase3.version_manager 暴露成 /api/version/* 接口。

前端（docs/static/version-demo.js）只依赖这些路径，不关心实现：
  GET  /api/version/list      指标与版本目录
  GET  /api/version/state     当前生效版本 + 审计日志
  POST /api/version/evaluate  按当前版本评估
  POST /api/version/propose   候选版本影响分析
  POST /api/version/apply     人工确认后生效
  POST /api/version/rollback  回滚到上一版本
  POST /api/version/reset     重置演示状态

所有数据为明确标注的合成数据，仅用于演示版本冲突与回滚流程。
"""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from phase3 import version_manager as vm

version_api = Blueprint("version_api", __name__, url_prefix="/api/version")


def _payload() -> dict:
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


def _fail(message: str, status: int = 400):
    return jsonify({"error": message}), status


# TODO(WBC): 本次交付包未包含 v2 版 references.json，知识库目前只有 ALT / Cr 两个指标的新旧两版。
# 拿到后端的 v2 references.json 后直接替换 phase1/mcp_server/data/references.json，
# WBC 会自动出现在 /api/version/list 里，前端与接口都无需改动。
@version_api.route("/list", methods=["GET"])
def list_versions():
    """只列出存在多个版本的指标——单版本指标没有更新/回滚可演示。"""
    references = vm.load_references()
    state = vm.load_state()
    active = state.get("active", {})
    indicators = []
    for key, item in references.items():
        versions = vm.versions_for(key)
        if len(versions) < 2:
            continue
        indicators.append({
            "indicator": key,
            "name": item.get("name", key),
            "unit": item.get("unit", ""),
            "active": active.get(key) or versions[0]["source_id"],
            "versions": [
                {
                    "source_id": version.get("source_id"),
                    "version": version.get("source_version"),
                    "effective_date": version.get("effective_date"),
                    "reference_range": version.get("reference_range"),
                    "note": version.get("note"),
                }
                for version in versions
            ],
        })
    indicators.sort(key=lambda entry: entry["indicator"])
    return jsonify({"indicators": indicators})


@version_api.route("/state", methods=["GET"])
def state():
    return jsonify(vm.load_state())


@version_api.route("/evaluate", methods=["POST", "OPTIONS"])
def evaluate():
    body = _payload()
    indicator = str(body.get("indicator") or "").strip()
    if not indicator:
        return _fail("indicator is required")
    try:
        value = float(body.get("value"))
    except (TypeError, ValueError):
        return _fail("value must be numeric")
    gender = str(body.get("gender") or "")
    try:
        return jsonify(vm.evaluate(indicator, value, gender))
    except ValueError as exc:
        return _fail(str(exc))


@version_api.route("/propose", methods=["POST", "OPTIONS"])
def propose():
    body = _payload()
    indicator = str(body.get("indicator") or "").strip()
    source_id = str(body.get("source_id") or "").strip()
    if not indicator or not source_id:
        return _fail("indicator and source_id are required")
    try:
        return jsonify(vm.propose_update(indicator, source_id))
    except ValueError as exc:
        return _fail(str(exc))


@version_api.route("/apply", methods=["POST", "OPTIONS"])
def apply_version():
    body = _payload()
    indicator = str(body.get("indicator") or "").strip()
    source_id = str(body.get("source_id") or "").strip()
    if not indicator or not source_id:
        return _fail("indicator and source_id are required")
    operator = str(body.get("operator") or "web-ui")
    try:
        return jsonify(vm.apply_update(indicator, source_id, operator))
    except ValueError as exc:
        return _fail(str(exc))


@version_api.route("/rollback", methods=["POST", "OPTIONS"])
def rollback_version():
    body = _payload()
    indicator = str(body.get("indicator") or "").strip()
    if not indicator:
        return _fail("indicator is required")
    operator = str(body.get("operator") or "web-ui")
    try:
        return jsonify(vm.rollback(indicator, operator))
    except ValueError as exc:
        return _fail(str(exc))


@version_api.route("/reset", methods=["POST", "OPTIONS"])
def reset():
    return jsonify(vm.reset_state())
