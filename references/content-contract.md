# 简历内容与版式契约 v2

> 适用：`resume-content.json`、`profile.json`、`render-report.json`。
> 原则：内容、版式、渲染验收三份契约分开；DOCX/PDF/HTML/TXT 都从同一份内容生成。

## 1. 单一来源链

```text
claims-ledger.json     事实与责任边界
        +
resume-content.json    表达与结构
        +
profile.json           身份/字体/颜色/页数/输出开关
        ↓
render_resume.py
        ↓
resume-*.md / .docx / .html / .pdf / .txt
```

- `resume-content.json` 是表达层唯一来源；MD/DOCX 是派生件。
- 受控 MD 可用 `scripts/md_to_content.py` 转成 `resume-content.json`；DOCX/PDF 反解不在范围。
- `claims-ledger.json` 是事实层唯一来源；`resume-content.json` 的 `claim_ids` 负责把句子挂回事实。
- `profile.json` 只放版式与身份，不放叙事内容。

## 2. resume-content.json

### 2.1 顶层

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `schema_version` | string | 是 | 固定 `"1.0"` |
| `header` | object | 是 | 姓名、方向、联系方式、照片 |
| `summary` | string | 否 | 个人简介 |
| `competencies` | array | 否 | 核心能力 |
| `jobs` | array | **是** | 工作经历 |
| `cases` | array | 否 | 代表性研究/项目 |
| `awards` | array | 否 | 荣誉与奖励 |
| `education` | array | **是** | 教育背景 |
| `certs` | array | 否 | 证书与语言 |
| `section_order` | array | 否 | 章节顺序；默认按上表 |
| `section_titles` | object | 否 | 章节标题覆盖，如 `{"jobs":"工作经历"}` |

### 2.2 header

```json
{
  "name": "示例候选人",
  "role": "信用研究 / 固定收益投资",
  "meta": "上海｜1990.01｜男",
  "phone": "138-0000-0000",
  "email": "demo@example.com",
  "creds": "FRM｜证券从业资格｜基金从业资格",
  "badge": "FRM",
  "photo": "assets/your-photo.jpg"
}
```

- `photo` 为项目根相对路径；TXT 永远不输出照片。
- 手机号、生日、邮箱属于 PII，只落本地；文档示例与测试 fixture 必须用假数据。

### 2.3 jobs

```json
{
  "company": "示例证券有限公司",
  "role": "信用研究部 · 研究员",
  "date": "2022.01—至今",
  "claim_ids": ["demo-01"],
  "bullets": [
    {"text": "参与产业债、城投债及金融债的信用研究。", "claim_ids": ["demo-01"]}
  ]
}
```

- `bullets` 允许字符串或 `{text, claim_ids}` 对象；新内容一律用对象。
- `claim_ids` 可选；有则 QC 按 ID 校验，无则退化为字面匹配。
- 日期格式优先 `YYYY.MM—YYYY.MM` / `YYYY.MM—至今`；全篇只用一种分隔符。

### 2.4 其他数组

```json
"competencies": [{"label": "信用研究", "detail": "产业债、城投债", "claim_ids": ["demo-01"]}],
"cases": [{"title": "示例研究", "body": "……", "claim_ids": ["demo-01"]}],
"awards": [{"year": "2023", "text": "示例奖学金", "claim_ids": ["demo-01"]}],
"education": [{"school": "示例大学", "degree": "金融学 硕士", "date": "2012.09—2014.06", "claim_ids": ["demo-01"]}],
"certs": [{"label": "专业资质", "detail": "FRM；证券从业资格", "claim_ids": ["demo-01"]}]
```

## 3. profile.json

```json
{
  "schema_version": "1.0",
  "layout": "classic-2p",
  "template": "classic-blue",
  "page": {
    "size": "A4",
    "target_pages": 2,
    "margins_mm": {"top": 14, "right": 17, "bottom": 15, "left": 17}
  },
  "font": {
    "latin": "Calibri",
    "east_asia": "微软雅黑",
    "body_pt": 10,
    "name_pt": 24,
    "section_pt": 11.2,
    "line_height": 1.55
  },
  "colors": {
    "ink": "#22303A",
    "muted": "#647682",
    "accent": "#2E86AB",
    "accent2": "#4FA8A0",
    "accent3": "#F2A65A",
    "line": "#D6E6EC",
    "soft": "#EAF6FA",
    "soft2": "#FFF6EC"
  },
  "photo": {
    "path": "assets/your-photo.jpg",
    "in_pdf": false,
    "in_docx": false,
    "width_mm": 24,
    "height_mm": 32
  },
  "header": {"badge": "FRM", "show_badge": true},
  "footer": {"name": "示例候选人", "role": "信用研究 / 固定收益投资", "page_numbers": true},
  "outputs": {"md": true, "docx": true, "pdf": true, "html": true, "txt": true},
  "disclaimer": {"mentor_in_docx": true, "mentor_in_pdf": true, "beautify_in_docx": true}
}
```

- `layout` 选择版式（`classic-2p` / `compact-1p` / `sidebar-2p`）；`template` 仅作旧字段兼容。
- `page.target_pages` 是 PDF 分页目标；实际目标以 layout 的 `target_pages` 为准；DOCX 页数受 Word 重排影响，不作为门禁。
- `photo.in_docx` 默认 `true`；ATS 严格岗位可关。
- `outputs` 控制生成哪些格式；关闭某格式不得影响其他格式。

### 3.1 layout 契约

```text
templates/layouts/<id>/layout.json
templates/layouts/<id>/style.css
templates/layouts/base.css
```

`layout.json` 关键字段：

| 字段 | 说明 |
|---|---|
| `id` / `name` | 版式标识与显示名 |
| `ats_safe` | 是否允许 auditor；`sidebar-2p=false` |
| `docx_supported` | 是否生成 DOCX；`sidebar-2p=false` |
| `target_pages` | PDF 目标页数 |
| `html_variant` | `single` / `sidebar` |
| `css` | CSS 文件列表，相对 layout 目录；通常 `../base.css` + `style.css` |
| `pdf_margins_mm` | PDF 页边距 |
| `docx` | 模板、页边距、字号、行距、照片宽度 |
| `content_limits` | 精简规则：`cases` / `awards` / `bullets_per_job` / `competencies` |
| `sidebar_pages` | 侧栏版式的分页分组：`page1_side` / `page1_main` / `page2_full` |

规则：

- 版式只读内容，不回写账本；`content_limits` 造成的精简由 QC 报 `LAYOUT_TRIMS_CONTENT` advisory。
- `beautify` 不应用 `content_limits`；`compact-1p` 在 beautify 下可能页数不符（`LAYOUT_TRIMS_IGNORED`）。
- auditor 只允许 `ats_safe=true` 且 `docx_supported=true` 的版式。
- `sidebar-2p` 仅 HTML/PDF；DOCX 报告 `skipped`，不是失败。
- DOCX 仍保持单栏、无布局表格/文本框；侧栏版式不承诺 DOCX 二编。

## 4. render-report.json

```json
{
  "layout": {
    "id": "classic-2p",
    "ats_safe": true,
    "docx_supported": true,
    "target_pages": 2,
    "content_limits": {}
  },
  "target_pages": 2,
  "pdf_pages": 2,
  "text_layer_chars": 1811,
  "overflow": [],
  "formats": {
    "md": {"ok": true},
    "docx": {
      "ok": true,
      "tables": 0,
      "textboxes": 0,
      "heading_styles": [{"name": "ResumeSection", "count": 7}],
      "page_count_verified": false,
      "editable": true
    },
    "html": {"ok": true},
    "pdf": {"ok": true},
    "txt": {"ok": true, "has_photo": false, "has_disclaimer": false}
  }
}
```

- `pdf_pages` 必须等于 `target_pages`，否则 QC 报 `PAGE_COUNT_MISMATCH`。
- `text_layer_chars` 为 0 → `PDF_NO_TEXT_LAYER`。
- `docx.tables` / `textboxes` > 0 → `DOCX_TABLE` / `DOCX_TEXTBOX`。
- `layout.ats_safe=false` + auditor → `LAYOUT_NOT_ATS_SAFE`（hard）。
- `layout.docx_supported=false` + auditor → `LAYOUT_NO_DOCX`（hard）。
- `layout.content_limits` 非空 → `LAYOUT_TRIMS_CONTENT`（advisory）。
- `txt.has_disclaimer` 必须为 `false`；导师/美化免责只进 DOCX/PDF 页眉或报告。

## 5. 校验规则

| 规则 | 级别 | 说明 |
|---|---|---|
| `jobs` / `education` 为空 | hard（beautify）/ soft（内容模式） | 缺必要章节 |
| `claim_ids` 指向不存在的 claim | hard | `CLAIM_ID_MISSING` |
| 强动词对应 claim 未确认/级别不足 | hard | 不允许无证据主导 |
| 搭建/设计/承担等责任表述未确认 | soft | 审计师阻断、导师告警 |
| 精确数字不在已确认 claim 中 | hard | 无来源数字 |
| 定稿占位符 | hard | 必须清零 |
| 美化输入占位符 | hard（默认） | 防止半成品渲染 |
| 日期格式混用 | advisory | 统一 `YYYY.MM` |
| 单行 > 120 字符 | advisory | 阅读/ATS 提示 |

## 6. 文件命名

| 模式 | 内容稿 | 渲染 |
|---|---|---|
| auditor 未过 | `resume-candidate.md` | 不渲染 |
| auditor 通过 | `resume-final.md` | `resume-final.docx/pdf/html/txt` |
| mentor | `resume-mentor.md` | `resume-mentor.docx/pdf/html/txt` |
| beautify | `resume-render.md` | `resume-render.docx/pdf/html/txt` |

不得让三种模式共用 `resume-final.*`；避免把导师稿/美化稿误当终稿投递。
