# CMVA Router report, ACL format

This is the final report as an ACL-style LaTeX project; it replaces `../REPORT.md` as the version to submit.

## Compile on Overleaf
1. `make report-zip` (from the repo root) builds `build/cmva_router_acl.zip`.
2. Overleaf → **New Project → Upload Project** → choose the zip.
3. The compiler is pdfLaTeX (Overleaf's default). Click **Recompile**; Overleaf runs BibTeX itself.

## Compile locally
`make report-pdf` writes `docs/report/acl/main.pdf`. It needs pdfLaTeX and BibTeX, plus the packages `inconsolata`, `multirow`, `enumitem` and `float`. With BasicTeX: `tlmgr --usermode install inconsolata multirow enumitem`.

## Switches in `main.tex`
- `\usepackage[final]{acl}`: camera-ready look. Use `[review]` for an anonymous, line-numbered copy, or `[preprint]` for page numbers.
- `\evidencetrue`: prints the grey `[D-0xx]` tags that point to `docs/DECISIONS.md`. Set `\evidencefalse` to hide them all for submission.

## Files
| File | What |
|---|---|
| `main.tex` | the paper |
| `references.bib` | BibTeX; arXiv author lists checked against arxiv.org on 2026-11-18 |
| `acl.sty`, `acl_natbib.bst` | official style files, from github.com/acl-org/acl-style-files |
| `figures/` | copies of `docs/diagrams/*.png` and `reports/p7_rouge_vs_paper.png`; re-copy them if a diagram changes |

## Length
15 pages: about 13 pages of body (§8, steerability and circular evaluation, is pages 11–12), then the Limitations section, references and appendix. ACL long papers allow 8 pages of body, with Limitations, references and appendices excluded. If the course enforces that limit, the easiest cuts are §7.3–7.5 and Tables 8 and 11.
