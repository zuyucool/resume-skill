# Changelog

## v2.1.0 — 2026-12

- 新增 Windows 双击入口 `start.cmd`：建项目 / 体检 / 导师稿 / 紧凑一页 / 正式终稿 / 美化 / 打开输出。
- 新增 `samples/`：三套版式的虚构 PDF/DOCX 成品，安装前可直接预览。
- `demo-project` 改为完全虚构的产品经理/用户增长人物，避开真实用户的行业、公司与职业路径。
- README 增加双击入口与样例入口（中英文）。
- 发布包继续包含中英文 PDF 手册与 demo。

## v2.0.0 — 2026-12

- 三种模式：`mentor` / `beautify` / `auditor`。
- 三套版式：`classic-2p` / `compact-1p` / `sidebar-2p`；layout 与 content 解耦。
- 新增通用 CLI：`resume.py`（`init` / `doctor` / `layouts` / `qc` / `render` / `build`）。
- DOCX 可二编：单栏、真标题、命名样式、页眉页脚、无布局表格/文本框。
- 正式终审改为一次确认：`--confirm` 自动写 `_audit/manual.json`，不需要用户编辑 JSON。
- 新增 `INSTALL.md` 版本选择 + `INSTALL-opencode.md` / `INSTALL-generic.md`。
- 新增 13 页 PDF 安装与使用说明（`dist/resume-skill-manual.pdf`）。
- 新增英文 README（`README.en.md`）与 12 页英文 PDF 手册（`dist/resume-skill-manual-en.pdf`）；英文内容可渲染，完整 UI 本地化在路线图中。
- 新增两个分发包：`resume-opencode.zip` / `resume-cli.zip`。
- 隐私：文档示例与 demo 全部改为虚构数据；分发 zip 不含真实简历/PII。
- 测试：fixtures 5/5、confirm 6/6、layouts 12/12。

## v1.0.0 — 2026-11

- 初版简历审计 Skill：主张—证据账本、G1–G4 门禁、practical/strict 双模式、DOCX/PDF 两页版。
