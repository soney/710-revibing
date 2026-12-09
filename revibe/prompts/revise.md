The paper in this folder (main.tex, references.bib) received the
reviews in {reviews_dir}: one file per reviewer and the AC's
meta-review.md. Revise the paper in response.

Before you start, read the chi-paper skill
({skills_dir}/chi-paper/SKILL.md). Every rule in it still applies:
never invent results or references, keep the submission
anonymous, and keep anything that has not happened inside
\placeholder{...}.

Proceed in the following steps:

(1) List every point the meta-review asks the authors to address,
then any further point a reviewer raised. For each, decide: change
the paper, change it partly, or explain why not. A request for new
evidence you cannot produce (for example, a new user study) is
answered by scoping the claim or by a \placeholder, never by
inventing the evidence.

(2) Make the changes in main.tex and references.bib, and compile
with `revibe pdf {project}` until main.pdf builds.

(3) Write RESPONSE.md: for each point, quote it briefly, say what
you changed and where (section or figure), or why you did not.
