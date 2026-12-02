# -*- coding: utf-8 -*-
"""从 Nexent 数据库读取 Agent 3 的工具/技能绑定，渲染编排证据页。"""
from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "phase3" / "reports" / "html" / "orchestration.html"


def psql(sql: str) -> str:
    proc = subprocess.run([
        "docker", "exec", "-e", "PGPASSWORD=nexent@4321", "nexent-postgresql",
        "psql", "-U", "root", "-d", "nexent", "-At", "-F", "\t", "-c", sql,
    ], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.stdout or ""


def main() -> None:
    tools = [line.split("\t") for line in psql(
        "select info.name, info.source, info.class_name, ti.enabled "
        "from nexent.ag_tool_instance_t ti "
        "join nexent.ag_tool_info_t info on info.tool_id=ti.tool_id "
        "where ti.agent_id=3 and coalesce(ti.delete_flag,'N')<>'Y' "
        "order by ti.tool_id, ti.version_no;").strip().splitlines() if line.strip()]
    seen, unique = set(), []
    for row in tools:
        key = tuple(row[:3])
        if key not in seen:
            seen.add(key)
            unique.append(row)
    rows = "".join(
        f"<tr><td>{html.escape(r[0])}</td><td>{html.escape(r[1])}</td>"
        f"<td>{html.escape(r[2])}</td><td>{'启用' if r[3] == 't' else '停用'}</td></tr>"
        for r in unique)
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>Agent 编排</title>
<style>body{{margin:0;background:#0b1020;color:#e2e8f0;font:16px/1.7 'Microsoft YaHei',sans-serif}}
.wrap{{padding:34px 44px;max-width:1100px}}h1{{font-size:27px;margin:0 0 4px}}.sub{{color:#7c8aa5;margin-bottom:20px}}
.card{{background:#111c33;border:1px solid #263653;border-radius:14px;padding:16px 20px;margin-bottom:16px}}
table{{width:100%;border-collapse:collapse;font-size:15px}}th,td{{border-bottom:1px solid #263653;padding:9px 7px;text-align:left}}
th{{color:#93c5fd}}.tag{{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12.5px;font-weight:700}}
.mcp{{background:#14532d;color:#86efac}}.local{{background:#1e3a5f;color:#93c5fd}}
.flow{{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:14.5px;margin-top:10px}}
.node{{background:#172554;border:1px solid #334155;border-radius:9px;padding:7px 12px}}</style></head><body><div class="wrap">
<h1>Nexent Agent 编排（medtrace_image_agent · 工具绑定）</h1>
<div class="sub">数据来自 Nexent 数据库 ag_tool_instance_t（agent_id=3），非手工拼图</div>
<div class="card"><table><tr><th>工具</th><th>来源</th><th>实现</th><th>状态</th></tr>{rows}</table></div>
<div class="card"><div class="sub" style="margin:0 0 8px">运行顺序</div>
<div class="flow"><span class="node">analyze_image</span>→<span class="node">parse_report</span>→
<span class="node">query_reference</span>→<span class="node">evidence_gate</span>→
<span class="node">汇总输出</span></div>
<div class="sub" style="margin-top:12px">MCP 服务器：medical-report-agent @ host.docker.internal:3001/mcp · 规则先行，模型只做说明</div></div>
</div></body></html>"""
    OUT.write_text(page, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
