---
name: chi-paper
description: Write or revise a CHI 2027 Papers submission in the ACM acmart LaTeX template (single-column, anonymous review format), following CHI 2027's format, length, anonymity, and contribution guidance, without inventing results or references. Use when asked to draft, write, revise, or check a CHI paper.
---

# Writing a CHI 2027 paper

The template is in `chi2027/template/` at the repository root (`main.tex`,
`references.bib`, `figures/`). It is already set up for CHI 2027 review:
`\documentclass[manuscript,review,anonymous]{acmart}`. Do not change the
document class options: CHI desk-rejects submissions in any other format,
including two-column `sigconf`, which is only for the final version.

Compile with `revibe pdf <project>` (or `latexmk -pdf main.tex`, or
`tectonic main.tex`).

## Before writing: the claim and its evidence

1. Pick the contribution type from
   `../chi-review/references/contribution-types.md`, and read the questions
   reviewers will ask of that type. A systems paper is the type
   "Systems, Tools, Architectures, and Infrastructure."
2. Write the central claim in one sentence, then the 2 to 4 claims that
   support it. For each claim, name the evidence that supports it and where
   it will appear in the paper. A claim with no evidence is either cut,
   scoped down, or marked as future work.
3. Read `../chi-review/references/specificity.md`: it lists the objections
   reviewers raise by default. Pre-empt the ones that apply to your claim,
   and ignore the ones that do not.

## Format and length (CHI 2027)

- **Length is counted in words**, excluding references, figure and table
  captions, and appendices. 5,000 to 8,000 words are encouraged; under 5,000
  is a short paper; over 12,000 needs a strong justification. Length should
  be "commensurate with" the contribution.
- **Abstract:** 150 words or fewer.
- **Stand-alone:** everything needed to understand the contribution must be
  in the main PDF, not in supplementary material.
- **Accessibility:** every figure needs a caption and a text description in
  `\Description{...}`. Reviewers can flag inaccessible papers.
- **CCS concepts and keywords:** keep the template's `CCSXML`, `\ccsdesc`,
  and `\keywords` blocks filled in (generate concepts at https://dl.acm.org/ccs).

## Anonymity

- No author names, affiliations, acknowledgments, grant numbers, or
  identifying links, study sites, or IRB names. Use the template's anonymous
  author block as is.
- Cite your own prior work in the third person ("As Smith et al. [3]
  showed"). Never cite a reference as "Anonymous": CHI treats that as
  grounds for desk rejection.
- Supplementary material and any links must be anonymous too.

## Honesty rules

- **Never invent results.** Report only what was actually done and measured.
  Technical evaluations you actually ran (tests, benchmarks, walkthroughs)
  are evidence: keep the scripts and raw output in `evidence/` and describe
  how they were run. Anything requiring participants that has not happened
  goes in `\placeholder{...}`, with the study design described in full.
- **Placeholders are honest, but not submittable.** CHI desk-rejects
  "incomplete or placeholder content." The placeholders show the student
  exactly what evidence the paper still needs.
- **Never invent references.** Cite only work you are certain exists. If a
  detail is uncertain, keep the entry and add `note = {VERIFY: ...}`.
  CHI reviewers are told they are responsible for the references they cite;
  authors are too.
- **Describe AI used in the research.** The ACM Policy on Authorship
  requires that AI used to conduct research, including to write code and
  build artifacts, "be described in detail in the methods section." If an
  AI coding agent built the system, the implementation section says which
  agent and model, what it was given, and how its work was checked. AI used
  only to help write the text no longer has to be disclosed under ACM's
  policy, but the authors remain responsible for every word.

## Revising after reviews

CHI 2027 has no rebuttal: authors of papers that get minor or major
revisions submit, within four weeks, a revised paper with the changes
highlighted and a response letter. In the response, address every point in
the AC's meta-review first, then the reviewers' other points; for each, say
what changed and where, or why not. A request you cannot meet in four weeks
(such as a new field deployment) is answered by scoping the claim, not by
promising or inventing new evidence.

## Sources

- Call for papers, dates, length: https://chi2027.acm.org/authors/papers/
- Publication formats: https://chi2027.acm.org/chi-publication-formats/
- Anonymization policy: https://chi2027.acm.org/chi-anonymization-policy/
- Contributions to CHI: https://chi2027.acm.org/submission-guides/contributions-to-chi/
- Accessible submissions: https://sigchi.org/resources/guides-for-authors/accessibility/
- ACM Policy on Authorship: https://www.acm.org/publications/policies/new-acm-policy-on-authorship
