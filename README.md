# Revibing HCI systems from papers

This repository is a GitHub Codespace for **revibing**: rebuilding an interactive
system using only the paper that describes it, with a coding agent doing all of
the programming. You upload a paper PDF, and the `revibe` command walks you
through the procedure from Adar et al., *Revibing Code from Papers:
Reimplementing HCI Artifacts* (UIST '26,
[doi:10.1145/3830398.3830627](https://doi.org/10.1145/3830398.3830627)).

It can also run the other direction: build a new system from your idea, have
Codex write a CHI 2027 paper about it, and get simulated CHI reviews (see
[section 4](#4-build-a-new-system-from-an-idea-and-write-a-chi-paper)).

The coding agent is [Codex](https://github.com/openai/codex), connected to the
**U-M GPT Toolkit** with your own API key. You never edit the code yourself. Your
job is to answer the agent's questions, launch what it builds, and grade it
against a rubric.

## 1. Get your API key

Retrieve your **Codex for the Classroom** API key from the U-M GPT Toolkit (ITS
creates one for each student enrolled in the Canvas course). Keep it private: it
is billed to the course.

## 2. Create your Codespace

1. On this repository's GitHub page, click **Use this template → Create a new
   repository** (or **Fork**), so you have your own copy to commit to.
2. In your copy, click **Code → Codespaces → ⋯ → New with options**.
3. On the options page, paste your key into the **UMGPT_API_KEY** field and
   click **Create codespace**. GitHub stores it as a Codespaces secret for this
   repository, so you only do this once.

Skipped the key field? Open a terminal in the Codespace and run `revibe keys`,
which saves the key to a `.env` file that git ignores. You can also add a secret
named `UMGPT_API_KEY` at <https://github.com/settings/codespaces>. A new secret
reaches a running Codespace only after you restart it.

Setup takes a few minutes the first time. When it finishes, open a terminal
(**Terminal → New Terminal**) and check the connection:

```
revibe check
```

You should see `OK`.

## 3. Revibe a paper

Drag the paper's PDF from your computer into the `papers/` folder in the file
explorer. Then follow the steps below. Run `revibe` with no arguments at any time
to see where each project stands and what to run next.

| Step | Command | What happens |
|---|---|---|
| 1 | `revibe new papers/spellburst.pdf --name spellburst --system Spellburst` | Splits the paper into one markdown file per section, plus its images and a picture of every page, under `revibes/spellburst/paper/`. Skim them to make sure the text came through. |
| 2 | `revibe rubric spellburst` | Codex reads the paper and writes `rubric/interaction_validation.md`: a list of manual tests, each with steps and what counts as full success, partial success, or failure. Read it before you go on. |
| 3 | `revibe build spellburst` | **Unaided revibe.** Codex builds the system from the paper in `app/`. You watch it work in the terminal. When it finishes, `revibe` asks whether you want to reply. If Codex asked a question, answer from a quick read of the paper, taking its suggested option when you are unsure. If it is done, press Enter. |
| 4 | `revibe debug spellburst` | Launch the app as `app/README.md` says. If it will not start, run this, paste the error messages, and press Ctrl-D. Repeat until the app launches (usually 1–3 times). Report only errors that stop the app from starting, not bugs you notice. |
| 5 | `revibe complete spellburst` | Asks Codex to compare its implementation with the paper and add anything missing. This produces version 1. |
| 6 | `revibe grade spellburst` | Opens a fresh copy of the rubric (`rubric/graded-1.md`). Do each test in the running app, write what you saw under **Observed result**, and write `FULL`, `PARTIAL`, or `FAIL` after **Grade:**. |
| 7 | `revibe score spellburst` | Computes revibeability for your graded rubric. |
| 8 | `revibe fix spellburst` | **Aided revibe.** Hands your graded rubric to Codex to fix what failed (version 2). Then `revibe grade spellburst --new`, grade again, `revibe score`, and `revibe fix` again for version 3. |

Revibeability is the score from the paper:

```
revibeability = (2 × full + 1 × partial + 0 × fail) / (2 × number of tests)
```

`revibe score spellburst --all` lists the score from every grading round.

### Seeing the app

When the app starts a web server, the Codespace forwards its port and VS Code
shows a notification with **Open in Browser**. The **Ports** tab (next to
Terminal) lists every forwarded port if you miss it.

### Saved versions

After each step, `revibe` commits the project folder to git
(`revibe spellburst: unaided revibe (version 0)`, and so on), so you can compare
or restore versions with the Source Control panel or `git log`. Run
`git push` to save your work to GitHub. API keys are never committed: every
`.env` file is ignored.

### Iterating beyond the protocol

The steps above follow the paper: you only report launch errors and rubric
grades, so the score shows how far the paper alone gets you. Once you have that
score, you can keep improving the app in your own words. Two ways:

- **Codex sidebar.** The Codex extension opens in the sidebar and uses the same
  key and model as `revibe`. Open it with **Codex: Open Codex Sidebar** from
  the Command Palette if it is hidden. You can also write a comment in the
  code describing a change, then click the Codex button that appears above the
  comment.
- **Terminal.** `revibe chat spellburst` opens Codex in the app folder, or run
  `codex` yourself in any folder.

`revibe chat` saves a version when you quit. Edits made in the sidebar are not
saved automatically: run `revibe snapshot spellburst "what you changed"`. Write
down which grading rounds came after free-form iteration, because those scores
reflect your guidance as well as the paper.

### Downloading your work

To download a project (for example, to submit it), right-click its folder in the
Explorer, such as `revibes/spellburst`, and choose **Download as Zip**. You can
select several files or folders first. If `app/` contains `node_modules/` or a
Python `.venv/`, the zip will be large: select just the files you need instead.

### If the app needs an LLM

Many recent UIST systems call a language model. Each project's `app/.env` gets
your key and an OpenAI-compatible endpoint (`OPENAI_BASE_URL`, `OPENAI_API_KEY`,
`OPENAI_MODEL`) pointing at the U-M GPT Toolkit, and the build prompt tells Codex
to use them. Systems that need a GPU or a model you can't reach (for example,
local Stable Diffusion) may not be revibeable here. The paper reports this for
PromptPaint, and that result is worth writing up.

## 4. Build a new system from an idea and write a CHI paper

Revibing starts from someone else's paper. This pipeline runs the other way:
you describe an idea, Codex builds the system, then Codex writes a CHI 2027
paper about it, which simulated reviewers then review.

| Step | Command | What happens |
|---|---|---|
| 1 | `revibe idea sketchy` | Creates `ideas/sketchy/idea.md` and opens it. Describe the system: what it does, who it is for, the key interactions, and the research question. Codex reads only this file. (Or pass the idea directly: `revibe idea sketchy "A tool that ..."`.) |
| 2 | `revibe make sketchy` | Codex builds the system in `app/`, and records its design decisions in `DESIGN.md` and how it built the system in `BUILD_LOG.md`. Launch it, use `revibe debug` for launch errors and `revibe chat` to change it in your own words. |
| 3 | `revibe write sketchy` | Codex writes a CHI 2027 paper in `paper/`, starting from the CHI template, and compiles `paper/main.pdf`. Add `--notes my-notes.md` to give it your own observations of the system. |
| 4 | `revibe review sketchy` | Three simulated external reviewers each review the PDF on their own, then a simulated Associate Chair (AC) reads the paper and the reviews and writes a meta-review. Results go in `reviews/round-1/`, with a summary of the recommendations and the first-round outcome CHI 2027's rules would give. |
| 5 | `revibe revise sketchy` | Codex revises the paper in response to the latest reviews and writes `paper/RESPONSE.md`. Then `revibe review sketchy` again for round 2. |

`revibe pdf sketchy` recompiles the paper after you edit `main.tex` yourself.

**What Codex will not do.** The paper never reports results that do not exist.
Codex may run real technical evaluations (tests, benchmarks, walkthroughs) and
keeps their scripts and output in `paper/evidence/`. Anything that needs
participants, such as a user study, is described as a study design, with its
results left as red **PLACEHOLDER** text. References Codex is not sure of are
marked `VERIFY` in `references.bib`. `revibe pdf` counts both. A real CHI
submission with placeholders would be desk rejected: they show you exactly
what evidence the paper still needs. The paper's implementation section says
the system was built by an AI coding agent, as ACM's authorship policy
requires.

**Reviewing other papers.** `revibe review papers/my-draft.pdf` reviews any
PDF, with results in `reviews/<paper>/`. `revibe review spellburst` reviews a
revibe project's source paper. Only review papers you are allowed to share
with an AI service, such as your own drafts or published papers. Never use it
on a paper you were asked to review for a conference: ACM's peer review policy
forbids uploading a confidential submission to an AI tool.

**The CHI 2027 rules.** `chi2027/README.md` summarizes the format, length,
anonymity, and review process, with links to the official pages. Codex uses
two skills in `.agents/skills/`: `chi-paper` for writing and `chi-review` for
reviewing. The `chi-review` skill tells reviewers to tie every criticism to a
specific claim and to avoid generic comments; its
`references/specificity.md` lists the generic comments. You can also use
the skills in the Codex sidebar, e.g. "Use the chi-review skill to review
this draft."

Simulated reviews are a language model's output, not CHI's judgment. Read
them as you would any review: which points could only have been written about
this paper?

## What's in this repository

```
.devcontainer/      Codespace setup: Python 3.12, Node, Codex CLI, PyMuPDF4LLM,
                    Tectonic (LaTeX), and the Codex and Download-as-Zip extensions
.agents/skills/     Codex skills: chi-paper (writing) and chi-review (reviewing)
bin/revibe          the command
chi2027/            CHI 2027 rules and the LaTeX template
revibe/extract.py   PDF → section markdown + images + page renders (step 1)
revibe/prompts/     the prompts from the paper, one file per step, plus the
                    prompts for the idea pipeline (make, write, review, meta, revise)
revibe/cli.py       everything else
papers/             put PDFs here
revibes/            one folder per revibe project (see revibes/README.md)
ideas/              one folder per idea project (see ideas/README.md)
reviews/            simulated reviews of PDFs (see reviews/README.md)
```

The prompts in `revibe/prompts/` are the ones published in the paper, with three
additions: the rubric has a `**Grade:**` line per test so it can be scored
automatically, the build prompt names the U-M GPT Toolkit endpoint in `.env`, and
the build prompt says it is running in a Codespace. Edit them to try other
prompts. The mage and B2 cases in the paper show that the line "Create this as a
web app if you can" decides whether you get a web app or a Jupyter extension.

## Changing the model or key

```
revibe keys                  # replace the key saved in .env
revibe keys --model NAME     # use another U-M GPT Toolkit model
revibe status                # show which key (last 4 characters) and model are in use
```

`revibe` writes `~/.codex/config.toml` and `~/.codex/auth.json` following ITS's
*Codex Setup for Mac/Linux* instructions. The `codex` command and the Codex
sidebar both use them. Typing `codex` refreshes them from your key first, so it
always goes through the U-M GPT Toolkit. If the Codex sidebar asks you to sign
in, run `revibe keys`, then **Developer: Reload Window** from the Command Palette.
`revibe status` shows whether Codex is set up for the Toolkit.

Problems with the key or the Toolkit itself go to the ITS AI Services Team.
