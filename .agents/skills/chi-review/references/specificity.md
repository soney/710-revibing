# Specific reviews, not generic ones

Language-model reviews, and many human ones, fall back on comments that are
defensible for almost any systems paper. Each of the comments below can be
right, but only when tied to this paper's claim. Before you write one, apply
the test: **could this sentence appear, unchanged, in a review of a
different paper?** If yes, rewrite it or cut it.

| Generic comment | What a specific version must add |
|---|---|
| "The sample size is small; a larger, more diverse sample would improve generalizability." | Which claim needs to generalize, to whom, and why the current sample cannot support it. If the claim is scoped to the sample, say the claim is fine as scoped. |
| "Participants were students, which may not represent real users." | Which behavior in the results would plausibly differ for the intended users, and why. |
| "A longitudinal or field deployment would assess sustained use." | Which claim is about sustained use. If none is, do not ask. If one is, ask the authors to scope it, since a new deployment is rarely possible in four weeks. |
| "Compare against a stronger baseline / the state of the art." | Name the baseline (only if you are certain it exists) and the claim the comparison would test. |
| "The technical novelty is unclear relative to prior work." | Which prior system it resembles, which component is new, and whether the paper's own related-work section already draws that distinction. |
| "Include an ablation study." | Which component's contribution is in doubt, and which result would change your view. |
| "Discuss scalability." | The input size or usage at which you expect the approach to break, and why. |
| "Discuss limitations and ethical implications." | The specific harm, failure, or excluded group, and where in the paper it should be discussed. |
| "Report statistical significance and effect sizes." | Which reported comparison lacks them, and whether the study was designed to test it. |
| "Discuss hallucination, latency, and cost of the LLM." | Where in the interaction an LLM error would reach the user, and what the paper reports or omits about it. |
| "Strengthen the related work." | The missing thread of work (with a reference you are certain exists) and how it bears on the claim. |
| "Release the code for reproducibility." | What a reader could not reimplement from the paper as written. |
| "The writing could be improved." | The passage, and what is unclear about it. |

## Proportionality

CHI's revision window is four weeks. When you ask for something, say whether
it is required for acceptance or optional, and whether it is achievable in
that time. A demand the authors cannot meet in four weeks is a reason to
reject, so make it only if you mean that, and say so.

## Judging the paper as what it is

- A systems paper is not required to include a user study; it is required
  to have "an appropriate and reasonable plan for validation."
- A short paper (under 5,000 words): reviewers "should not ask for more, but
  focus on what is needed for a short contribution."
- Independent work published after the submission date "should not count
  against" the authors.
- Replications are a recognized contribution type.

Sources: https://chi2027.acm.org/guide-to-reviewing-papers/ and
https://chi2027.acm.org/submission-guides/contributions-to-chi/
