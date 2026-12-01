---
name: "resume"
description: "简历优化 Skill v2（三模式）：审计师终审阻断、导师迭代告警、美化只排版；一套内容引擎 + 一套渲染引擎，交付 MD/DOCX/PDF/HTML/TXT，DOCX 可二编；不编造事实、不伪造数字。触发：简历优化、简历诊断、简历改写、简历审计、JD 匹配、ATS 优化、一页简历、简历排版、导出 Word。"
license: MIT
compatibility: opencode
metadata:
  version: "2.0"
  modes: "auditor / mentor / beautify"
  outputs: "md / docx / pdf / html / txt"
  source_of_truth: "claims-ledger.json + resume-content.json + profile.json"
---

# 简历优化 Skill v2（三模式）

> 一句话：**审计师负责“严”，导师负责“教”，美化负责“快”**；三者共用一套事实账本与一套渲染引擎。
> 任何内容模式都不放过“硬底线”：未登记数字、无证据强主张、时间线冲突、定稿占位符。

## 0. 设计原则

1. **一套内容引擎 + 一套渲染引擎 + 三种策略**；不写三套代码。
2. **模式决定“阻断什么、交付什么”，不决定“事实标准”**；硬底线高于模式。
3. **单一事实源**：`claims-ledger.json`（事实）+ `resume-content.json`（表达）+ `profile.json`（身份/版式）。
4. **派生件不反向污染源**：MD / DOCX / PDF / HTML / TXT 都是渲染产物；DOCX 可二编，但二编是 fork，不回写账本。
5. **产物按模式命名**：审计师通过才叫 `resume-final.*`；导师叫 `resume-mentor.*`；美化叫 `resume-render.*`。

## 1. 模式选择

| 模式 | 触发词 | 默认 | 一句话 | 阻断策略 |
|---|---|---|---|---|
| **auditor 审计师** | 终审、正式投递、审计、卡点、能不能投 | 否 | 找翻车点，过了才放行 | hard + soft 全阻断 |
| **mentor 导师** | 优化、改简历、给建议、打磨 | **是** | 边改边教，给稿也给风险 | 只阻断 hard |
| **beautify 美化** | 只排版、不改内容、美化、导出 Word/PDF、ATS 排版 | 否 | 只调样式，不碰内容 | 只阻断渲染失败 / 占位符泄漏 |

**默认导师**：第一次使用、未说明“终审/只排版”时，一律导师模式；不追问模式，除非用户指令冲突。

**模式切换**：一次任务内只用一个模式；用户中途切换时，重新声明产物命名，不复用上一模式的 `resume-final.*`。

## 2. 状态机与产物

```text
draft / resume-content.json
        │
        ├─ auditor：G1–G4 全量
        │     ├─ fail → blocked：resume-candidate.md + 审计 + QC；不渲染
        │     └─ pass + confirm → ready：resume-final.md/docx/pdf/html/txt
        │
        ├─ mentor：G1–G4 全量（账本可选）
        │     ├─ hard → blocked：resume-candidate.md + 审计 + QC；不渲染
        │     └─ soft/clean → conditional：resume-mentor.md/docx/pdf/html/txt
        │
        └─ beautify：只跑 G3 + 渲染
              ├─ 占位符/结构失败 → render_failed
              └─ 通过 → rendered：resume-render.md/docx/pdf/html/txt
```

| 模式 | 内容稿 | 审计 | 渲染 | 最终状态 |
|---|---|---|---|---|
| auditor 未过 | `resume-candidate.md` | `resume-audit.md`、`resume-qc-auditor.json` | 不渲染 | `blocked` |
| auditor 通过 | `resume-final.md` | `resume-qc-final.json`、`_audit/manual.json`（自动） | `resume-final.docx/pdf/html/txt` | `ready` |
| mentor | `resume-candidate.md` 或 `resume-mentor.md` | `resume-audit.md`、`resume-qc-mentor.json` | `resume-mentor.docx/pdf/html/txt` | `conditional` / `blocked` |
| beautify | 用户原稿 | 不生成 | `resume-render.docx/pdf/html/txt`、`render-report.json` | `rendered` / `render_failed` |

## 3. 硬规则（所有模式）

1. **不编造**：数字、头衔、项目、时间、客户名无来源时，用合法占位符或整项删除；不估算冒充事实。
2. **硬底线不可绕过**：未登记精确数字、强动词无已确认账本、时间线冲突、定稿占位符、伪造学历/头衔——任何内容模式都不得无痕出稿。
3. **责任前移**：准备使用「主导 / 负责人 / Owner / 0→1 / 核心作者 / 精通」时，必须由本人确认责任级别；未确认则降级为中性表述。
4. **不承诺 ATS 通过率 / 约面率 / offer**；ATS 只是格式启发式。
5. **不代投、不改账号、不伪造推荐人**。
6. **PII 本地处理**：手机号、生日、照片、邮箱只落本地项目目录；不上传、不写入示例、不进测试 fixture。
7. **DOCX 可二编**：不加密、不锁编辑、不加宏；二编后的 DOCX 视为用户 fork，框架不再自动审计其内容。

## 4. 审计师模式（auditor）

**场景**：正式投递前终审，目标是“经得起面试深挖”。

**输入**：`claims-ledger.json`（强依赖）、`resume-content.json`、JD（可选）、用户确认（`--confirm`；自动写 `_audit/manual.json`，不要求用户编辑 JSON）。

**流程**
1. G1 事实基线、G2 数字可追溯、G3 ATS 格式、G4 人工终审全量执行。
2. 任一 `hard` 或 `soft` issue → `blocked`；只输出候选稿、审计报告、QC，不渲染。
3. 全部清零 + 用户说“确认无误”后加 `--confirm` → `ready`；才生成 `resume-final.*`。
4. Minor 只提示，不阻断；如用户要求“连 Minor 也拦”，加 `--block-minor`。

**交付物**：`resume-candidate.md`（始终）+ `resume-audit.md` + `resume-qc-auditor.json`；通过后追加 `resume-final.md/docx/pdf/html/txt` + `resume-qc-final.json`。

**提示文案**：本模式为终审审计模式；存在未确认高风险表述将阻断定稿与渲染，适合高竞争岗位正式投递。

## 5. 导师模式（mentor，默认）

**场景**：用户想先拿到一版能改的稿，同时知道哪里有风险；证据可后补。

**输入**：`claims-ledger.json`（可选；无账本时 G1 标 `not_auditable`）、`resume-content.json`、JD（可选）。

**流程**
1. 与审计师共用内容引擎：叙事改写、JD 对齐、G1–G4 全量检查。
2. `hard` issue → `blocked`：只出候选稿与报告，不渲染。
3. 仅 `soft` / `advisory` → `conditional`：正常输出 `resume-mentor.*`，报告逐条列风险、位置、建议。
4. 不要求确认或签字；G4 标 `not_required`，不阻塞。

**交付物**：`resume-mentor.md/docx/pdf/html/txt` + `resume-audit.md` + `resume-qc-mentor.json`。

**固定免责（报告头部；不进 ATS 正文）**：
> 【导师模式迭代稿｜含 N 项未确认风险，仅用于内容打磨；不建议直接用于高竞争岗位正式投递。打磨完成后，切换审计师模式做终审。】

## 6. 美化模式（beautify）

**场景**：用户已有满意的文字，只要规范排版、ATS 友好、可二编的 Word/PDF。

**输入**：用户原始受控 MD / TXT → `scripts/md_to_content.py` 转 `resume-content.json`。首版不支持 DOCX/PDF 反解；任意格式需先转成受控 MD。**不读账本、不做 G1/G2/G4、不改写、不评价内容。**

**流程**
1. 受控 MD/TXT → `md_to_content.py` → `resume-content.json`；结构缺失 → `render_failed`。
2. 只跑 G3：单栏、标准章节名、无布局表格/文本框、日期格式统一、长行提示。
3. **占位符泄漏检查**：发现 `【待补/待确认/待本人确认…】` 默认阻断；用户显式 `--allow-placeholders` 才继续，并升级免责。
4. 渲染 MD / DOCX / PDF / HTML / TXT，产出 `render-report.json`（页数、文字层字符数、溢出、DOCX 结构探针）。
5. 不生成审计报告、不生成 `resume-final.*`、不写 `claims-ledger.json`。

**交付物**：`resume-render.docx/pdf/html/txt` + `render-report.json`。

**固定免责**：
> 【美化模式产物｜未做任何内容审计与润色；格式检查仅覆盖结构与渲染，不代表 ATS 通过。内容风险与表述责任由使用者自行承担。】

## 7. 严重度与阻断矩阵

| 类别 | 定义 | 例子 | mentor | auditor | beautify |
|---|---|---|---|---|---|
| **hard** | 事实/合规硬伤，任何内容模式不得无痕放行 | 未登记精确数字、强动词无已确认账本、时间线冲突、定稿占位符、伪造学历/头衔 | 阻断渲染（可出 candidate） | 阻断 | 不审；占位符泄漏单独阻断 |
| **soft** | 影响竞争力或可解释性，但事实未造假 | 责任级别未确认、无 JD、项目无上下文、ATS 表格/图片、量化缺失 | 告警，正常出稿 | 阻断 | 仅 G3 结构项 |
| **advisory** | 表达/格式小问题 | 日期格式混用、长行、摘要略长 | 提示 | 提示 | 提示 |

**阶段修正**：同一 code 在 `draft` 与 `final` 可不同级；例如占位符在 draft 为 soft，在 final 为 hard。QC 必须按 `stage` 计算，不得写死。

## 8. QC 契约（v2）

**CLI**
```powershell
python scripts/resume_qc.py `
  --mode auditor `
  --stage final `
  --ledger .\claims-ledger.json `
  --content .\resume-content.json `
  --jd .\jd.txt `
  --confirm --confirm-by "本人" `
  --out .\resume-qc-final.json
```

**核心字段**
```json
{
  "schema_version": "2.0",
  "run_mode": "auditor | mentor | beautify",
  "audit_status": "pass | warnings | fail | not_auditable | skipped",
  "release_status": "ready | conditional | blocked | rendered | render_failed",
  "blocking_policy": "hard | advisory | none",
  "block_on_gate_fail": true,
  "gates": {
    "G1": {"state": "pass | fail | not_auditable | skipped", "issues": []},
    "G2": {"state": "pass | fail | skipped", "issues": []},
    "G3": {"state": "pass | fail | skipped", "issues": []},
    "G4": {"state": "signed | pending | not_required | skipped", "issues": []}
  },
  "risk_summary": {
    "hard_block_count": 0,
    "soft_block_count": 0,
    "advisory_count": 0,
    "blocking_count": 0,
    "audit_skipped": false
  },
  "issues": [
    {
      "code": "RESPONSIBILITY_UNCONFIRMED",
      "severity": "hard | soft | advisory",
      "gate": "G1",
      "location": "claims[4] / line 12",
      "claim_id": "c-work-01",
      "message": "责任级别待本人确认"
    }
  ],
  "render": {
    "target_pages": 2,
    "pdf_pages": 2,
    "text_layer_chars": 1811,
    "overflow": [],
    "docx": {
      "generated": true,
      "tables": 0,
      "textboxes": 0,
      "heading_styles": [{"name": "ResumeSection", "count": 7}],
      "page_count_verified": false
    }
  },
  "disclaimer": {"code": "MENTOR_ITERATION", "text": "..."},
  "audit": {"method": "confirm | manual | null", "record": "_audit/manual.json"},
  "inputs": {"content_sha256": "...", "ledger_sha256": "...", "profile_sha256": "..."}
}
```

> **G4 说明**：auditor 的终审确认由用户在对话里说“确认无误”后加 `--confirm` 触发，自动写 `_audit/manual.json`；**不要求用户编辑 JSON**。`--manual` 只用于代做/合规场景。mentor/beautify 的 G4 分别是 `not_required` / `skipped`，不出现签字环节。

**退出码**

| 码 | 含义 |
|---:|---|
| 0 | `ready` / `rendered` |
| 10 | `conditional`（导师正常出稿） |
| 20 | `blocked`（审计师拦截或硬底线） |
| 30 | `render_failed` |
| 2 | 输入非法 |

**兼容**：`--profile practical` → `--mode mentor`；`--profile strict` → `--mode auditor --block-minor`；仅保留一个版本，输出 `deprecated` 警告。

## 9. 渲染契约（MD / DOCX / PDF / HTML / TXT）

**单一来源**：`resume-content.json`（内容）+ `profile.json`（身份/版式）→ `scripts/render_resume.py` → 五种产物。DOCX 不单独维护内容。

**顺序**：MD → DOCX → HTML → PDF → TXT；任一格式失败，`render_failed`，不得只报成功。

**渲染前门禁**：`render_resume.py --require-qc --qc <qc.json>`；auditor **必须**加 `--require-qc`（无 QC 直接退出 20），且只接受 `release_status=ready`；mentor 接受 `conditional`/`ready`；beautify 不读 QC。

### 9.1 版式（layout）

| id | 定位 | 页数 | ATS | DOCX | 内容精简 |
|---|---|---|---|---|---|
| `classic-2p` | 稳健双页（默认） | 2 | 强 | 支持 | 不精简 |
| `compact-1p` | 紧凑一页 | 1 | 强 | 支持 | cases 1 / awards 1 / bullets 2 / competencies 4 |
| `sidebar-2p` | 侧栏视觉版 | 2 | 弱 | **不支持** | 不精简 |

- 选择：`profile.layout` 或 `--layout`；`--list-layouts` 列出全部。
- **auditor 只允许 ATS-safe + 支持 DOCX 的版式**；`sidebar-2p` 会被渲染器直接拒绝（退出 20）。
- **beautify 不应用 `content_limits`**：`compact-1p` 在 beautify 下会因页数不符失败（退出 30），需先手动精简或换 `classic-2p`。
- 版式只读 `resume-content.json`，不回写账本；`content_limits` 会精简内容，QC 报 `LAYOUT_TRIMS_CONTENT` advisory。
- 版式与主题分离：layout 管结构/页数/ATS，theme（后续）只管颜色/字体。

**DOCX（二编友好）**
- 使用 `python-docx`；A4；页边距/字号由 layout 的 `docx` 块决定；中文 `微软雅黑`（`w:eastAsia`）。
- 单栏；真实标题样式（Heading 1/2）；bullet 用 `List Bullet`；**禁止布局表格、文本框、艺术字**。
- 页眉放姓名/方向/照片（照片可选，`profile.photo.in_docx`）；页脚放姓名 + 页码域。
- 不加密、不锁编辑、无宏；保留可编辑文本与命名样式。
- 页数以 PDF 为准；DOCX 页数用 Word COM `--verify-docx` 可选校验，结果写 `page_count_verified`。
- 导师/美化模式的 DOCX 在页眉或文档属性写免责；不污染正文。

**MD**：受控结构，作为人类可读镜像；不反向作为渲染源。
**HTML**：单栏或侧栏由 layout 决定；打印样式、`@page A4`；与 PDF 同源。
**PDF**：Playwright/Chromium 出 A4；校验页数、文字层字符数、无溢出；失败非 0。
**TXT**：ATS 纯文本；单栏、标准章节名、无照片、无免责；各模式都可生成，导师模式用于网申前需用户自行确认内容。

## 10. 文件布局

```text
Skill/resume/
├── SKILL.md
├── INSTALL.md             # 先选版本
├── INSTALL-opencode.md    # OpenCode 版
├── INSTALL-generic.md     # 通用 CLI 版
├── requirements.txt
├── install.ps1            # 一键安装/自检
├── package.ps1            # 打包两个 zip
├── resume.py              # 通用 CLI 入口
├── references/            # 现有 9 个 + content-contract.md
├── scripts/
│   ├── resume_qc.py       # 兼容入口
│   ├── resume_qc_v2.py    # v2 实现
│   ├── render_resume.py   # 新增：MD/DOCX/PDF/HTML/TXT
│   ├── md_to_content.py   # 新增：受控 MD → resume-content.json
│   ├── docx_probe.py      # 新增：DOCX 结构探针
│   └── make_docx_template.py
├── templates/
│   ├── resume-base.docx   # 命名样式模板
│   └── layouts/
│       ├── base.css
│       ├── classic-2p/layout.json + style.css
│       ├── compact-1p/layout.json + style.css
│       └── sidebar-2p/layout.json + style.css
├── docs/
│   ├── manual.html         # 安装/使用说明源文件
│   └── build_manual_pdf.py
└── tests/
    ├── fixtures/          # auditor / mentor / beautify
    ├── run_fixtures.py
    ├── run_confirm.py     # --confirm 一次确认 UX
    └── run_layouts.py     # 三版式页数/DOCX/ATS 验收
```

`examples/demo-project/` 是虚构示例项目，可直接分享；`make_demo.py` 可重建。

项目侧：
```text
简历/
├── claims-ledger.json
├── resume-content.json
├── profile.json
├── resume-candidate.md
├── resume-final.*         # 仅 auditor 通过
├── resume-mentor.*        # mentor
├── resume-render.*        # beautify
├── resume-audit.md
├── resume-qc-*.json
└── _archive/
```

## 11. 迁移与兼容

- 现有 `resume-final.pdf` 实为 **mentor / conditional**；迁移时改标 `run_mode=mentor`，不叫 final。
- 现有 `build_resume.py` 硬编码内容 → 拆为 `render_resume.py` + `resume-content.json` + `profile.json`；旧脚本进 `_archive/`。
- 现有 17 条责任未确认 = soft block；auditor 直接 `blocked`，mentor `conditional`。这是设计意图，不是 bug。
- `practical/strict` 退休；保留 CLI 别名一个版本。
- 旧 `resume-final-qc.json`（`stage=draft`、`ok=false`）不删除，迁入 `_archive/` 并加 `MIGRATION.md` 说明。

## 12. 验收

- 五套 fixture：auditor 通过 / auditor 阻断 / mentor 告警 / beautify 通过 / beautify 占位符阻断；`tests/run_fixtures.py` 5/5。
- 三套版式：classic-2p 2 页 / compact-1p 1 页 / sidebar-2p 2 页；`tests/run_layouts.py` 12/12。
- 一次确认：`tests/run_confirm.py` 6/6；`--confirm` 自动写审计记录，不需要 manual.json。
- `resume_qc.py` 退出码与 `release_status` 一致。
- `render_resume.py` 五种产物同源；任一失败返回非 0。
- `md_to_content.py` 能把受控 MD 转成 content JSON（当前样例 5 段经历 / 3 段教育）。
- DOCX 可打开、可编辑、无表格/文本框、标题样式正确、页眉页脚存在。
- PDF 页数与 layout `target_pages` 一致；文字层可提取。
- auditor + sidebar-2p 被拒绝（ATS 不安全 / 无 DOCX）。
- 旧产物不被覆盖；迁移有清单。

## 13. 边界

- 不伪造事实、不承诺通过率、不代投。
- 不做 DOCX 反解与自动回写；二编后的 DOCX 视为用户 fork。
- 美化模式不做内容评价；发现占位符只做泄漏阻断，不判断内容好坏。
- 不把 DOCX 当 ATS 保证；ATS 以 TXT 与结构检查为准。

## 14. 来源与许可

沿用 v1 的 MIT 来源台账：`wyh0626/resume-optimizer`、`Paramchoudhary/ResumeSkills`、`Hisn00w/ASu-skills`、`career-ops-hq/career-ops`、`srbhr/Resume-Matcher`；不复制正文/代码，只取方法。详见 `简历优化Skill调研与GitHub筛选-v1.0.md`。
