# 简历 Skill 安装说明（通用 CLI 版）

> 适合：不用 OpenCode，或想接到 Cursor / Claude Code / VS Code / 脚本 / 手动使用。
> 不需要 `SKILL.md`，只需要 Python 和命令行。

## 1. 需要什么

| 项 | 要求 |
|---|---|
| 系统 | Windows / macOS / Linux |
| Python | 3.10+（3.12 已验证） |
| PDF 渲染 | Microsoft Edge，或 Playwright Chromium |
| Word | 可选，只影响 `--verify-docx` |

## 2. 安装

### 第 1 步：放 Skill

把 `resume-cli` 文件夹放到任意位置，例如：

```text
C:\tools\resume-skill\
```

目录里应有 `resume.py`、`scripts\`、`templates\`、`examples\`。

### 第 2 步：装依赖

```powershell
cd C:\tools\resume-skill
python -m pip install -r requirements.txt
```

没有 Edge 时：

```powershell
python -m playwright install chromium
```

### 第 3 步：自检

```powershell
python resume.py doctor
python resume.py layouts
```

`doctor` 会检查 Python、依赖、Edge/Word、模板和 demo。

> Windows 也可以直接双击 `start.cmd`，用菜单完成建项目、体检、出稿和打开输出目录。

## 3. 建项目

```powershell
python resume.py init --dest .\my-resume
```

会从 `examples\demo-project` 复制一份虚构项目。然后编辑：

```text
my-resume\
├── claims-ledger.json
├── resume-content.json
└── profile.json
```

也可以直接对 Agent 说：“把这份简历写进 `resume-content.json`”。

## 4. 出第一版

### 导师稿（默认）

```powershell
python resume.py build --project .\my-resume --mode mentor --layout classic-2p
```

产物：

```text
my-resume\_out\mentor-classic-2p\
├── resume-mentor.docx
├── resume-mentor.pdf
├── resume-mentor.txt
├── resume-qc.json
└── render-report.json
```

### 只排版

```powershell
python resume.py build --project .\my-resume --mode beautify --layout classic-2p
```

产物在 `_out\beautify-classic-2p\`，不改内容、不做审计。

### 正式投递

```powershell
python resume.py build --project .\my-resume --mode auditor --layout classic-2p --confirm
```

- `--confirm` 表示用户已说“确认无误”；
- 自动写 `my-resume\_audit\manual.json`，不需要手填；
- 产物在 `_out\auditor-classic-2p\`，文件名 `resume-final.*`。

## 5. 分步命令

```powershell
# 只跑 QC
python resume.py qc --project .\my-resume --mode mentor

# 只渲染
python resume.py render --project .\my-resume --mode mentor --layout classic-2p

# 指定版式
python resume.py build --project .\my-resume --mode mentor --layout compact-1p
python resume.py build --project .\my-resume --mode mentor --layout sidebar-2p
```

## 6. 版式

| 版式 | 页数 | 适合 |
|---|---:|---|
| `classic-2p` | 2 | 正式投递，默认 |
| `compact-1p` | 1 | 一页版；会精简内容 |
| `sidebar-2p` | 2 | 视觉预览；不出 DOCX，不能用于 auditor |

`beautify` 不应用 `compact-1p` 的 `content_limits`，所以美化 + compact 可能页数不符；先手动精简或换 `classic-2p`。

## 7. 自检

```powershell
python tests\run_fixtures.py    # 5/5
python tests\run_confirm.py     # 6/6
python tests\run_layouts.py     # 12/12（默认 demo）
```

测自己的项目：

```powershell
$env:RESUME_PROJECT = "C:\path\to\my-resume"
python tests\run_layouts.py
```

## 8. 打包

```powershell
powershell -ExecutionPolicy Bypass -File .\package.ps1
```

生成：

```text
dist\resume-opencode.zip
dist\resume-cli.zip
```

通用版发 `resume-cli.zip`；对方不用 OpenCode。

## 9. macOS / Linux

`install.ps1` 只适用于 Windows；其他系统手动：

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
python3 resume.py doctor
python3 resume.py build --project ./my-resume --mode mentor --layout classic-2p
```

DOCX 页数校验依赖 Word COM，macOS/Linux 会跳过；PDF 仍是分页权威。

## 10. 常见问题

**Q：`No module named docx` / `fitz` / `playwright`**  
A：`python -m pip install -r requirements.txt`。

**Q：PDF 生成失败**  
A：装 Edge 或 `python -m playwright install chromium`；脚本优先 Edge，失败回退 Chromium。

**Q：`--verify-docx` 跳过**  
A：没装 Word；不影响出 DOCX/PDF。

**Q：中文显示成方块**  
A：安装微软雅黑，或改 `profile.json` 的 `font.east_asia`。

**Q：正式终稿没有生成**  
A：加 `--confirm`；或在对话里说“确认无误”让 Agent 加。

**Q：`compact-1p` 少了几段**  
A：它按 `content_limits` 主动精简；不能接受就换 `classic-2p`。

**Q：`sidebar-2p` 没有 DOCX**  
A：设计如此，只出 HTML/PDF/TXT/MD。

> 维护者：Yu · v2.0 · 2026-12
