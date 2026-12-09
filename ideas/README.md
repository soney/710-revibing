# ideas/

One folder per system built from an idea, created by `revibe idea`:

```
<name>/
  idea.md                       your description of the system (Codex reads only this)
  app/                          the system Codex builds (`revibe make`)
    DESIGN.md, BUILD_LOG.md     Codex's design decisions and build log (used by the paper)
  paper/                        the CHI 2027 paper (`revibe write`)
    main.tex, references.bib    the LaTeX source, from chi2027/template
    main.pdf                    the compiled paper (`revibe pdf`)
    OUTLINE.md                  the claims and the evidence each one needs
    evidence/                   scripts and raw output of any technical evaluation
    RESPONSE.md                 the response to reviewers (`revibe revise`)
  reviews/round-N/              simulated reviews (`revibe review`)
    reviewer-K-RK.md            the external reviews
    meta-review.md              the AC's meta-review
    summary.md                  recommendations and the first-round outcome
    submission.pdf              the exact PDF that was reviewed
  revibe.json                   steps taken
```
