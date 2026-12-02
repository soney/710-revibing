"""Step 1 of the revibe pipeline: turn a paper PDF into section markdown + images.

Follows Adar et al. (UIST '26), Section 4.1: the paper is split into one markdown
file per section (named after the section header) plus the images it contains,
so the coding agent can read just the sections that describe the system.
Unlike the original script we also render every page to a PNG, because many
design details only show up in figures and screenshots.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pymupdf
import pymupdf4llm

HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
# Top-level section headings: "1 Introduction", "A Appendix", or well-known names.
NUMBERED = re.compile(r"^(\d{1,2}|[A-Z])\.?\s+[A-Z]")
NAMED = {
    "abstract", "introduction", "related work", "background", "method", "methods",
    "system", "design", "implementation", "evaluation", "results", "discussion",
    "limitations", "future work", "conclusion", "conclusions", "acknowledgments",
    "acknowledgements", "references", "appendix", "appendices", "ccs concepts", "keywords",
}


def _slug(text: str, maxlen: int = 60) -> str:
    text = re.sub(r"[*_`]", "", text)
    text = re.sub(r"^\d+(\.\d+)*\s*", "", text)  # drop "4.2 " numbering
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return (text or "Section")[:maxlen]


def _plain(text: str) -> str:
    return re.sub(r"[*_`]", "", text).strip()


def _is_section(title: str) -> bool:
    t = _plain(title)
    return bool(NUMBERED.match(t)) or t.lower() in NAMED


def _split_sections(markdown: str) -> list[tuple[str, str]]:
    """Split before each top-level section heading. Returns [(title, body), ...].

    Subsections (4.1, A.2, ...) stay inside their parent section's file. If the
    paper has no recognizable section headings, split on the most common
    heading level instead.
    """
    lines = markdown.splitlines()
    heads = [(i, m) for i, l in enumerate(lines) if (m := HEADING.match(l))]
    starts = {i for i, m in heads if _is_section(m.group(2))}
    if len(starts) < 3 and heads:
        levels = [len(m.group(1)) for _, m in heads]
        common = max(set(levels), key=levels.count)
        starts = {i for i, m in heads if len(m.group(1)) == common}

    sections: list[tuple[str, list[str]]] = [("Front_Matter", [])]
    for i, line in enumerate(lines):
        if i in starts:
            sections.append((HEADING.match(line).group(2), [line]))
        else:
            sections[-1][1].append(line)
    return [(t, "\n".join(b).strip() + "\n") for t, b in sections if "\n".join(b).strip()]


def extract(pdf: Path, out_dir: Path, dpi: int = 110) -> list[Path]:
    """Write <out_dir>/NN-Section.md, <out_dir>/images/*, <out_dir>/pages/page-NN.png."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    img_dir = out_dir / "images"
    page_dir = out_dir / "pages"
    img_dir.mkdir(parents=True)
    page_dir.mkdir()

    md = pymupdf4llm.to_markdown(
        str(pdf),
        write_images=True,
        image_path=str(img_dir),
        image_format="png",
        dpi=150,
        use_ocr=False,  # OCR of screenshots mostly adds noise
        show_progress=False,
    )
    # Make image links relative to the markdown files.
    md = re.sub(r"(!\[[^\]]*\]\()[^)]*?([^/()]+\.png\))", r"\1images/\2", md)

    written: list[Path] = []
    sections = _split_sections(md)
    if len(sections) <= 1:  # no headings detected: fall back to one file
        sections = [("Paper", md)]
    for i, (title, body) in enumerate(sections):
        path = out_dir / f"{i:02d}-{_slug(title)}.md"
        path.write_text(body, encoding="utf-8")
        written.append(path)

    with pymupdf.open(pdf) as doc:
        for n, page in enumerate(doc, start=1):
            page.get_pixmap(dpi=dpi).save(page_dir / f"page-{n:02d}.png")

    (out_dir / "INDEX.md").write_text(
        "# Paper contents\n\n"
        "Sections (in order):\n\n"
        + "".join(f"- [{p.name}]({p.name})\n" for p in written)
        + "\nFigures and screenshots extracted from the PDF are in `images/`.\n"
        "A rendering of every page is in `pages/` (useful for reading figures in context).\n",
        encoding="utf-8",
    )
    return written


if __name__ == "__main__":
    import sys

    for p in extract(Path(sys.argv[1]), Path(sys.argv[2])):
        print(p)
