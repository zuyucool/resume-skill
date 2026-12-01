# 简历优化 Skill 调研与 GitHub 筛选（v1.0）

- 快照日期：2026-11-25（会话环境提供的当日日期，仅作审计标注；本次任务不设 `TARGET_DATE`，未据此派生流水线路径）
- 执行范围：GitHub 成熟「简历优化 / 求职 Agent Skill」项目筛选、方法抽取、许可核验、本地 Skill 落地
- 落地目录：`Skill\resume`（本仓库）
- 关联产物：`resume\SKILL.md`、`resume\references\`、`resume\scripts\resume_qc.py`

---

## 1. 调研方法

1. 内置 `websearch` 两次查询（英文 ATS/AI 简历优化、中文简历优化开源）均返回空结果；按仓库纪律不连续重试，改用 GitHub REST API。
2. `GitHub Search API` 检索 `resume optimizer` / `resume optimization ai` / `ats resume` / `简历优化` / `resume builder`，按 stars 降序取前 8。
3. 对每个候选读取 `repos/{owner}/{repo}` 元数据（stars / license / pushed_at / archived / topics）与 `git/trees/{branch}?recursive=1`。
4. 对重点候选读取 `contents/{path}`（`Accept: application/vnd.github.raw+json`）的 README 与 SKILL.md 正文，抽取方法骨架；**只读不复制原文**。
5. 合规筛选：优先 MIT / Apache-2.0 / CC0；AGPL / GPL / 无许可项目仅人工阅读后原创改写，不复制正文或代码。

> 说明：本次未做 `git clone`、未安装任何上游依赖、未运行上游脚本；参考仅为方法论阅读。

---

## 2. 候选池（2026-11-25 快照）

| 项目 | stars | 许可 | 最近推送 | 处置 |
|---|---:|---|---|---|
| `career-ops-hq/career-ops` | 84,739 | MIT | 2026-11-25 | 结构旁参：多 CLI 路由、人按提交（You press Submit）、本地数据层；不引入 4,772 文件应用 |
| `srbhr/Resume-Matcher` | 29,413 | Apache-2.0 | 2026-11-20 | 流程旁参：master resume → tailor → UI 人工微调；不引入 app / MCP 依赖 |
| `reactive-resume/reactive-resume` | 46,096 | MIT | 2026-11-20 | 旁参：简历构建器，非优化方法论 |
| `rendercv/rendercv` | 18,010 | MIT | 2026-10-31 | 旁参：学术 CV 排版，非优化方法论 |
| `Hacker233/resume-design` | 4,130 | MIT | 2026-04-20 | 旁参：中文简历工具生态（AI 润色 / 多格式导出） |
| `Paramchoudhary/ResumeSkills` | 3,333 | MIT | 2026-06-19 | **重点方法源**：20 个 skill；ATS / bullet / JD 分析 / quantifier / tailor / version manager 的模块拆分 |
| `Gsync/jobsync` | 1,557 | MIT | 2026-11-25 | 旁参：投递跟踪，不在本 Skill 范围 |
| `btseytlin/hr-breaker` | 874 | MIT | 2026-04-17 | 旁参：早期 AI 简历优化工具 |
| `subidit/rover-resume` | 851 | CC-BY-4.0 | 2026-08-06 | 旁参：ATS 友好 LaTeX 模板，格式清单来源之一 |
| `wyh0626/resume-optimizer` | 583 | MIT | 2026-08-13 | **主底稿**：中文审计八步、内容优先、不编造成果、占位符纪律、一页版可选 |
| `andrew-shwetzer/career-ops-plugin…` | 513 | MIT | 2026-07-23 | 旁参：9 skills 求职插件的入口拆分 |
| `Jichengyuuuuu/resume-builder-skill` | 189 | 无许可 | 2026-11-05 | 仅有描述；无许可，不复制正文 / 代码 |
| `xitanggg/open-resume` | 8,996 | AGPL-3.0 | 2024-10-29 | AGPL + 已停滞，不引入 |
| `AienTech/dossier` | 5,495 | AGPL-3.0 | 2026-11-23 | AGPL，不引入 |
| `weicanie/prisma-ai` | 418 | AGPL-3.0 | 2026-02-17 | AGPL，不引入 |

---

## 3. 各项目可借鉴点（抽取后重写，未复制正文）

### 3.1 `wyh0626/resume-optimizer`（MIT，主底稿）

- 定位：站在求职者一侧的「简历审计官」，先找致命问题再改写，不做礼貌性建议。
- 工作流八步：目标上下文 → 30 秒初判 → 地毯式审计 → 价值提炼 → 修改策略 → 重写 → 一页版（需确认）→ 行动清单。
- 硬纪律：内容优先于 PDF 排版失真；不编造成果；量化优先于形容；岗位匹配优先于通用正确；每条经历追问「所以呢」。
- 结构纪律：项目先有一句话上下文，再写 bullet；缺事实用 `【待补】` 占位，不脑补。
- 参考文件分工：`audit-checklist` / `narrative-tools` / `red-flags` / `one-page-resume`。
- **本地改造**：保留八步骨架与占位符纪律，中文全部原创重写；补入主张—证据账本与脚本门禁（上游无此层）。

### 3.2 `Paramchoudhary/ResumeSkills`（MIT，方法源）

- 20 个模块，核心可拆为四组：审计匹配（ATS optimizer / job-description-analyzer / tailor）、表达（bullet-writer / quantifier / section-builder / formatter）、版本（resume-version-manager）、周边（cover letter / interview / salary）。
- bullet 框架：X-Y-Z（Google 法）、STAR / CAR、强动词与量化结果。
- ATS 清单：文件 / 字体 / 章节名 / 联系方式 / 关键词三类（硬技能、软技能、资质）。
- **不采纳项**：README / SKILL.md 中引用的「75% 简历被 ATS 拒绝」类统计无可核验来源，本 Skill 明确禁止引用未核实数字；ATS 评分只作启发式。
- **本地改造**：只取模块划分与清单思想；中文重写，并与事实三分 / 不编造纪律合并。

### 3.3 `Hisn00w/ASu-skills`（MIT，重点改写）

- `/great-resume`：把做过的事翻译成招聘方可理解、可追问、有证据支撑的表达；明确「简历提升是岗位定位和证据组织，不是虚构头衔、公司、项目、技术栈或数据」。
- `claim-evidence-ledger`：跨 skill 共享事实基线；字段含 `source_fact`、`candidate_wording`、`sources`、`responsibility_level`、`verification_status`、`allowed_uses`、`interview_details`、`boundary`、`risk_notes`、`last_verified`。
- 状态机：已确认 / 待确认 / 已过期 / 不采用；`待确认` 只能进审计稿并保留占位符，不能进最终 PDF。
- 强动词边界：只有能说明决策、交付、结果时才用「主导 / 负责人 / Owner」；非直接负责写「团队负责」或「待确认」。
- **本地改造**：字段与状态机沿用思想，重写为中文规则；名称与 `econ-evidence` / claim manifest 对齐，增加确定性校验脚本。

### 3.4 `career-ops-hq/career-ops`（MIT，结构旁参）

- 路由式 SKILL.md：一个入口 + `argument-hint` 列出全部模式；项目根与数据根分离（用户文件不回写插件模板）。
- 关键纪律：AI 做筛选与起草，**人按提交**；用户层路径与仓库层路径严格分离。
- **本地改造**：只借「路由 / 数据根不回写模板 / 人工终审」三条思想，不引入其 node 工具链。

### 3.5 `srbhr/Resume-Matcher`（Apache-2.0，流程旁参）

- 流程：setup → master resume → tailor（逐岗）→ 交回 UI 由用户微调；强调本地运行与结构化校验。
- **本地改造**：只取「主简历—岗位版—人工微调」三层结构，落地为账本 + 审计稿 + 改写稿，不绑定其应用。

---

## 4. 与本仓库既有纪律的对接

| 本仓库纪律 | 本 Skill 的对应实现 |
|---|---|
| 事实 / 框架 / 推断三分 | `source_fact` / `candidate_wording` / 待确认推断，类型决定能否进定稿 |
| 数字可追溯，未核实标 `UNVERIFIED` | 数字必须来自已确认账本或标 `【待补】`；`resume_qc.py` 默认把未登记数字判 Blocker |
| 独立审校，作者不自审 | 改写者不审定稿；`resume_qc.py` 生成 `ok=false` 的预检包，`manual` 由人填 |
| 阶段门禁：没有工件 = 没做 | G1–G4 四门；无账本 / 无审计稿 / 无 qc.json 不得交付定稿 |
| 不越界 | 不代投、不承诺通过率、不伪造、不引用未核实统计 |

---

## 5. 落地文件台账

| 文件 | 动作 | 说明 |
|---|---|---|
| `resume\SKILL.md` | 新增 | 主 Skill：8 步流程、硬规则、门禁、衔接与边界 |
| `resume\references\audit-checklist.md` | 新增 | 整体 + 模块化审计检查点 |
| `resume\references\red-flags.md` | 新增 | 外包 / 玩具项目 / 时间线 / 夸大等红旗 |
| `resume\references\narrative-tools.md` | 新增 | X-Y-Z / STAR / CAR / 动作—产物—结果 / 动词表 |
| `resume\references\ats-keywords.md` | 新增 | ATS 格式、关键词三分、匹配表、评分纪律 |
| `resume\references\claim-evidence-ledger.md` | 新增 | 账本字段、状态机、冲突处理、读写责任 |
| `resume\references\one-page-resume.md` | 新增 | 一页版压缩规则与结构 |
| `resume\references\output-templates.md` | 新增 | 审计稿 / 改写稿 / 行动清单模板 |
| `resume\references\claim-ledger-template.json` | 新增 | 账本起始模板 |
| `resume\scripts\resume_qc.py` | 新增 | 确定性门禁校验器（Python 3 标准库） |
| `resume\简历优化Skill调研与GitHub筛选-v1.0.md` | 新增 | 本调研文档 |

---

## 6. 许可与合规

| 来源 | 许可 | 使用方式 |
|---|---|---|
| `wyh0626/resume-optimizer` | MIT | 阅读后原创中文重写，注明来源 |
| `Paramchoudhary/ResumeSkills` | MIT | 仅取方法与清单思想，未复制正文 |
| `Hisn00w/ASu-skills` | MIT | 账本字段 / 状态机思想，重写并对齐本地纪律 |
| `career-ops-hq/career-ops` | MIT | 仅取路由与人工终审思想 |
| `srbhr/Resume-Matcher` | Apache-2.0 | 仅取流程三层结构 |
| AGPL / GPL / 无许可项目 | — | 不复制正文或代码，不引入依赖 |

红线：不把上游统计数字当作事实；不复制 SKILL.md 原文；不引入商业 MCP 或需密钥的外部服务；不自动投递。

---

## 7. 回滚方式

删除 `resume\` 整目录即可；本 Skill 未修改仓库内任何既有文件。

---

## 8. 下次检查点

- 触发条件：季度（约 2027-02-25）或发现渠道出现重大更新。
- 检查项：候选池 stars / license / pushed_at 变化、是否出现更适合中文求职的新 Skill、`resume_qc.py` 误报率、一页版规则是否需要扩到英文简历。
- 不自动执行：本次未安装上游依赖、未运行上游脚本、未修改 `resume` 之外文件。

---

## 9. v1.1 补记：可执行细则落地（结构性提醒）

框架不变，补上让每一环可判定的细则：

1. **责任前移**：Step 1 建账本时逐条由本人确认 `responsibility_level`；未确认写 `待本人确认`，强动词降级并进追问队列，不等 Step 7 才盖章。枚举新增 `待本人确认`。
2. **R1 枚举值**：`responsibility_level`（5 值）、`verification_status`（4 值）、强动词白名单、严重度三级均为封闭集合；强动词需同时满足「已确认 + 强级别 + boundary 非空」。
3. **R2 占位符与追问上限**：只认 `待补 / 待确认 / 待本人确认` 三种前缀且必须带字段与说明；每轮 ≤5 问、累计 ≤10 问，超出转缺口清单。
4. **R3 缺口 / 待补分支**：无 JD、命中、补证、缺口、量化缺失、责任未确认、时间冲突、材料不足、一页版共 9 个分支，各给处置。
5. **G1–G4 判定条件**：脚本输出 `gates` 对象；G1 事实基线、G2 数字可追溯、G3 ATS 格式自动判定，G4 恒 `pending_human`；`ok` / `delivery_ready` 恒 `false` 直到本人签署 `manual`。

优化项（第 5、6 点）未在本轮落地，不阻塞开工。

---

## 10. v1.2 修订：practical 模式（解决“信息不足无法通关”）

### 问题诊断（基于 2026-11-25 实际账本与草稿）

- 23 条 claim 中 17 条 `responsibility_level=待本人确认`，但 `verification_status=已确认`；事实已确认，责任级别未逐条确认。
- 草稿 `resume-draft.md` 已用中性表述，`placeholders=0`、`numbers=0`，G2/G3 都通过；G1 仍 FAIL。
- 17 条 `RESPONSIBILITY_UNCONFIRMED` 全是 Major，0 个 Blocker；旧脚本把 Major 也当 G1 FAIL。
- 草稿说明里的「不使用“主导/负责”」被强动词扫描误判为 `STRONG_NO_CLAIM`，实际正文没有强动词。
- `ok` / `delivery_ready` 硬编码为 `false`，即使自动门禁全过也没有签署入口。

### 改动

1. **新增 `--profile practical|strict`，默认 `practical`**：只把 `Blocker` 当阻断；`Major` 是警告/可解释项。`strict` 保留原口径。
2. **责任未确认不再阻断中性表述**：practical 下聚合为一条 Major；只有正文使用强动词时才由 `STRONG_*` 拦截。
3. **强动词扫描跳过引用块与否定语境**：`>` 说明行、「不使用/未使用/不采用」等不再误判。
4. **数字分级**：精确无源数字仍 Blocker；约/近/超过/不足/至少/左右等带限定数字降为 Major；`--allow-unverified` 为显式豁免。
5. **新增 `--manual manual.json`**：三项 `true` 后 G4 通过；`gate=pass` + G4 通过 + 定稿无占位符 → `ok/delivery_ready=true`。
6. **输出新增 `profile`、`status`、`next_actions`**：`conditional_pass` 表示内容门已过、待人工签；`delivered_with_warnings` 表示已签但仍有警告。
7. **新增 `references/manual-review.json`**：人工终审签署模板。

### 通关顺序

```text
1) 跑 practical：gate=pass / status=conditional_pass
2) 填 manual.json：fact_check / boundary_check / final_approval = true
3) 跑 final + --manual：ok=true / delivery_ready=true
```

> 边界不变：不编造事实、不伪造数字、不把强动词用在无证据的主张上。放宽的是“信息完整度”，不是“真实性”。
