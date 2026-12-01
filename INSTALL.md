# 简历 Skill 安装说明（先选版本）

这套东西有两个版本，核心功能相同，只是入口不同：

| 版本 | 适合 | 安装说明 |
|---|---|---|
| **OpenCode 版** | 你在用 OpenCode，希望通过对话触发 | [`INSTALL-opencode.md`](INSTALL-opencode.md) |
| **通用 CLI 版** | 不用 OpenCode；任何编辑器/Agent/脚本 | [`INSTALL-generic.md`](INSTALL-generic.md) |

两个版本共用同一套核心脚本、模板和 `demo-project`；不需要同时装。

## 最快判断

- 你会说“用 resume Skill，帮我做简历”，并且 OpenCode 里能识别 Skill → **OpenCode 版**。
- 你更习惯 `python resume.py build ...`，或者想接到别的 Agent/IDE → **通用 CLI 版**。

## 共同前提

- Python 3.10+（3.12 已验证）；
- Microsoft Edge 或 Playwright Chromium（PDF 渲染）；
- Word 可选，只影响 DOCX 页数校验；
- 不需要 Node.js、数据库。

## 分发包

- `dist/resume-opencode.zip`：OpenCode 版（含 `SKILL.md`）
- `dist/resume-cli.zip`：通用 CLI 版（含 `resume.py`，不含 `SKILL.md`）
- `dist/resume-skill-manual.pdf`：安装与使用说明（两个 zip 里也各带一份 `manual.pdf`）
- `dist/resume-skill-manual-en.pdf`：English edition（两个 zip 里也各带一份 `manual-en.pdf`）

两个包都带虚构的 `demo-project`，可直接试跑；不包含真实简历/PII。

> 维护者：Yu · v2.0 · 2026-12
