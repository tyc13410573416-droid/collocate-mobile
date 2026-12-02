# 阶段三进度（2026-11-30 启动）

阶段三：12.01–12.06，进阶创新与包装。后端侧任务与状态：

| 任务 | 状态 |
| --- | --- |
| 版本更新回滚 demo（更新→影响→确认→重跑→对比→回滚） | ✅ 已跑通（`phase3/rollback_demo.py`，8 个单测） |
| Skill 模板沉淀（安全门控 + 澄清） | ✅ 已产出 `phase3/skill_templates/` |
| GitCode 仓库骨架 + README + 复现步骤 | ✅ 已产出 `phase3/gitcode/` |
| 前端可视化回滚（`/rollback` 页面 + `/api/version/*` 接口） | ✅ 已上线 |
| 截图编号归档 ≥40 张 | ✅ 已完成（40 张，`phase3/screenshots/` + INDEX.md） |
| 跨文档三跳推理 demo（指标→疾病→用药） | ✅ 已产出 `phase3/multihop_demo.py` + JSON |
| JSON 终版 | ✅ 已产出 `phase3/reports/submission_final.json` |
| 录屏脚本与连演台词 | ✅ 已产出 `phase3/recording/录屏脚本_3分钟.md` |
| 一键复现脚本 + 附件预打包 | ✅ `phase3/scripts/verify_all.ps1`、`package_attachments.ps1` |
| 12.06 对照赛题逐条核对附件 + 《缺口清单》 | ⚠️ 初稿已出（`reports/缺口清单_初稿.md`），12.06 终审 |
| 3 分钟录屏实拍（等万嘉宜脚本，汤剪辑） | ⏳ 待做 |

运行入口：

```powershell
python phase3\rollback_demo.py --confirm
python -m unittest phase3\tests\test_version_manager.py
```

回滚记录样例：`phase3/reports/rollback_demo_alt.json`。

网页回滚演示：`http://127.0.0.1:5050/rollback`；接口前缀 `/api/version/`。
