# Changelog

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
