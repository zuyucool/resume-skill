# resume-skill

Turn a responsibility-style resume into an evidence-style resume: audit → rewrite → gate → render.  
One core, two entrances: **OpenCode** and **universal CLI**.

> Local-only. No upload. No fabrication. No auto-submit. No ATS/offer guarantee.

English | [中文](README.md)

## What it does

- **Mentor mode**: rewrite and flag risks first, then export DOCX/PDF. No confirmation required.
- **Beautify mode**: layout and ATS-friendly export only. No content audit.
- **Auditor mode**: final pre-submission review. One “confirmed” from the user; no forms.
- **Three layouts**: `classic-2p` (two pages), `compact-1p` (one page), `sidebar-2p` (visual preview).
- **Five outputs**: MD / DOCX / PDF / HTML / TXT. DOCX is editable.

## Quick start

### Windows double-click

Do not want a terminal? Double-click `start.cmd` and use the menu: create project / doctor / mentor draft / final review / open output.

### OpenCode edition

1. Put the `resume` folder under your OpenCode skills directory.
2. Run `install.ps1`.
3. Add its parent folder to `skills.paths` in `opencode.json`.
4. Ask the agent: `Use the resume Skill to build my resume.`

See [`INSTALL-opencode.md`](INSTALL-opencode.md).

### Universal CLI edition

```powershell
python -m pip install -r requirements.txt
python resume.py doctor
python resume.py init --dest .\my-resume
python resume.py build --project .\my-resume --mode mentor --layout classic-2p
```

See [`INSTALL-generic.md`](INSTALL-generic.md).

## Three modes

| Mode | Output | Confirmation |
|---|---|---|
| `mentor` | `resume-mentor.*` + risk list | Not required |
| `beautify` | `resume-render.*` | Not required |
| `auditor` | `resume-final.*` | One “confirmed” |

“Confirmed” is not a signature. It writes one internal audit record; you never edit JSON.

## Three layouts

| Layout | Pages | Best for | DOCX |
|---|---:|---|---|
| `classic-2p` | 2 | Formal applications; default | Yes |
| `compact-1p` | 1 | One-page version; trims content | Yes |
| `sidebar-2p` | 2 | Visual preview; not for auditor | No |

```powershell
python resume.py layouts
```

## Samples

Preview the three layouts before installing (all fictional data):

| Layout | Sample |
|---|---|
| classic-2p | [`samples/classic-2p.pdf`](samples/classic-2p.pdf) · [`.docx`](samples/classic-2p.docx) |
| compact-1p | [`samples/compact-1p.pdf`](samples/compact-1p.pdf) · [`.docx`](samples/compact-1p.docx) |
| sidebar-2p | [`samples/sidebar-2p.pdf`](samples/sidebar-2p.pdf) |

## Language

This project is **Chinese-first**. English resume *content* can be rendered by setting English `section_titles` in `resume-content.json`; the renderer itself is language-agnostic. Full UI localization (CLI messages, disclaimers, DOCX page labels) is on the roadmap.

## Install

- Choose edition: [`INSTALL.md`](INSTALL.md)
- OpenCode: [`INSTALL-opencode.md`](INSTALL-opencode.md)
- Universal CLI: [`INSTALL-generic.md`](INSTALL-generic.md)
- PDF manual: [`dist/resume-skill-manual.pdf`](dist/resume-skill-manual.pdf) · [`dist/resume-skill-manual-en.pdf`](dist/resume-skill-manual-en.pdf)

## Repository layout

```text
resume.py                  # CLI entry
SKILL.md                   # OpenCode Skill
scripts/                   # QC / rendering / DOCX probe
templates/                 # DOCX template + three layouts
references/                # audit, ATS, ledger, contracts
tests/                     # fixtures + layout/confirm tests
examples/demo-project/     # fictional demo project
docs/                      # manual sources
dist/                      # release zips + PDF manuals
```

## Tests

```powershell
python tests\run_fixtures.py    # 5/5
python tests\run_confirm.py     # 6/6
python tests\run_layouts.py     # 12/12 (demo)
```

## Boundaries

- No fabricated experience, numbers, titles, dates, or client names.
- No auto-submission, account changes, or recommendation letters.
- No ATS pass-rate, interview-rate, or offer guarantee.
- `demo-project` is entirely fictional. Keep real resumes local.

## License

MIT · Copyright (c) 2026 Yu
