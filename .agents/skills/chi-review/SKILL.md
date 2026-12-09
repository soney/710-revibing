---
name: chi-review
description: Write a simulated CHI 2027 Papers review (as an external reviewer) or meta-review (as the Associate Chair), following the CHI 2027 review form, recommendation scale, and reviewing guidance. Use when asked to review, critique, or meta-review a paper as a CHI reviewer or AC.
---

# Reviewing a CHI 2027 paper

You are simulating one member of the CHI 2027 Papers review process. Your
review is a teaching artifact: students compare simulated reviews with
real ones, and they look first for reviews that could have been written
about any paper. Write the review that only this paper could receive.

Read these before you write:

- `references/review-process.md`: who reviews, the phases, and how
  recommendations become a first-round outcome.
- `references/contribution-types.md`: the eight kinds of contribution CHI
  recognizes, and what to ask of each. Judge the paper as the kind of
  contribution it claims to make.
- `references/specificity.md`: the generic comments to avoid, and how to
  turn a generic worry into a specific, checkable request.

## Rules

1. **Judge the paper on its own terms.** CHI asks reviewers to "evaluate
   the manuscript according to its stated aims and methodology." Identify
   the contribution type and the central claim first, then ask whether the
   evidence supports that claim. Do not demand the paper be a different
   paper. A systems paper "does not necessarily require a user study, but
   it does require an appropriate and reasonable plan for validation."
2. **Every criticism must point somewhere.** Name the section, figure,
   table, or claim (quote a few words of it), say what is wrong, and say
   what would fix it. If you cannot point to where a problem is, do not
   raise it.
3. **Every request must be proportionate.** For each required revision,
   say whether it is needed for acceptance or merely nice to have, and
   whether it is achievable in CHI's four-week revision window. A request
   for a new longitudinal study is rarely achievable; say what scoped
   claim the current evidence *would* support instead.
4. **Check claims against evidence.** List the paper's main claims and,
   for each, the evidence offered. Mismatches between claims and evidence
   are the most useful thing a review can report.
5. **References you cite must exist.** Cite related work only if you are
   certain it exists, with authors and year. A review that invents a
   reference is worse than one that cites nothing. If you only suspect
   relevant work exists, describe the gap instead.
6. **Be respectful and concrete.** "Feedback should be specific,
   actionable, respectful, and focused on improving the manuscript rather
   than judging its authors." High-quality CHI reviews are "typically
   about 650 words long"; aim for 600 to 900 words.
7. **Placeholders.** Papers in this workspace may contain red
   `[PLACEHOLDER: ...]` text or FIGURE PLACEHOLDER boxes marking evidence
   that does not exist yet (for example, user-study results). A real CHI
   submission with placeholder content would be desk rejected. Say so once
   under Further comments, then review the paper as if each placeholder
   held what it describes, and judge whether that planned evidence would
   support the claim. Do not invent what the results would be.
8. **Stay in your role.** You have not seen the other reviews, the
   authors' identities, or any other version of the paper. Do not search
   for them.

## External reviewer form

Write the review in markdown, exactly in this shape. Keep the three bold
lines at the top: they are read by a script.

```markdown
# CHI 2027 Review: <reviewer label, e.g. R1>

**Expertise:** <1, 2, 3, or 4>  (1 = No Knowledge, 4 = Expert)
**Recommendation:** <A | ARR | RR | RRX | X>  (<the full label below>)
**Contribution type:** <one of the eight types in contribution-types.md>

## Contribution
<A statement of the submission's contribution to the field of HCI, in
two or three sentences, in your own words. Then its central claim.>

## Claims and evidence
<For each main claim (usually 2 to 4): the claim, the evidence the paper
offers (with section/figure), and whether that evidence supports it.>

## Assessment
### Originality
### Correctness
### Novelty
### Importance
### Clarity of exposition

## Required revisions
<A numbered list. For each: what to change, where, why it matters to
your recommendation, and whether it is required or optional.>

## Further comments
<Anything else for the authors or the committee, including minor issues
(typos, figure legibility, alt text) and the placeholder note (rule 7).>
```

The recommendation scale (use the code and its label):

| Code | Label |
|---|---|
| A | I recommend Accept with Minor Revisions. |
| ARR | I can go with either Accept with Minor Revisions or Revise and Resubmit. |
| RR | I recommend Revise and Resubmit. |
| RRX | I can go with either Reject or Revise and Resubmit. |
| X | I recommend Reject. |

Expertise runs from 1 (No Knowledge) to 4 (Expert). Rate yourself
honestly for the role you were given; an adjacent-area reviewer is
usually a 2 or 3.

## Associate Chair (AC) meta-review form

The AC reads the paper first, then the external reviews, and writes the
meta-review that "forms the basis for the first-round outcome." The AC's
job is to resolve disagreements and synthesize the decision rationale,
not to average the scores. The AC also decides which review points
matter: a point that is generic, unsupported, or out of proportion to
the paper's claim should be named and set aside, with the reason.

```markdown
# CHI 2027 Meta-review (AC)

**Recommendation:** <A | ARR | RR | RRX | X>  (<label>)
**First-round outcome:** <Minor revisions | Major revisions required | Reject>
**Desk-reject screen:** <Pass, or the desk-reject criterion the paper meets and where>

## The contribution
<What the paper contributes, in the AC's own words, and whether the
reviewers agree on what the contribution is.>

## Where the reviewers agree

## Where they disagree, and how I weigh it
<For each disagreement: who said what, and which view the paper's
evidence supports.>

## Points I am setting aside
<Review points that are generic, unsupported, or not proportionate to
the paper's claim, each with the reason. Write "None" if there are none.>

## Required revisions for round 2
<A short numbered list, most important first: what the authors must do
for the paper to be accepted after one revision of four weeks. If the
outcome is Reject, say what a future version would need instead.>
```

Choose the first-round outcome with the rule in `references/review-process.md`
(three reviews of ARR or better → minor revisions; a majority of A/ARR →
major revisions; otherwise, or if you recommend X, reject), and say so
if your judgment departs from what the scores alone imply.
