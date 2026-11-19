# Hand-off: P6 write-up (report + slides) for CMVA Router

You are writing the final report and slide outline for the CMVA Router project (Fordham NLP, owner MJ). All experiments are finished. **This is a writing task: no new experiments, no GPU jobs, no Colab, and no change to any number.**

## Read first, in this order
1. `CLAUDE.md`: repo rules and the style for talking to MJ.
2. `README.md`: the result and the four diagrams (`docs/diagrams/*.png`).
3. `docs/PLAN.md` §P6: the report outline and the limitations to state.
4. `docs/RESULTS.md`: every phase's numbers.
5. `docs/DECISIONS.md`: why each choice was made. D-001…D-005 (data, framing), D-014…D-028 (router, judges, eval sets), D-032…D-039 (generator, prompts, P4), D-040…D-043 (P5, dropped), D-044…D-051 (P7, the headline).
6. `docs/EVAL.md`: metric definitions.
7. The `reports/*.md` files that the D-entries cite. The figure for the headline is `reports/p7_rouge_vs_paper.png`.

## Deliverables (on a new branch `p6-writeup`)
1. **`docs/report/REPORT.md`**: the course report, 8–10 pages when rendered. Sections:
   1. Introduction
   2. Related work (the CMVA paper, MIC, moral foundations, routing / mixture-of-experts style selection, LoRA)
   3. Data and preprocessing (D-002…D-005, the leak fix, `docs/diagrams/data_cleaning.png`)
   4. Method: router, k-policy G17, judges, generator, SFT (`training.png`, `pipeline.png`)
   5. Experimental setup: Settings A/B, configs A1–A3 and B0–B5, dev/test protocol, paired bootstrap, two runs (`evaluation.png`)
   6. Results, with CIs: P1 router; P2 judges, including the failed gates; P3/P4 prompt-based; P7 vs the paper
   7. Analysis: where the ROUGE gain comes from (style, not tags; D-051 point 3); value-match trade-off; care dominance; multi-value questions; routing with the SFT generator
   8. What did not work: P2 reward gates, P5 dropped, G17 on multi-value questions
   9. Limitations
   10. Conclusion

   Use Markdown tables and the existing PNGs (relative paths). Do not make new figures unless one is missing and can be drawn from numbers already in `reports/`.
2. **`docs/report/SLIDES.md`**: a ~10-slide outline. Each slide has a title, 3–5 bullets, the figure or table it shows, and speaker notes of 2–3 sentences. Slide 1 is the result (paper 0.165 vs ours 0.223 ROUGE-L, 6 calls vs 1).
3. A short entry in `docs/PLAN.md`'s status table marking P6 report and slides as drafted.

## Hard rules
- **Every number must trace to a file.** After each table or claim, cite the D-entry and/or the report path (e.g. "(D-051; `reports/test_sft2_a_vs_paper.md`)"). If you can't find a number in the repo, don't use it; leave a `TODO(MJ)` instead.
- **Claims follow CLAUDE.md rule 3.** A difference is claimed only when its paired-bootstrap 95% CI excludes 0; otherwise write "no detectable difference".
- **Report what failed as plainly as what worked.** That covers the reward-model gates (D-025), P5 dropped (D-043), the original value guard failing (−0.103, D-051), the router not beating always-care with the SFT generator, and G17 not beating top-1 on multi-value questions.
- **State the comparability caveats for the paper comparison.** Row-level vs question-level split, unstated ROUGE settings (unstemmed 0.216), values read off a bar chart, and that the paper's 12B RL agents were not re-run.
- **Limitations** must include at least the list in `docs/PLAN.md` §P6, plus D-051's: one seed, Setting A's oracle profile, nondeterministic generation (D-037), and judges that are models (D-030 refusals).
- **Style** (from CLAUDE.md): concise; tables first; explain *why* a method was chosen over the alternatives; define terms as they come up; open each method section with a real example (test item e0462 is used in the diagrams). No marketing language.
- **Privacy.** Do not quote MIC text beyond the short examples already in the diagrams and the README; keep test answers to the e0462 example. Never put credentials, tokens or email addresses anywhere.
- **Repo rules.** Never commit `data/`, `artifacts/`, `.env` or weights. Run `make lint` and `make test-all` and check the real exit code before committing. Open a PR into `main` and merge it once both are green. Don't tag a release; MJ does that.

## Finish with
A short report to MJ: the files written, the PR link, every `TODO(MJ)` left and why, and any number in the docs that you found inconsistent (report it; don't fix it silently).
