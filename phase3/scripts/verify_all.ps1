# 一键复现：运行全部测试、生成报告与 JSON 终版，输出可留档日志。
$ErrorActionPreference = "Stop"
$py = "C:\Python314\python.exe"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root

Write-Output "== MedTrace verify_all =="
& $py phase1\mcp_server\test_gate.py
if ($LASTEXITCODE -ne 0) { throw "test_gate failed" }
& $py phase1\mcp_server\e2e_test.py
if ($LASTEXITCODE -ne 0) { throw "e2e failed" }
& $py -m unittest phase2\tests\test_gate_flow.py phase2\tests\test_multimodal_consistency.py phase3\tests\test_version_manager.py
if ($LASTEXITCODE -ne 0) { throw "unittest failed" }
& $py phase2\tests\run_phase2_cases.py
if ($LASTEXITCODE -ne 0) { throw "46 cases failed" }
& $py phase3\scripts\demo_smoke.py
if ($LASTEXITCODE -ne 0) { throw "demo smoke failed" }
& $py phase3\scripts\build_submission_final.py
if ($LASTEXITCODE -ne 0) { throw "submission final failed" }
& $py phase3\scripts\render_final_json_pages.py | Out-Null
Write-Output "== verify_all OK =="
