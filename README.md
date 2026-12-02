# MedTrace · 医疗决策智能体

> 华为 ICT 大赛 · 创新赛 · 赛题 3：检验报告解读与用药禁忌核查
> 在线演示：<https://tyc13410573416-droid.github.io/collocate-mobile/>

MedTrace 把一张检验单变成**可核对、可追溯、可拦截**的解读：先由 Nexent Agent 与 MCP 工具把报告结构化、查知识库、跑规则门控，再由前端把"证据够不够"这件事直接画在页面上——证据齐全才给结论，来源冲突就停下等人工确认，知识库没有就明确拒答。

> 全部演示数据均已标注为合成数据；结果仅用于报告理解与工程联调，不构成诊断或用药建议。

---

## 一、设计原则：不直接让大模型下结论

大模型负责**调用工具**，判定由**确定性规则**给出：

```
检验单图片/文本
      │
      ▼
Nexent Agent ──调用──► MCP 工具链（parse_report / normalize / query_reference /
      │                              evidence_gate / check_interaction）
      ▼
确定性门控（pass / review / abstain）
      ▼
前端四视图渲染：绿卡通过 · 橙卡复核 · 灰卡拒答 · 灰卡缺信息
```

模型不写检验值、不改参考范围；门控结果由规则引擎产出，前端只负责如实呈现。

## 二、核心能力

### 1. 三态门控与四视图

| 后端 `decision_gate` | 前端表现 | 演示样本 |
| --- | --- | --- |
| `pass` | 绿色横幅，展示带来源解读、推理链、知识图谱 | R012（ALT 200） |
| `review`（证据冲突） | 橙色横幅，两版参考区间并列，不给确定结论 | R005、CR100（肌酐 100） |
| `review`（缺关键信息） | 橙色横幅 + 性别追问弹窗 | R013 |
| `abstain` | 灰色横幅，隐藏解读正文，保留审计轨迹与免责声明 | R006、AFP（知识库未收录） |

四种视图共用同一套后端三态，页面不会把 `review` 升级成 `pass`。

### 2. Nexent Agent 编排

- 平台：Nexent v2.8.1，通过原生 `analyze_image` 视觉链路读取图片
- 路由模型：本机 Qwen3-1.7B（llama.cpp CPU）负责决定调用哪个工具
- 视觉模型：`glm-4v-flash`（服务端配置，前端不接触密钥）
- 两段式与 Flask 代理两种接入方式都支持，失败时不伪造结果

### 3. MCP 工具链

`phase1/mcp_server/` 提供 5 个工具，可独立做 HTTP/stdio 调用：

| 工具 | 作用 |
| --- | --- |
| `parse_report` | 从报告文本抽取指标、数值、单位 |
| `normalize` | 单位标准化（如 g/dL → g/L） |
| `query_reference` | 按指标查知识库条目（34 条，带 `source_id / version / effective_date`） |
| `evidence_gate` | 按参考范围与性别/年龄给出 `pass / review / abstain` |
| `check_interaction` | 用药与指标规则核查，只返回复核提示 |

### 4. 多模态输入

图片、PDF、文本三种模态读同一个指标时会做一致性校验；图片路径保留原始 OCR 转录与未确认字段，供人工逐项核对。

### 5. 移动端分步视图

≤820px 自动切换：Step 1 只显示输入与底部固定提交栏，点击生成后切到 Step 2 只显示结果，顶部有「返回重新输入」。桌面端仍是左右分栏，两者共用同一套资源。

### 6. 知识库版本更新与回滚

结果页底部与「关于本演示」都提供入口：指标版本列表 → 影响分析（候选版本会让哪些样本结论反转）→ 人工确认更新 → 需要时一键回滚，全程写审计日志。

> 实现位于 `phase3/`（`version_manager.py` 状态机 + `web.py` 的 `/api/version/*`），由 `phase1/app.py` 注册，开箱可用。前端入口在接口不可用时会进入**明确标注**的本机演示模式，不会伪装成真实结果。

## 三、数据契约（前端消费的关键字段）

| 字段 | 说明 |
| --- | --- |
| `decision_gate` | `pass` / `review` / `abstain`，唯一的结论开关 |
| `evidence_status` | `found` / `conflict` / `missing_info` / `low_confidence` / `missing` |
| `conflicts[]` | 冲突字段、两版来源、各自判定位置（`position_a/b`） |
| `next_action` | 给用户的人话提示 |
| `clarification` | 缺信息时追问的字段（如性别） |
| `citations[]` | 可点击溯源的来源卡片 |
| `trace_log[]` | 审计轨迹（步骤、状态、耗时） |

## 四、目录结构

```
.
├── index.html                 # 根目录跳转，Pages 实际入口是 docs/
├── docs/                      # 静态前端（GitHub Pages 直接发布）
│   ├── index.html             # 工作台主页面（demo 模式）
│   └── static/
│       ├── app.js             # 表单、请求、结果渲染
│       ├── gate-ui.js         # 四态门控渲染、性别弹窗
│       ├── mobile-flow.js/css # 移动端分步视图
│       ├── image-upload.js    # 图片上传与结果回执
│       ├── image-review.js    # 人工核对数值
│       ├── version-demo.js/css# 版本更新与回滚面板
│       ├── real-demo-cases.js # 后端录制的真实样本回放
│       └── gate-fixtures.js   # 静态页离线样本
├── phase1/                    # Flask 前端 + 规则引擎 + MCP
│   ├── app.py                 # 页面与 /api/* 代理（静态目录指向 docs/static）
│   ├── analysis_engine.py     # 本地演示引擎
│   ├── mock_nexent_api.py     # Mock Nexent 服务
│   ├── templates/index.html   # Flask 页面模板（api 模式）
│   ├── mcp_server/            # 5 个 MCP 工具 + 34 条参考库
│   └── docs/                  # 接口契约与门控验收说明
├── phase2/                    # Nexent 客户端、图片链路、人工核对、浏览器测试
├── phase3/                    # 版本更新与回滚（状态机 + HTTP 适配 + 单测）
├── Dockerfile / render.yaml   # 容器与托管平台配置
└── .env.example               # 服务端环境变量样例（不含任何密钥）
```

## 五、本地运行

### 方式一：纯静态（零依赖，最快）

```powershell
# 仓库根目录
python -m http.server 8080 --directory docs
# 打开 http://127.0.0.1:8080
```

无需后端，样本结果来自 `gate-fixtures.js`，页面会明确标注为演示数据。

### 方式二：Flask + Mock（推荐本地联调）

```powershell
cd phase1
pip install -r requirements.txt
python mock_nexent_api.py     # Mock Nexent，默认 5051
python app.py                 # 工作台，默认 5050
```

打开 <http://127.0.0.1:5050>。Flask 直接复用 `docs/static` 的前端资源，因此本地与线上是同一套界面。

### 方式三：接真实 Nexent（可选）

```powershell
$env:NEXENT_IMAGE_MODE = 'two-stage'
$env:NEXENT_BASE_URL   = 'http://127.0.0.1:5014/api'
$env:NEXENT_IMAGE_AGENT_ID = '3'
$env:NEXENT_API_KEY    = '<本机服务端会话令牌>'
python phase1\app.py
```

密钥只放在服务端环境变量里，**不要写进页面或提交到仓库**。

### 给队友：用在线页连本机后端

1. 后端机器用隧道暴露 Flask，例如 `cloudflared tunnel --url http://127.0.0.1:5050`
2. 打开在线演示页 →「关于本演示」→ 填 `https://xxxx.trycloudflare.com` → 保存并检查连接
3. 地址存在浏览器本地；每次隧道重启后重新填一次即可

前端页面里没有任何隧道地址，也不接受带密钥的 URL。

### 方式四：版本更新与回滚演示

```powershell
python phase3\rollback_demo.py            # 影响分析，等待人工确认
python phase3\rollback_demo.py --confirm  # 确认后完整走完并回滚
python -m unittest phase3\tests\test_version_manager    # 8 项单测
```

网页入口在「关于本演示」面板和结果页底部，走 /api/version/*。当前仓库的知识库收录了 **ALT / Cr** 两个指标的新旧两版（新版本为明确标注的模拟修订）；WBC 因缺少数值未收录多版本，面板只列出可用指标。

## 六、测试

```powershell
# Python 规则与门控
python -m unittest phase1/test_prompt_contract.py phase2/test_nexent_client.py `
    phase2/tests/test_gate_flow.py phase2/tests/test_image_handoff.py `
    phase2/tests/test_image_review.py phase2/tests/test_local_image.py
python phase1/mcp_server/test_gate.py

python -m unittest phase3\tests\test_version_manager    # 版本状态机：影响分析/生效/回滚/审计

# 浏览器回归（Playwright CLI 驱动，位于 phase2/tests/*.browser.js）
node phase2/tests/mobile-flow.browser.js
node phase2/tests/image-review.browser.js
```

## 七、安全约定

- 仓库不含任何 API Key、密码或会话令牌；`.env`、`*.log`、`phase1/logs/` 均已在 `.gitignore` 中忽略
- 视觉模型与 Nexent 密钥只存在于服务端环境变量
- 前端请求的后端地址来自 UI 输入或运行时自动发现，代码中没有写死的隧道域名
- 上传文件限制 10 MB，仅接受 JPG / PNG / WebP / PDF；原始 OCR 与人工修改记录都保留

## 八、已知边界

- 当前知识库为 34 条参考条目摘要，不是标准全文，页码与适用条件仍需人工核验
- 图片识别依赖本机 OCR 与视觉模型，模糊、倾斜、复杂长图可能返回复核；OCR 评分未校准，不等于正确率
- `pass` 只表示证据允许输出，**不表示指标正常**
- 版本回滚：`phase3/` 已随仓库提供，但目前只收录 ALT / Cr 两版数据；**WBC 待补**（见下方 TODO），拿到后端 v2 版 `references.json` 后替换即可，面板会自动多出该指标
- 未接入付费模型、云主机或收费 OCR

## 九、待办（TODO）

- **WBC 多版本数据待补**：`phase1/mcp_server/data/references.json` 目前只给 ALT / Cr 加了 `versions`（数值取自阶段二冲突载荷与阶段三回滚记录）。等后端提供 v2 版 `references.json` 后整体替换该文件即可，`/api/version/list` 会自动多出 WBC，前端不用改。
- 知识库仍为 34 条条目摘要；页码与适用条件待核验。

## 十、版本记录

| 版本 | 内容 |
| --- | --- |
| `20261202-phase3` | 接入阶段三版本回滚：`/api/version/*` 路由、ALT/Cr 双版本知识库、8 项单测 |
| `20261201-version-demo` | 移动端分步视图打磨、录制样本回放、版本更新与回滚面板 |
| `20261125-mobile-steps` | 移动端 Step 1 / Step 2 分步视图 |
| `20261123-native-vision` | Nexent 原生图片链路、四态门控 UI |
