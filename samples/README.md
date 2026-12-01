# Samples (fictional data)

These are generated from `examples/demo-project`, which is entirely fictional.
Use them to preview the three layouts before installing anything.

| File | Layout | Pages |
|---|---|---:|
| `classic-2p.pdf` / `.docx` | classic-2p | 2 |
| `compact-1p.pdf` / `.docx` | compact-1p | 1 |
| `sidebar-2p.pdf` | sidebar-2p | 2 |

`sidebar-2p` intentionally has no DOCX.

## Regenerate

```powershell
python resume.py build --project .\examples\demo-project --mode mentor --layout classic-2p --outdir .\_samples\classic-2p
python resume.py build --project .\examples\demo-project --mode mentor --layout compact-1p --outdir .\_samples\compact-1p
python resume.py build --project .\examples\demo-project --mode mentor --layout sidebar-2p --outdir .\_samples\sidebar-2p
```

> All names, companies, schools, phone numbers, and emails are fictional.
> Do not put real resumes in this folder.
