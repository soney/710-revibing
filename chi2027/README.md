# CHI 2027 materials

Everything here was checked against the CHI 2027 web site on 2026-12-09.

```
template/                 the LaTeX template for a CHI 2027 submission
  main.tex                acmart, single-column anonymous review format
  references.bib          bibliography (one real example entry)
  figures/                put figures here
```

The Codex skills that use these rules live in `.agents/skills/`:

- `chi-paper/` tells Codex how to write and revise a CHI paper
  (`revibe write`, `revibe revise`).
- `chi-review/` tells Codex how to review as an external reviewer or as the
  AC (`revibe review`). Its `references/` folder summarizes the 2027 review
  process, the eight contribution types, and the generic review comments to
  avoid.

Codex finds these skills on its own when it runs inside this repository, so
you can also ask the Codex sidebar to use them, e.g. "Use the chi-review
skill to review papers/my-draft.pdf."

## CHI 2027 in brief

- **Conference:** May 10–14, 2027, Pittsburgh (David L. Lawrence Convention
  Center).
- **Papers deadline:** September 10, 2026. Reviews were released November 5;
  revisions were due December 3; final notifications go out December 17, 2026.
- **Format:** the single-column ACM template,
  `\documentclass[manuscript,review,anonymous]{acmart}`. Two-column
  submissions are desk rejected.
- **Length:** counted in words, without references, captions, or appendices.
  5,000–8,000 encouraged; under 5,000 is a short paper; over 12,000 needs a
  strong justification. Abstract: 150 words or fewer.
- **Review:** one Associate Chair (AC) and three external reviewers per
  paper. No 1AC/2AC, no subcommittees (authors choose expertise descriptors
  instead). Before full review, an "Assisted Desk Reject" (ADR) stage
  removed 29.8% of 2027 submissions.
- **Recommendations:** A, ARR, RR, RRX, X. Three reviews of ARR or better
  lead to minor revisions; a majority of A/ARR leads to major revisions.
  One four-week revision, then Accept or Reject.
- **AI:** CHI follows ACM's policies. Authors describe AI used in the
  research in the methods section. Reviewers may not upload a confidential
  submission to an AI tool that does not guarantee confidentiality.

A note on simulated reviews: only review papers you are allowed to share
with an AI service, such as your own drafts or published papers. Never use
`revibe review` on a paper you were asked to review for a conference.

## Sources

- https://chi2027.acm.org/authors/papers/
- https://chi2027.acm.org/chi-publication-formats/
- https://chi2027.acm.org/authors/papers/papers-review-process/
- https://chi2027.acm.org/guide-to-reviewing-papers/
- https://chi2027.acm.org/chi-anonymization-policy/
- https://chi2027.acm.org/submission-guides/contributions-to-chi/
- https://chi2027.acm.org/2026/08/17/how-the-chi-2027-papers-review-process-will-work/
