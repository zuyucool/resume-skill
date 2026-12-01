# resume-skill

[English](README.en.md) | 中文

把简历从「职责型」改成「证据型」：审计 → 改写 → 门禁 → 排版导出。  
一套核心，两种入口：**OpenCode 版** 和 **通用 CLI 版**。

> 本地处理，不上传简历；不编造事实；不代投；不承诺 ATS 通过率或 offer。

## 能做什么

- **导师模式**：先改内容、标风险，再出 Word/PDF；不需要确认。
- **美化模式**：只排版、ATS 友好导出；不改内容、不做审计。
- **审计师模式**：正式投递终审；用户说一次“确认无误”即可，不需要填表。
- **三套版式**：`classic-2p`（双页）、`compact-1p`（一页）、`sidebar-2p`（视觉预览）。
- **五种产物**：MD / DOCX / PDF / HTML / TXT；DOCX 可二编。

## 快速开始

### Windows 双击入口

不想敲命令：双击 `start.cmd`，按菜单选“建项目 / 体检 / 导师稿 / 正式稿 / 打开输出”。

### OpenCode 版

1. 把 `resume` 文件夹放到 OpenCode 的 skills 目录；
2. 运行 `install.ps1`；
3. 在 `opencode.json` 的 `skills.paths` 加上它的父目录；
4. 对 Agent 说：`用 resume Skill，帮我做一版简历。`

详见 [`INSTALL-opencode.md`](INSTALL-opencode.md)。

### 通用 CLI 版

```powershell
python -m pip install -r requirements.txt
python resume.py doctor
python resume.py init --dest .\my-resume
python resume.py build --project .\my-resume --mode mentor --layout classic-2p
```

详见 [`INSTALL-generic.md`](INSTALL-generic.md)。

## 三种模式

| 模式 | 产物 | 是否需要确认 |
|---|---|---|
| `mentor` | `resume-mentor.*` + 风险清单 | 不需要 |
| `beautify` | `resume-render.*` | 不需要 |
| `auditor` | `resume-final.*` | 说一次“确认无误” |

“确认无误”不是签字：只写一条内部审计记录，不需要编辑 JSON。

## 三套版式

| 版式 | 页数 | 适合 | DOCX |
|---|---:|---|---|
| `classic-2p` | 2 | 正式投递，默认 | 支持 |
| `compact-1p` | 1 | 一页版；会精简内容 | 支持 |
| `sidebar-2p` | 2 | 视觉预览；不进 auditor | 不支持 |

```powershell
python resume.py layouts
```

## 成品样例

不用安装，先看效果（全部虚构数据）：

| 版式 | 样例 |
|---|---|
| classic-2p | [`samples/classic-2p.pdf`](samples/classic-2p.pdf) · [`.docx`](samples/classic-2p.docx) |
| compact-1p | [`samples/compact-1p.pdf`](samples/compact-1p.pdf) · [`.docx`](samples/compact-1p.docx) |
| sidebar-2p | [`samples/sidebar-2p.pdf`](samples/sidebar-2p.pdf) |

## 安装说明

- 先选版本：[`INSTALL.md`](INSTALL.md)
- OpenCode：[`INSTALL-opencode.md`](INSTALL-opencode.md)
- 通用 CLI：[`INSTALL-generic.md`](INSTALL-generic.md)
- PDF 手册：[`dist/resume-skill-manual.pdf`](dist/resume-skill-manual.pdf) · English: [`dist/resume-skill-manual-en.pdf`](dist/resume-skill-manual-en.pdf)

## 目录

```text
resume.py                  # 通用 CLI 入口
SKILL.md                   # OpenCode Skill
scripts/                   # QC / 渲染 / DOCX 探针
templates/                 # DOCX 模板 + 三套 layout
references/                # 审计、ATS、账本、契约
tests/                     # fixtures + 版式/确认测试
examples/demo-project/     # 虚构示例项目
docs/                      # 安装/使用说明源文件
dist/                      # 两个发布 zip + PDF 手册
```

## 测试

```powershell
python tests\run_fixtures.py    # 5/5
python tests\run_confirm.py     # 6/6
python tests\run_layouts.py     # 12/12（默认 demo）
```

## 边界

- 不伪造经历、数字、头衔、时间、客户名；
- 不自动投递、不改账号、不代写推荐信；
- 不承诺 ATS 通过率、约面率或 offer；
- `demo-project` 全部为虚构数据；真实简历请只留在本地。

## License

MIT · Copyright (c) 2026 Yu
