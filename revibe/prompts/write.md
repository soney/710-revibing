Write a CHI 2027 paper about the system in ../app. You are working
in the paper folder, which already contains the CHI 2027 LaTeX
template (main.tex, references.bib, figures/).

Before you start, read the chi-paper skill
({skills_dir}/chi-paper/SKILL.md) and follow it. It explains the
CHI 2027 submission format, what CHI reviewers look for, and the
rules below in more detail.

Sources you may use:
* ../idea.md: the idea the system was built from.
* ../app: the implementation, including DESIGN.md (design
  decisions), BUILD_LOG.md (how it was built), README.md, and the
  code itself. Read the code: the paper must describe what the
  system actually does, not what the idea hoped it would do.
{notes}
Proceed in the following steps:

(1) Decide the paper's contribution type and its central claim
in one sentence. Write both, with the evidence each claim needs,
in OUTLINE.md before writing any LaTeX.

(2) Write the paper in main.tex, with references in
references.bib. Replace the template's instructional text.

(3) Compile with `revibe pdf {project}` and fix every LaTeX error
until main.pdf builds.

Rules that are not negotiable:
* Never invent results. You may run real technical evaluations
  (tests, benchmarks, example walkthroughs, measurements) and
  report what they actually produced; save the scripts and their
  raw output in evidence/ and say in the paper how they were run.
  Anything that would need participants (a user study, interviews,
  a deployment) has not happened: describe its design in full and
  put every number, quote, and finding you do not have inside
  \placeholder{...}.
* Never invent references. Cite only work you are certain exists,
  with authors, title, venue, and year you are sure of. If you are
  unsure of a detail, keep the entry but add
  note = {VERIFY: <what to check>} to it. Hallucinated references
  are grounds for desk rejection.
* The submission is anonymous: no author names, affiliations,
  acknowledgments, funding, or links that identify anyone. Refer
  to any prior work by the authors in the third person.
* Under ACM's authorship policy, AI used to conduct research must
  be described in the methods. This system was built by an AI
  coding agent (Codex, model {model}) from a written idea: say so
  in the implementation section, and describe how it was built
  using BUILD_LOG.md.
* Figures you cannot produce for real (for example, screenshots
  of the running app) go in \figplaceholder{...} with a precise
  description of what the figure must show. Every figure, real or
  placeholder, needs a caption and alt text (\Description{...}).
