"""revibe: reimplement an HCI system from its paper with Codex + U-M GPT Toolkit.

The steps mirror Figure 2 of Adar et al., "Revibing Code from Papers" (UIST '26):

    revibe new paper.pdf      (1) paper -> section markdown + images
    revibe rubric NAME        (2) generate the revibeability rubric
    revibe build NAME         (3) unaided revibe          -> version 0
    revibe debug NAME         (4) paste launch errors, fix (repeat as needed)
    revibe complete NAME      (5) add missing features    -> version 1
    revibe grade NAME         (6) grade a fresh copy of the rubric by hand
    revibe score NAME             compute revibeability for the graded rubric
    revibe fix NAME           (7) aided revibe from the graded rubric -> version 2, 3, ...

    revibe chat NAME              iterate in your own words (outside the protocol)
    revibe snapshot NAME "msg"    commit the project after edits in the Codex sidebar

Build a new system from an idea and write a CHI 2027 paper about it:

    revibe idea NAME              (1) start a project: describe your idea in idea.md
    revibe make NAME              (2) Codex builds the system from idea.md
    revibe write NAME             (3) Codex writes the CHI paper (LaTeX -> paper/main.pdf)
    revibe pdf NAME                   recompile paper/main.pdf
    revibe review NAME            (4) simulated CHI reviews + AC meta-review
    revibe revise NAME            (5) Codex revises the paper in response to the reviews

`revibe review` also takes a PDF (revibe review papers/draft.pdf) or a revibe
project (reviews its source paper).

Run `revibe help` for this list, `revibe status` to see where each project is.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPTS = Path(__file__).resolve().parent / "prompts"
PAPERS = ROOT / "papers"
REVIBES = ROOT / "revibes"
IDEAS = ROOT / "ideas"
REVIEWS = ROOT / "reviews"
SKILLS = ROOT / ".agents" / "skills"
TEMPLATE = ROOT / "chi2027" / "template"
ENV_FILE = ROOT / ".env"

BASE_URL = "https://api.toolkit.umgpt.umich.edu/v1"
DEFAULT_MODEL = "gpt-6-luna"
CODEX_HOME = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))

# ----------------------------------------------------------------- utilities


def say(msg: str = "") -> None:
    print(msg, flush=True)


def die(msg: str) -> None:
    print(f"revibe: {msg}", file=sys.stderr)
    sys.exit(1)


def read_env_file(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
            if m:
                out[m.group(1)] = m.group(2).strip().strip("'\"")
    return out


def set_env_vars(path: Path, values: dict[str, str], header: str = "") -> None:
    """Set KEY=value lines in a .env file, keeping any other lines as they are."""
    lines = path.read_text().splitlines() if path.exists() else ([header] if header else [])
    remaining = dict(values)
    for i, line in enumerate(lines):
        m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
        if m and m.group(1) in remaining:
            lines[i] = f"{m.group(1)}={remaining.pop(m.group(1))}"
    lines += [f"{k}={v}" for k, v in remaining.items()]
    path.write_text("\n".join(lines) + "\n")
    path.chmod(0o600)


def settings() -> dict[str, str]:
    """API key + model: Codespaces secret / environment first, then ./.env."""
    file_vals = read_env_file(ENV_FILE)
    key = os.environ.get("UMGPT_API_KEY") or file_vals.get("UMGPT_API_KEY", "")
    model = os.environ.get("UMGPT_MODEL") or file_vals.get("UMGPT_MODEL") or DEFAULT_MODEL
    return {"key": key.strip(), "model": model.strip()}


def configure_codex(quiet: bool = False) -> bool:
    """Write ~/.codex/config.toml and auth.json for U-M GPT Toolkit (per ITS setup docs)."""
    s = settings()
    if not s["key"]:
        if not quiet:
            say("No U-M GPT Toolkit API key found. Run `revibe keys` to enter one.")
        return False
    CODEX_HOME.mkdir(parents=True, exist_ok=True)
    auth = CODEX_HOME / "auth.json"
    auth.write_text(json.dumps({"auth_mode": "apikey", "OPENAI_API_KEY": s["key"]}, indent=2) + "\n")
    auth.chmod(0o600)
    (CODEX_HOME / "config.toml").write_text(
        "# Written by `revibe` from your UMGPT_API_KEY. Re-run `revibe keys` to change it.\n"
        'model_provider = "toolkit"\n'
        f'model = "{s["model"]}"\n'
        "# Use the API key in auth.json (no ChatGPT sign-in, no OS keychain), for both\n"
        "# the codex CLI and the Codex editor extension.\n"
        'forced_login_method = "api"\n'
        'cli_auth_credentials_store = "file"\n'
        "\n"
        "[model_providers.toolkit]\n"
        'name = "UM GPT Toolkit"\n'
        f'base_url = "{BASE_URL}"\n'
        "requires_openai_auth = true\n"
        "\n"
        f'[projects."{ROOT}"]\n'
        'trust_level = "trusted"\n'
    )
    if not quiet:
        say(f"Codex is configured for U-M GPT Toolkit (model {s['model']}).")
    return True


def require_key() -> dict[str, str]:
    if not configure_codex(quiet=True):
        die("no U-M GPT Toolkit API key yet. Run `revibe keys` first.")
    if not shutil.which("codex"):
        die("the codex CLI is not installed. Run `npm install -g @openai/codex`.")
    return settings()


def prompt(name: str, **fields: str) -> str:
    text = (PROMPTS / f"{name}.md").read_text()
    for k, v in fields.items():
        text = text.replace("{" + k + "}", v)
    return text.strip() + "\n"


def all_projects() -> list[Path]:
    return sorted(p for base in (REVIBES, IDEAS) if base.is_dir()
                  for p in base.iterdir() if p.is_dir())


def project(name: str) -> Path:
    for base in (REVIBES, IDEAS):
        if (base / name).is_dir():
            return base / name
    known = ", ".join(p.name for p in all_projects()) or "none yet"
    die(f"no project named '{name}' (projects: {known}). Start one with "
        "`revibe new PAPER.pdf` or `revibe idea NAME`.")


def is_idea(d: Path) -> bool:
    return d.parent == IDEAS


def idea_project(name: str) -> Path:
    d = project(name)
    if not is_idea(d):
        die(f"'{name}' is a revibe project. This step is for idea projects (`revibe idea NAME`).")
    return d


def revibe_project(name: str) -> Path:
    d = project(name)
    if is_idea(d):
        die(f"'{name}' is an idea project. This step is part of the revibe protocol; "
            f"for idea projects use `revibe chat {name}` to change the system.")
    return d


def meta(d: Path) -> dict:
    f = d / "revibe.json"
    return json.loads(f.read_text()) if f.exists() else {"name": d.name, "system_name": d.name, "log": []}


def save_meta(d: Path, m: dict) -> None:
    (d / "revibe.json").write_text(json.dumps(m, indent=2) + "\n")


def log_step(d: Path, step: str) -> None:
    m = meta(d)
    m.setdefault("log", []).append(step)
    save_meta(d, m)
    snapshot(d, step)


def snapshot(d: Path, step: str) -> None:
    """Commit the project folder so every version can be compared or restored."""
    if os.environ.get("REVIBE_NO_COMMIT"):
        return
    rel = d.relative_to(ROOT)
    try:
        subprocess.run(["git", "add", "-A", str(rel)], cwd=ROOT, check=True, capture_output=True)
        r = subprocess.run(
            ["git", "commit", "-q", "-m", f"revibe {d.name}: {step}", "--", str(rel)],
            cwd=ROOT, capture_output=True, text=True,
        )
        if r.returncode == 0:
            say(f"Snapshot committed: revibe {d.name}: {step}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass


def write_app_env(d: Path) -> None:
    """Give the revibed app an OpenAI-compatible endpoint (U-M GPT Toolkit)."""
    s = settings()
    (d / "app").mkdir(exist_ok=True)
    set_env_vars(
        d / "app" / ".env",
        {"OPENAI_API_KEY": s["key"], "OPENAI_BASE_URL": BASE_URL, "OPENAI_MODEL": s["model"]},
        header="# U-M GPT Toolkit (OpenAI-compatible). Written by `revibe`; never commit this file.",
    )


def ensure_paper_copy(workdir: Path) -> None:
    """rubric/paper and app/paper are git-ignored copies of paper/; restore if missing.

    Only for revibe projects: in an idea project, paper/ is the LaTeX paper being written.
    """
    if workdir.parent.parent != REVIBES:
        return
    src = workdir.parent / "paper"
    if src.is_dir() and not (workdir / "paper").exists():
        shutil.copytree(src, workdir / "paper")


ANSI = re.compile(r"\x1b\[[0-9;]*m")
SESSION_ID = re.compile(r"session id:\s*([0-9a-f-]{36})")


def _codex_turn(workdir: Path, text: str, session: str | None) -> tuple[int, str | None]:
    """Run one non-interactive Codex turn, streaming its output. Returns (exit code, session id)."""
    cmd = ["codex", "exec", "--cd", str(workdir), "--skip-git-repo-check",
           "--dangerously-bypass-approvals-and-sandbox", "--color", "always"]
    cmd += ["resume", session, text] if session else [text]
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1)
    try:
        for line in proc.stdout:
            if line.startswith("Reading additional input from stdin"):
                continue
            sys.stdout.write(line)
            sys.stdout.flush()
            if not session and (m := SESSION_ID.search(ANSI.sub("", line))):
                session = m.group(1)
        return proc.wait(), session
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        say("\n(Stopped Codex.)")
        return 130, session


def run_codex(workdir: Path, text: str, interactive: bool = True) -> int:
    """Have Codex work in workdir, starting from text.

    Codex works until it finishes its turn, then exits. If interactive, we then
    ask whether you want to reply (to answer a question Codex asked, or to give
    it something it needs); your reply continues the same Codex session. An
    empty reply ends the step. With no starting text, we ask for a first message.

    The Codespace itself is the sandbox, so Codex may run commands with network
    access (needed for npm/pip installs) without asking for approval.
    """
    ensure_paper_copy(workdir)
    session, rc = None, 0
    while True:
        if not text.strip():
            if not interactive:
                return rc
            text = _ask_reply(first=session is None)
            if not text:
                return rc
        say(f"\nCodex is working in {workdir.relative_to(ROOT)}. This can take a while; "
            "press Ctrl-C to stop it.\n")
        rc, session = _codex_turn(workdir, text, session)
        text = ""
        if rc == 130 or (rc != 0 and session is None):
            return rc


def _ask_reply(first: bool) -> str:
    bar = "-" * 70
    if first:
        say(f"\n{bar}\nWhat should Codex do? Type a message and press Enter (empty to cancel).")
    else:
        say(f"\n{bar}\nCodex has finished its turn (its last message is just above).")
        say("If it asked you a question or needs something from you, type your reply and")
        say("press Enter to continue. If it is done, just press Enter to finish this step.")
    try:
        return input("> ").strip()
    except EOFError:
        return ""


def graded_files(d: Path) -> list[Path]:
    files = list((d / "rubric").glob("graded-*.md"))
    return sorted(files, key=lambda p: int(re.search(r"(\d+)", p.stem).group(1)))


# ----------------------------------------------------------------- commands


def cmd_keys(args: argparse.Namespace) -> None:
    current = settings()
    if os.environ.get("UMGPT_API_KEY") and not args.force:
        say("Your UMGPT_API_KEY comes from a Codespaces secret; using it.")
        configure_codex()
        return
    if current["key"]:
        say(f"A key is saved in .env (ending ...{current['key'][-4:]}). Enter a new one to replace it,")
        say("or press Return to keep it.")
    else:
        say("Paste your U-M GPT Toolkit API key (Codex for the Classroom key).")
        say("It is saved to .env in this Codespace, which git ignores.")
    key = getpass.getpass("API key (input hidden): ").strip()
    values = {}
    if key:
        values["UMGPT_API_KEY"] = key
    if args.model:
        values["UMGPT_MODEL"] = args.model
    if values:
        set_env_vars(ENV_FILE, values, header="# Local secrets for revibe. Ignored by git.")
    if configure_codex():
        say("If the Codex sidebar is open, run 'Developer: Reload Window' from the Command")
        say("Palette so it picks up the key.")
    for d in all_projects():
        if (d / "app").is_dir():
            write_app_env(d)


def cmd_check(args: argparse.Namespace) -> None:
    require_key()
    say("Asking the model to reply with OK ...")
    rc = subprocess.call(["codex", "exec", "--skip-git-repo-check", "--sandbox", "read-only",
                          "--cd", str(ROOT), "Reply with the single word OK and nothing else."])
    if rc == 0:
        say("\nCodex reached U-M GPT Toolkit.")
    else:
        die("Codex could not reach U-M GPT Toolkit. Check your key with `revibe keys`.")


def _name_from_pdf(pdf: Path) -> str:
    try:
        import pymupdf

        with pymupdf.open(pdf) as doc:
            title = (doc.metadata or {}).get("title") or ""
    except Exception:
        title = ""
    # "Spellburst: A Node-based Interface ..." -> "spellburst"
    base = title.split(":")[0] if ":" in title else pdf.stem
    slug = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")
    return slug[:40] or "paper"


def cmd_new(args: argparse.Namespace) -> None:
    from revibe.extract import extract

    pdf = Path(args.pdf).expanduser().resolve()
    if not pdf.exists():
        die(f"cannot find {args.pdf}. Upload the PDF into the papers/ folder first.")
    name = args.name or _name_from_pdf(pdf)
    name = re.sub(r"[^A-Za-z0-9_-]+", "-", name).strip("-")
    d = REVIBES / name
    if (IDEAS / name).exists():
        die(f"ideas/{name} already uses that name. Pick another --name.")
    if d.exists() and not args.force:
        die(f"revibes/{name} already exists. Pick another --name, or add --force to start over.")
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    shutil.copy2(pdf, d / "source.pdf")

    say(f"Extracting {pdf.name} into revibes/{name}/paper ...")
    files = extract(d / "source.pdf", d / "paper")
    say(f"  {len(files)} section files, {len(list((d / 'paper' / 'images').iterdir()))} images, "
        f"{len(list((d / 'paper' / 'pages').iterdir()))} page renders")

    # The rubric agent and the coding agent each get their own copy of the paper,
    # so the coding agent never sees the rubric during the unaided revibe.
    shutil.copytree(d / "paper", d / "rubric" / "paper")
    shutil.copytree(d / "paper", d / "app" / "paper")
    if settings()["key"]:
        write_app_env(d)

    system_name = args.system or name.replace("-", " ").title()
    save_meta(d, {"name": name, "system_name": system_name, "source": pdf.name, "log": ["new"]})
    snapshot(d, "extracted paper")
    say(f"\nCreated revibes/{name} (system name: {system_name}).")
    say("Skim the section files in paper/ to check the extraction, then run:")
    say(f"  revibe rubric {name}")


def cmd_rubric(args: argparse.Namespace) -> None:
    d = revibe_project(args.name)
    require_key()
    out = d / "rubric" / "interaction_validation.md"
    if out.exists() and not args.force:
        die(f"{out.relative_to(ROOT)} already exists. Add --force to regenerate it.")
    say("Generating the revibeability rubric (this takes a few minutes) ...")
    rc = run_codex(d / "rubric", prompt("rubric"), interactive=args.interactive)
    if not out.exists():
        die(f"Codex finished (exit {rc}) without writing {out.relative_to(ROOT)}. Try again.")
    n = len(re.findall(r"^\s*\**Grade:?\**", out.read_text(), re.M | re.I))
    say(f"\nRubric written to {out.relative_to(ROOT)} with {n} tests.")
    log_step(d, "rubric")
    say(f"Next: revibe build {d.name}")


def cmd_build(args: argparse.Namespace) -> None:
    d = revibe_project(args.name)
    require_key()
    write_app_env(d)
    rc = run_codex(d / "app", prompt("build", system_name=meta(d)["system_name"]))
    log_step(d, "unaided revibe (version 0)")
    say(f"\nCodex exited ({rc}). Follow app/README.md to launch the system.")
    say(f"If it fails to start, run `revibe debug {d.name}` and paste the errors.")
    say(f"Once it launches, run `revibe complete {d.name}`.")


def cmd_debug(args: argparse.Namespace) -> None:
    d = project(args.name)
    require_key()
    if args.errors:
        errors = Path(args.errors).read_text()
    else:
        say("Paste the error messages (from the terminal or the browser console),")
        say("then press Ctrl-D on an empty line:")
        errors = sys.stdin.read()
    if not errors.strip():
        die("no errors given.")
    write_app_env(d)
    run_codex(d / "app", prompt("debug", errors=errors.strip()))
    log_step(d, "debug")


def cmd_complete(args: argparse.Namespace) -> None:
    d = revibe_project(args.name)
    require_key()
    write_app_env(d)
    run_codex(d / "app", prompt("complete"))
    log_step(d, "feature check (version 1)")
    say(f"\nLaunch the system again, then grade it: revibe grade {d.name}")


def cmd_grade(args: argparse.Namespace) -> None:
    d = revibe_project(args.name)
    rubric = d / "rubric" / "interaction_validation.md"
    if not rubric.exists():
        die(f"no rubric yet. Run `revibe rubric {d.name}` first.")
    existing = graded_files(d)
    if existing and not args.new:
        target = existing[-1]
        say(f"Continuing {target.relative_to(ROOT)} (use --new to start the next round).")
    else:
        target = d / "rubric" / f"graded-{len(existing) + 1}.md"
        shutil.copy2(rubric, target)
        say(f"Created {target.relative_to(ROOT)} from the blank rubric.")
    say("\nFor every test: follow the steps in the running app, describe what you saw under")
    say("'Observed result', and write FULL, PARTIAL, or FAIL after **Grade:**.")
    say(f"When you are done: revibe score {d.name}")
    if shutil.which("code"):
        subprocess.call(["code", str(target)])


GRADE_LINE = re.compile(r"^\s*[-*>]*\s*\**\s*grade\s*\**\s*:\s*\**\s*(.*)$", re.I)
TEST_HEAD = re.compile(r"^#{2,6}\s+(.*\S)")


def parse_grades(path: Path) -> list[tuple[str, str]]:
    """Return [(test heading, 'full'|'partial'|'fail'|'')] for each Grade: line."""
    results, heading = [], "?"
    for line in path.read_text().splitlines():
        if (h := TEST_HEAD.match(line)):
            heading = re.sub(r"[*`]", "", h.group(1))
        elif (g := GRADE_LINE.match(line)) and heading != "?":
            v = re.sub(r"[*_`\[\]]", "", g.group(1)).strip().lower()
            if v.startswith(("full", "pass", "success")):
                grade = "full"
            elif v.startswith("partial"):
                grade = "partial"
            elif v.startswith("fail"):
                grade = "fail"
            else:
                grade = ""
            results.append((heading, grade))
    return results


def score(grades: list[tuple[str, str]]) -> dict:
    """Revibeability = (2|success| + 1|partial| + 0|failure|) / (2|all|)  (Adar et al., Sec. 3)."""
    c = {k: sum(1 for _, g in grades if g == k) for k in ("full", "partial", "fail", "")}
    graded = c["full"] + c["partial"] + c["fail"]
    total = len(grades)
    value = (2 * c["full"] + c["partial"]) / (2 * total) if total else 0.0
    return {"tests": total, "full": c["full"], "partial": c["partial"], "fail": c["fail"],
            "ungraded": c[""], "graded": graded, "revibeability": round(value, 3)}


def cmd_score(args: argparse.Namespace) -> None:
    d = revibe_project(args.name)
    files = graded_files(d)
    if not files:
        die(f"nothing graded yet. Run `revibe grade {d.name}`.")
    rows = []
    for f in files:
        grades = parse_grades(f)
        s = score(grades)
        rows.append((f, s))
        if f == files[-1] or args.all:
            say(f"\n{f.relative_to(ROOT)}")
            say(f"  tests {s['tests']}: {s['full']} full, {s['partial']} partial, "
                f"{s['fail']} fail, {s['ungraded']} not graded yet")
            say(f"  revibeability = {s['revibeability']:.3f}"
                + ("  (ungraded tests count as failures)" if s["ungraded"] else ""))
            if s["ungraded"]:
                missing = [h for h, g in grades if not g]
                say("  still to grade: " + ", ".join(missing[:8]) + (" ..." if len(missing) > 8 else ""))
    if len(rows) > 1:
        say("\nAll rounds: " + "  ".join(f"{f.stem}={s['revibeability']:.3f}" for f, s in rows))
    m = meta(d)
    m["scores"] = {f.stem: s for f, s in rows}
    save_meta(d, m)


def cmd_fix(args: argparse.Namespace) -> None:
    d = revibe_project(args.name)
    require_key()
    files = graded_files(d)
    if not files:
        die(f"nothing graded yet. Run `revibe grade {d.name}` first.")
    graded = files[-1]
    s = score(parse_grades(graded))
    if s["ungraded"] and not args.force:
        die(f"{graded.name} still has {s['ungraded']} ungraded tests. Finish grading or add --force.")
    fb = d / "app" / "feedback"
    fb.mkdir(exist_ok=True)
    target = fb / f"rubric-{graded.stem.split('-')[-1]}.md"
    shutil.copy2(graded, target)
    write_app_env(d)
    run_codex(d / "app", prompt("fix", rubric_path=str(target.relative_to(d / "app"))))
    n = int(graded.stem.split("-")[-1]) + 1
    log_step(d, f"aided revibe from {graded.stem} (version {n})")
    say(f"\nRelaunch the system and grade it again: revibe grade {d.name} --new")


def cmd_chat(args: argparse.Namespace) -> None:
    d = project(args.name)
    require_key()
    write_app_env(d)
    say("Free-form iteration: tell Codex what to change. This goes beyond the paper's")
    say("protocol, so scores after this point measure your guidance as well as the paper.")
    run_codex(d / "app", args.message or "")
    log_step(d, "free-form iteration" + (f": {args.message[:60]}" if args.message else ""))


def cmd_snapshot(args: argparse.Namespace) -> None:
    d = project(args.name)
    log_step(d, args.message or "manual snapshot")


def cmd_status(args: argparse.Namespace) -> None:
    s = settings()
    cfg = CODEX_HOME / "config.toml"
    toolkit = cfg.exists() and BASE_URL in cfg.read_text() and (CODEX_HOME / "auth.json").exists()
    say(f"API key: {'set (...' + s['key'][-4:] + ')' if s['key'] else 'missing: run `revibe keys`'}"
        f"   model: {s['model']}   codex: {'installed' if shutil.which('codex') else 'missing'}"
        f"   codex config: {'U-M GPT Toolkit' if toolkit else 'NOT set up (run `revibe keys`)'}")
    projects = all_projects()
    pdfs = sorted(PAPERS.glob("*.pdf")) if PAPERS.exists() else []
    if pdfs:
        say("\nPapers: " + ", ".join(p.name for p in pdfs))
    if not projects:
        say("\nNo projects yet. Upload a PDF to papers/ and run: revibe new papers/<file>.pdf")
        say("Or start from an idea: revibe idea NAME")
        return
    say("")
    for d in projects:
        m = meta(d)
        if is_idea(d):
            app = d / "app"
            has_app = app.is_dir() and any(p.name not in {".env"} for p in app.iterdir())
            rounds = sorted(p.parent for p in (d / "reviews").glob("round-*/meta-review.md"))
            if idea_is_blank(d):
                nxt = f"describe the idea in ideas/{d.name}/idea.md, then revibe make {d.name}"
            elif not has_app:
                nxt = f"revibe make {d.name}"
            elif not (d / "paper" / "main.tex").exists():
                nxt = f"launch and try the system (revibe chat {d.name} to change it), then revibe write {d.name}"
            elif not rounds or (m.get("log") or [""])[-1].startswith("revised after"):
                nxt = f"revibe review {d.name}"
            else:
                nxt = f"read {rounds[-1].relative_to(ROOT)}/, then revibe revise {d.name}"
            say(f"{d.name}  ({m.get('system_name')}, from an idea)")
            say(f"  last step: {(m.get('log') or ['?'])[-1]}")
            say(f"  next: {nxt}")
            continue
        app = d / "app"
        has_app = app.is_dir() and any(p.name not in {"paper", ".env", "feedback"} for p in app.iterdir())
        rubric = (d / "rubric" / "interaction_validation.md").exists()
        graded = graded_files(d)
        last = (m.get("log") or ["?"])[-1]
        sc = m.get("scores", {})
        scores = "  ".join(f"{k}={v['revibeability']:.2f}" for k, v in sc.items())
        if not rubric:
            nxt = f"revibe rubric {d.name}"
        elif not has_app:
            nxt = f"revibe build {d.name}"
        elif not graded:
            nxt = f"revibe complete {d.name}, then revibe grade {d.name}"
        else:
            nxt = f"revibe score {d.name} / revibe fix {d.name}"
        say(f"{d.name}  ({m.get('system_name')})")
        say(f"  last step: {last}" + (f"   scores: {scores}" if scores else ""))
        say(f"  next: {nxt}")


# ------------------------------------------------- idea -> system -> CHI paper

IDEA_TEMPLATE = """\
# {system_name}

<!-- Describe the system you want Codex to build. Codex reads only this file,
     so say everything it needs. Delete these comments when you are done. -->

## The idea

<!-- One paragraph: what the system does, and the problem it addresses. -->

## Who it is for

<!-- The intended users and the situation they are in. -->

## Key interactions

<!-- Numbered list: what a user does, and what the system does in response. -->

1.

## The research question

<!-- What would we learn by building this? What claim do you hope a CHI paper
     about it could make? -->
"""


def idea_is_blank(d: Path) -> bool:
    text = (d / "idea.md").read_text() if (d / "idea.md").exists() else ""
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    body = re.sub(r"^#.*$|^\s*\d+\.\s*$", "", body, flags=re.M)
    return len(body.split()) < 15


def cmd_idea(args: argparse.Namespace) -> None:
    name = re.sub(r"[^A-Za-z0-9_-]+", "-", args.name).strip("-")
    if not name:
        die("give the project a short name, e.g. `revibe idea sketchnotes`.")
    d = IDEAS / name
    if (REVIBES / name).exists():
        die(f"revibes/{name} already uses that name. Pick another one.")
    if d.exists() and not args.force:
        die(f"ideas/{name} already exists. Edit ideas/{name}/idea.md, or add --force to start over.")
    if d.exists():
        shutil.rmtree(d)
    (d / "app").mkdir(parents=True)
    system_name = args.system or name.replace("-", " ").title()
    if args.file:
        text = Path(args.file).expanduser().read_text()
    elif args.text:
        text = f"# {system_name}\n\n{args.text.strip()}\n"
    else:
        text = IDEA_TEMPLATE.format(system_name=system_name)
    (d / "idea.md").write_text(text)
    if settings()["key"]:
        write_app_env(d)
    save_meta(d, {"name": name, "kind": "idea", "system_name": system_name, "log": ["idea"]})
    snapshot(d, "idea")
    say(f"Created ideas/{name}.")
    if idea_is_blank(d):
        say(f"Describe your idea in ideas/{name}/idea.md, then run: revibe make {name}")
        if shutil.which("code"):
            subprocess.call(["code", str(d / "idea.md")])
    else:
        say(f"Check ideas/{name}/idea.md, then run: revibe make {name}")


def cmd_make(args: argparse.Namespace) -> None:
    d = idea_project(args.name)
    if idea_is_blank(d):
        die(f"ideas/{d.name}/idea.md is still mostly empty. Describe the idea first.")
    require_key()
    write_app_env(d)
    rc = run_codex(d / "app", prompt("make"))
    log_step(d, "built from idea (version 0)")
    say(f"\nCodex exited ({rc}). Follow app/README.md to launch the system.")
    say(f"If it fails to start, run `revibe debug {d.name}` and paste the errors.")
    say(f"To change it in your own words: revibe chat {d.name}")
    say(f"When the system does what the idea describes: revibe write {d.name}")


def _latex_engine() -> list[str] | None:
    if shutil.which("latexmk") and shutil.which("kpsewhich"):
        r = subprocess.run(["kpsewhich", "acmart.cls"], capture_output=True, text=True)
        if r.stdout.strip():
            return ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
    if shutil.which("tectonic"):
        return ["tectonic", "--keep-logs", "main.tex"]
    return None


def compile_paper(paper: Path) -> bool:
    """Build paper/main.pdf. Prints the end of the log on failure."""
    if not (paper / "main.tex").exists():
        say(f"No {paper.relative_to(ROOT)}/main.tex to compile.")
        return False
    cmd = _latex_engine()
    if not cmd:
        say("No LaTeX found. The Codespace installs Tectonic when it is created; to install it")
        say("now, run: bash .devcontainer/install-tectonic.sh")
        return False
    say(f"Compiling {paper.relative_to(ROOT)}/main.tex with {cmd[0]} ...")
    r = subprocess.run(cmd, cwd=paper, capture_output=True, text=True)
    if r.returncode != 0 or not (paper / "main.pdf").exists():
        out = (r.stdout + r.stderr).splitlines()
        errors = [l for l in out if l.startswith("!") or "error" in l.lower()]
        say("\n".join((errors or out)[-25:]))
        say(f"\nLaTeX failed. The full log is {paper.relative_to(ROOT)}/main.log.")
        return False
    tex = (paper / "main.tex").read_text()
    bib = (paper / "references.bib").read_text() if (paper / "references.bib").exists() else ""
    holes = len(re.findall(r"\\(?:fig)?placeholder\b", tex)) - len(re.findall(r"\\newcommand\{\\(?:fig)?placeholder\}", tex))
    verify = len(re.findall(r"VERIFY:", bib))
    say(f"Built {paper.relative_to(ROOT)}/main.pdf.")
    if holes:
        say(f"  {holes} placeholder(s) mark evidence or figures that do not exist yet.")
    if verify:
        say(f"  {verify} reference(s) are marked VERIFY: check them before trusting the bibliography.")
    return True


def cmd_pdf(args: argparse.Namespace) -> None:
    d = idea_project(args.name)
    if not compile_paper(d / "paper"):
        sys.exit(1)


def cmd_write(args: argparse.Namespace) -> None:
    d = idea_project(args.name)
    app = d / "app"
    if not app.is_dir() or not any(p.name not in {".env"} for p in app.iterdir()):
        die(f"there is no system yet. Run `revibe make {d.name}` first.")
    paper = d / "paper"
    written = any(step == "wrote paper" for step in meta(d).get("log", []))
    if written and (paper / "main.tex").exists() and not args.force:
        die(f"ideas/{d.name}/paper already has a paper. To respond to reviews, use "
            f"`revibe revise {d.name}`; to start the paper over, add --force.")
    s = require_key()
    if paper.exists():
        shutil.rmtree(paper)
    shutil.copytree(TEMPLATE, paper)
    notes = ""
    if args.notes:
        shutil.copy2(Path(args.notes).expanduser(), paper / "NOTES.md")
        notes = ("* NOTES.md: notes from the authors (for example, what they observed\n"
                 "  using the system). Treat them as true, but they are not study data.\n")
    run_codex(paper, prompt("write", project=d.name, model=s["model"], notes=notes,
                            skills_dir=str(SKILLS)))
    compile_paper(paper)
    log_step(d, "wrote paper")
    say(f"\nRead ideas/{d.name}/paper/main.pdf. Then get simulated reviews: revibe review {d.name}")


ROLES = [
    ("R1", "You are an external reviewer who is an expert in the paper's "
           "specific area: the kind of system or phenomenon it studies, and "
           "the closest prior work."),
    ("R2", "You are an external reviewer who is an expert in the methods the "
           "paper uses, or should use, to support its claims."),
    ("R3", "You are an external reviewer from an adjacent area of HCI. You "
           "judge whether the contribution is clear and significant to CHI's "
           "broad audience, not only to specialists."),
    ("R4", "You are an external reviewer who knows the paper's application "
           "domain and its users first-hand, rather than its technology."),
]

REC_LINE = re.compile(r"^\W*recommendation\W*:\W*(.+?)\s*$", re.I | re.M)
EXP_LINE = re.compile(r"^\W*expertise\W*:\W*([1-4])", re.I | re.M)
OUTCOME_LINE = re.compile(r"^\W*first-round outcome\W*:\W*(.+?)\W*$", re.I | re.M)


def rec_code(text: str) -> str | None:
    """The CHI 2027 recommendation code (A, ARR, RR, RRX, X) on a review's Recommendation line."""
    m = REC_LINE.search(text)
    c = re.match(r"\W*(ARR|RRX|RR|A|X)\b", m.group(1)) if m else None
    return c.group(1) if c else None


def first_round_outcome(external: list[str | None], ac: str | None) -> str:
    """CHI 2027: three reviews of ARR or better -> minor; a majority of A/ARR -> major; else reject."""
    positive = sum(c in ("A", "ARR") for c in external)
    if ac == "X":
        return "Reject (the AC recommends X)"
    if positive >= 3:
        return "Minor revisions"
    if external and positive > len(external) / 2:
        return "Major revisions required"
    return "Reject (no majority of A/ARR external reviews)"


def _codex_background(workdir: Path, text: str, log: Path) -> subprocess.Popen:
    cmd = ["codex", "exec", "--cd", str(workdir), "--skip-git-repo-check",
           "--dangerously-bypass-approvals-and-sandbox", "--color", "never", text]
    with open(log, "w") as f:
        return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)


def _wait_all(procs: dict[str, subprocess.Popen]) -> None:
    import time

    done: set[str] = set()
    try:
        while len(done) < len(procs):
            time.sleep(5)
            for k, p in procs.items():
                if k not in done and p.poll() is not None:
                    done.add(k)
                    say(f"  {k} finished ({len(done)} of {len(procs)}).")
    except KeyboardInterrupt:
        for p in procs.values():
            p.terminate()
        die("stopped the reviewers.")


def _review_target(target: str) -> tuple[Path, Path, Path | None]:
    """Resolve TARGET to (pdf to review, folder for review rounds, project or None)."""
    if target.lower().endswith(".pdf") or Path(target).is_file():
        pdf = Path(target).expanduser().resolve()
        if not pdf.exists():
            die(f"cannot find {target}.")
        return pdf, REVIEWS / _name_from_pdf(pdf), None
    d = project(target)
    if is_idea(d):
        pdf = d / "paper" / "main.pdf"
        if not pdf.exists():
            die(f"ideas/{d.name}/paper/main.pdf does not exist yet. Run `revibe write {d.name}` "
                f"or `revibe pdf {d.name}`.")
        return pdf, d / "reviews", d
    return d / "source.pdf", d / "reviews", d


def cmd_review(args: argparse.Namespace) -> None:
    from revibe.extract import extract

    pdf, out_root, d = _review_target(args.target)
    require_key()
    n = max(1, min(args.reviewers, len(ROLES)))
    rounds = sorted(int(m.group(1)) for p in out_root.glob("round-*")
                    if (m := re.fullmatch(r"round-(\d+)", p.name)))
    rnd = out_root / f"round-{(rounds[-1] if rounds else 0) + 1}"
    work = rnd / ".work"
    work.mkdir(parents=True)
    shutil.copy2(pdf, rnd / "submission.pdf")
    say(f"Extracting {pdf.name} for the reviewers ...")
    try:
        extract(pdf, work / "paper")
    except Exception:
        shutil.rmtree(rnd)
        raise

    # Each reviewer works alone, in its own folder with its own copy of the paper,
    # so no reviewer sees another's review (as at CHI before the AC-led discussion).
    say(f"Starting {n} reviewers in parallel. This takes several minutes; logs are in "
        f"{work.relative_to(ROOT)}/.")
    procs = {}
    for i, (role, persona) in enumerate(ROLES[:n], start=1):
        wd = work / f"reviewer-{i}"
        shutil.copytree(work / "paper", wd / "paper")
        text = prompt("review", role=role, persona=persona, skills_dir=str(SKILLS))
        procs[f"Reviewer {i} ({role})"] = _codex_background(wd, text, wd / "codex.log")
    _wait_all(procs)

    reviews = []
    for i, (role, _) in enumerate(ROLES[:n], start=1):
        src = work / f"reviewer-{i}" / "review.md"
        if src.exists():
            dst = rnd / f"reviewer-{i}-{role}.md"
            shutil.copy2(src, dst)
            reviews.append(dst)
        else:
            log = src.parent / "codex.log"
            tail = log.read_text().splitlines()[-8:] if log.exists() else []
            say(f"  Reviewer {i} ({role}) wrote no review. End of its log ({log.relative_to(ROOT)}):")
            say("\n".join("    " + l for l in tail))
    if not reviews:
        shutil.rmtree(rnd)
        die("no reviews were written, so this round was discarded. See the reviewer logs above.")

    say("\nThe AC is reading the paper and the reviews to write the meta-review ...")
    wd = work / "meta"
    shutil.copytree(work / "paper", wd / "paper")
    (wd / "reviews").mkdir()
    for r in reviews:
        shutil.copy2(r, wd / "reviews" / r.name)
    _codex_turn(wd, prompt("meta", skills_dir=str(SKILLS)), None)
    if (wd / "meta-review.md").exists():
        shutil.copy2(wd / "meta-review.md", rnd / "meta-review.md")
    else:
        say("The AC wrote no meta-review; see the output above.")

    meta_file = rnd / "meta-review.md"
    rows, ext_codes = [], []
    for f in reviews + ([meta_file] if meta_file.exists() else []):
        text = f.read_text()
        code = rec_code(text)
        exp = EXP_LINE.search(text)
        if f != meta_file:
            ext_codes.append(code)
        rows.append(f"| {f.stem} | {code or '?'} | {exp.group(1) if exp and f != meta_file else ''} |")
    ac_code = rec_code(meta_file.read_text()) if meta_file.exists() else None
    out = OUTCOME_LINE.search(meta_file.read_text()) if meta_file.exists() else None
    summary = ("| Review | Recommendation | Expertise (1-4) |\n|---|---|---|\n" + "\n".join(rows) + "\n\n"
               f"By CHI 2027's rule, these recommendations give: **{first_round_outcome(ext_codes, ac_code)}**.\n")
    if out:
        summary += f"The AC's meta-review says: **{out.group(1)}**.\n"
    (rnd / "summary.md").write_text(f"# Simulated CHI 2027 reviews: {pdf.name}\n\n" + summary)
    say(f"\nReviews are in {rnd.relative_to(ROOT)}/:\n\n{summary}")
    say("These are simulated reviews written by a language model. Read them critically:")
    say("which points could only have been written about this paper?")
    if d is not None:
        log_step(d, f"simulated reviews ({rnd.name})")
        if is_idea(d):
            say(f"To revise the paper in response: revibe revise {d.name}")
    else:
        snapshot(out_root, f"simulated reviews ({rnd.name})")


def cmd_revise(args: argparse.Namespace) -> None:
    d = idea_project(args.name)
    rounds = sorted((d / "reviews").glob("round-*"), key=lambda p: int(p.name.split("-")[1]))
    if args.round:
        rounds = [p for p in rounds if p.name == f"round-{args.round}"]
    if not rounds:
        die(f"no reviews yet. Run `revibe review {d.name}` first.")
    rnd = rounds[-1]
    if not (rnd / "meta-review.md").exists():
        die(f"{rnd.relative_to(ROOT)} has no meta-review.md.")
    require_key()
    paper = d / "paper"
    run_codex(paper, prompt("revise", project=d.name, skills_dir=str(SKILLS),
                            reviews_dir=os.path.relpath(rnd, paper)))
    compile_paper(paper)
    log_step(d, f"revised after {rnd.name}")
    say(f"\nSee paper/RESPONSE.md for what changed. Review the revision: revibe review {d.name}")


# ----------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="revibe", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("keys", help="enter or change your U-M GPT Toolkit API key")
    p.add_argument("--model", help=f"model name (default {DEFAULT_MODEL})")
    p.add_argument("--force", action="store_true", help="save a key even if a Codespaces secret is set")
    p.set_defaults(fn=cmd_keys)

    sub.add_parser("configure", help="(re)write the Codex config from your key").set_defaults(
        fn=lambda a: configure_codex(quiet=a.quiet))
    sub.choices["configure"].add_argument("--quiet", action="store_true")

    sub.add_parser("check", help="test that Codex can reach U-M GPT Toolkit").set_defaults(fn=cmd_check)
    sub.add_parser("status", help="list projects and what to do next").set_defaults(fn=cmd_status)

    p = sub.add_parser("new", help="(1) start a project from a paper PDF")
    p.add_argument("pdf")
    p.add_argument("--name", help="short folder name, e.g. spellburst")
    p.add_argument("--system", help="system name used in the build prompt, e.g. Spellburst")
    p.add_argument("--force", action="store_true", help="replace an existing project")
    p.set_defaults(fn=cmd_new)

    p = sub.add_parser("rubric", help="(2) generate the revibeability rubric")
    p.add_argument("name")
    p.add_argument("--force", action="store_true", help="regenerate an existing rubric")
    p.add_argument("--interactive", action="store_true", help="let you reply to Codex after it finishes")
    p.set_defaults(fn=cmd_rubric)

    for name, fn, hlp in [("build", cmd_build, "(3) unaided revibe: build the system from the paper"),
                          ("complete", cmd_complete, "(5) feature check: add missing features")]:
        p = sub.add_parser(name, help=hlp)
        p.add_argument("name")
        p.set_defaults(fn=fn)

    p = sub.add_parser("debug", help="(4) give Codex the errors that stop the app from launching")
    p.add_argument("name")
    p.add_argument("--errors", help="read the errors from this file instead of pasting them")
    p.set_defaults(fn=cmd_debug)

    p = sub.add_parser("grade", help="(6) open a copy of the rubric to grade by hand")
    p.add_argument("name")
    p.add_argument("--new", action="store_true", help="start the next grading round")
    p.set_defaults(fn=cmd_grade)

    p = sub.add_parser("score", help="compute revibeability from the graded rubric(s)")
    p.add_argument("name")
    p.add_argument("--all", action="store_true", help="show details for every round")
    p.set_defaults(fn=cmd_score)

    p = sub.add_parser("fix", help="(7) aided revibe: fix what the graded rubric reports")
    p.add_argument("name")
    p.add_argument("--force", action="store_true", help="run even if some tests are ungraded")
    p.set_defaults(fn=cmd_fix)

    p = sub.add_parser("chat", help="open Codex in the app folder to iterate in your own words")
    p.add_argument("name")
    p.add_argument("message", nargs="?", help="optional first message")
    p.set_defaults(fn=cmd_chat)

    p = sub.add_parser("snapshot", help="commit the project folder now (e.g., after edits in the Codex sidebar)")
    p.add_argument("name")
    p.add_argument("message", nargs="?")
    p.set_defaults(fn=cmd_snapshot)

    p = sub.add_parser("idea", help="(idea 1) start a project from your own idea")
    p.add_argument("name", help="short folder name, e.g. sketchnotes")
    p.add_argument("text", nargs="?", help="the idea in a sentence or paragraph (or edit idea.md)")
    p.add_argument("--file", help="read the idea from this markdown file")
    p.add_argument("--system", help="the system's name, e.g. SketchNotes")
    p.add_argument("--force", action="store_true", help="replace an existing idea project")
    p.set_defaults(fn=cmd_idea)

    p = sub.add_parser("make", help="(idea 2) Codex builds the system described in idea.md")
    p.add_argument("name")
    p.set_defaults(fn=cmd_make)

    p = sub.add_parser("write", help="(idea 3) Codex writes a CHI 2027 paper about the system")
    p.add_argument("name")
    p.add_argument("--notes", help="a markdown file of your own observations for the paper")
    p.add_argument("--force", action="store_true", help="discard the current paper and start over")
    p.set_defaults(fn=cmd_write)

    p = sub.add_parser("pdf", help="compile the idea project's paper/main.tex")
    p.add_argument("name")
    p.set_defaults(fn=cmd_pdf)

    p = sub.add_parser("review", help="(idea 4) simulated CHI 2027 reviews and an AC meta-review")
    p.add_argument("target", help="an idea project, a revibe project, or a PDF")
    p.add_argument("--reviewers", type=int, default=3,
                   help=f"number of external reviewers (1-{len(ROLES)}; CHI 2027 uses 3)")
    p.set_defaults(fn=cmd_review)

    p = sub.add_parser("revise", help="(idea 5) Codex revises the paper in response to the reviews")
    p.add_argument("name")
    p.add_argument("--round", type=int, help="respond to this review round (default: the latest)")
    p.set_defaults(fn=cmd_revise)

    sub.add_parser("help", help="show this help").set_defaults(fn=lambda a: ap.print_help())

    args = ap.parse_args(argv)
    REVIBES.mkdir(exist_ok=True)
    IDEAS.mkdir(exist_ok=True)
    if not getattr(args, "fn", None):
        ap.print_help()
        say("")
        cmd_status(args)
        return
    args.fn(args)


if __name__ == "__main__":
    main()
