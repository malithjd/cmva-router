# CMVA Router report, ACL format

This is the final report as an ACL-style LaTeX project.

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
17 pages. The body (Introduction through Conclusion, with every body figure and table) ends on page 8, meeting the strict 8-page limit. Limitations, references and the appendices follow and do not count toward it. The appendices hold the detailed method, analysis, data tables and the figures moved out of the body. Check after any edit: in `main.aux`, the label `end:body` must show page 8 or less, and every body float label (`tab:findings`, `fig:pipeline`, `tab:configs`, `tab:p4cmp`, `tab:p7`, `tab:dpobar`, `tab:threejudges`, `tab:gap`) must show page 8 or less.
