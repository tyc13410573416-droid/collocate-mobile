# 复现步骤（占位，阶段三填充细节）

## 1. 环境

- Python 3.10+（本机固定使用 `C:\Python314\python.exe`，含 fastmcp 4.2.0）
- Docker Desktop + Nexent v2.8.1（真实图片链路用）

## 2. 纯规则演示（不需要 Nexent）

```powershell
cd MedTrace
python phase1\mcp_server\test_gate.py
python phase1\mcp_server\e2e_test.py
python -m unittest phase2\tests\test_gate_flow.py phase2\tests\test_multimodal_consistency.py
python phase2\tests\run_phase2_cases.py
```

## 3. 本地网页（Mock 模式）

```powershell
python phase1\app.py
# 浏览器打开 http://127.0.0.1:5050
```

## 4. 真实 Nexent 图片链路

先启动 Nexent（Docker compose 在部署机），确认 MCP 3001 可连：

```powershell
python phase1\mcp_server\server.py --http 3001
```

再以两段式启动前端（`NEXENT_API_KEY` 为本机会话 JWT）：

```powershell
$env:NEXENT_IMAGE_MODE = 'two-stage'
$env:NEXENT_BASE_URL = 'http://127.0.0.1:5014/api'
$env:NEXENT_IMAGE_AGENT_ID = '3'
$env:NEXENT_API_KEY = '<token>'
$env:NEXENT_ATTACHMENT_BUCKET = 'nexent'
python phase1\app.py
```

视觉模型使用 `glm-4v-flash`（`max_tokens=1024`），对应数据库
`model_record_t.model_id=4`。

## 5. 版本更新回滚 demo

```powershell
python phase3\rollback_demo.py              # 影响分析，等待人工确认
python phase3\rollback_demo.py --confirm    # 确认后完整走完并回滚
python -m unittest phase3\tests\test_version_manager.py
```

网页可视化：启动前端后打开 `http://127.0.0.1:5050/rollback`，接口前缀
`/api/version/`（state/list/propose/apply/rollback/evaluate/reset）。

## 6. 交付物

- 三态用例与判定记录：`phase2/reports/`
- 前端联调数据包：`phase2/reports/tang_payloads/`
- 后端证据与截图：`phase2/reports/backend_evidence/`
- 回滚记录：`phase3/reports/`
