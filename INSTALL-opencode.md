# 简历 Skill 安装说明（OpenCode 版）

> 适合：你已经在用 OpenCode，希望通过对话触发 `resume` Skill。
> 不用 OpenCode：看 [`INSTALL-generic.md`](INSTALL-generic.md)。

## 1. 需要什么

| 项 | 要求 |
|---|---|
| 系统 | Windows 10/11 推荐 |
| Python | 3.10+（3.12 已验证） |
| PDF 渲染 | Microsoft Edge，或 Playwright Chromium |
| Word | 可选，只影响 `--verify-docx` |
| OpenCode | 已安装并能编辑 `opencode.json` |

## 2. 三步安装

### 第 1 步：放 Skill

把 `resume` 文件夹放到：

```text
C:\Users\你的用户名\opencode-skills\resume\
```

目录里必须有 `SKILL.md`。

### 第 2 步：装依赖

```powershell
cd C:\Users\你的用户名\opencode-skills\resume
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

脚本会检查 Python、安装依赖、检查 Edge/Word，并跑三组测试；没有 Edge 时自动装 Playwright Chromium。

> Windows 也可以直接双击 `start.cmd`，用菜单建项目、体检、出稿。

### 第 3 步：注册到 OpenCode

在 `opencode.json` 里加：

```json
{
  "skills": {
    "paths": [
      "C:\\Users\\你的用户名\\opencode-skills"
    ]
  }
}
```

注意：填的是 `resume` 的**父目录**，不是 `resume` 本身。重启 OpenCode。

## 3. 第一次试跑

复制示例项目：

```text
resume\examples\demo-project  →  C:\Users\你的用户名\Documents\resume-project
```

然后对 Agent 说：

> 用 resume Skill，帮我做一版简历。

或者直接跑：

```powershell
$P = "C:\Users\你的用户名\Documents\resume-project"
$SK = "C:\Users\你的用户名\opencode-skills\resume"

python "$SK\scripts\render_resume.py" --mode mentor --layout classic-2p `
  --content "$P\resume-content.json" --profile "$P\profile.json" `
  --outdir "$P\_out" --force
```

看到 `_out\resume-mentor.pdf` 和 `.docx` 就成功了。

## 4. 三种用法

| 你想要 | 说 | 产物 |
|---|---|---|
| 先改内容 | “帮我优化简历” | `resume-mentor.docx/pdf` + 风险清单 |
| 只排版 | “只排版，不改内容” | `resume-render.docx/pdf` |
| 正式投递 | “走终审，确认无误” | `resume-final.docx/pdf` |

正常 `mentor` / `beautify` 不需要签字；只有 `auditor` 终审需要一句“确认无误”。

## 5. 常用命令

```powershell
python "$SK\scripts\render_resume.py" --list-layouts

python "$SK\scripts\resume_qc.py" --mode auditor --stage final --confirm `
  --ledger "$P\claims-ledger.json" --content "$P\resume-content.json" `
  --out "$P\_out\resume-qc-final.json"

python "$SK\scripts\render_resume.py" --mode auditor --layout classic-2p `
  --content "$P\resume-content.json" --profile "$P\profile.json" `
  --outdir "$P\_out\final" `
  --qc "$P\_out\resume-qc-final.json" --require-qc --verify-docx
```

## 6. 打包给别人

```powershell
cd C:\Users\你的用户名\opencode-skills\resume
powershell -ExecutionPolicy Bypass -File .\package.ps1
```

生成：

```text
dist\resume-opencode.zip
dist\resume-cli.zip
```

OpenCode 版发 `resume-opencode.zip`；对方不用 OpenCode 就发 `resume-cli.zip`。

**不要打包真实 `简历\` 目录**：里面有手机号、邮箱、生日、照片和原始简历。

## 7. 常见问题

**Q：OpenCode 里找不到 resume Skill**  
A：检查 `skills.paths` 是否填了 `resume` 的父目录；目录里要有 `SKILL.md`；重启 OpenCode。

**Q：PDF 生成失败**  
A：确认 Edge 存在；没有就 `python -m playwright install chromium`。脚本会优先 Edge，失败后回退 Chromium。

**Q：`--verify-docx` 提示跳过**  
A：没装 Word 或 Word COM 不可用；不影响出 DOCX/PDF，PDF 才是分页权威。

**Q：中文显示成方块**  
A：安装微软雅黑，或在 `profile.json` 把 `font.east_asia` 换成系统已有中文字体。

**Q：正式终稿为什么没有生成？**  
A：还没说“确认无误”。说一句后，Agent 会加 `--confirm` 自动写审计记录并出 `resume-final.*`。

> 维护者：Yu · v2.0 · 2026-12
