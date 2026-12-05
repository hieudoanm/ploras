#!/usr/bin/env python3
"""Convert an executed paper notebook into a landing blog post.

Keeps the FULL manuscript: every markdown cell verbatim, every code cell
as a fenced ```python block, stdout streams as ```text blocks, and each
embedded PNG output extracted to ``public/blog/<slug>/figure-N.png`` with
a markdown image reference in place.

The first cell (title/author block) is skipped — the post's frontmatter
supplies the title. If the output file already exists, its frontmatter is
preserved; otherwise minimal frontmatter is generated.

Usage:
    uv run scripts/ipynb-to-post.py \
        --notebook ../../pipelines/python/arc/notebooks/paper.ipynb \
        --output posts/arc-lesion-geometry.md \
        --slug arc-lesion-geometry
"""

import argparse
import base64
import json
import re
import sys
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\r?\n([\s\S]*?)\r?\n---\r?\n?")


def join_source(cell: dict) -> str:
    src = cell.get("source", "")
    return "".join(src) if isinstance(src, list) else src


def extract_frontmatter(text: str) -> tuple[str, str]:
    """Return (frontmatter_block, body) — block includes the --- fences."""
    m = FRONTMATTER.match(text)
    if not m:
        return "", text
    return text[: m.end()], text[m.end() :]


def default_frontmatter(title: str, slug: str) -> str:
    return (
        "---\n"
        f'title: "{title}"\n'
        'description: ""\n'
        "date: 1970-01-01\n"
        "order: 999\n"
        "tags: []\n"
        "---\n\n"
    )


def cell_title(cell: dict) -> str:
    src = join_source(cell)
    m = re.search(r"^#\s+(.+)$", src, re.M)
    return m.group(1).strip() if m else "Untitled"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--notebook", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--slug", required=True)
    ap.add_argument(
        "--figures-dir",
        type=Path,
        default=None,
        help="Defaults to public/blog/<slug>/ relative to the landing package",
    )
    args = ap.parse_args()

    landing = Path(__file__).resolve().parent.parent
    figures_dir = args.figures_dir or landing / "public" / "blog" / args.slug

    nb = json.loads(args.notebook.read_text())
    cells = nb["cells"]

    # Reuse existing frontmatter (title/description/date/order/tags) when present.
    existing_fm = ""
    if args.output.exists():
        existing_fm, _ = extract_frontmatter(args.output.read_text())
    if not existing_fm:
        existing_fm = default_frontmatter(cell_title(cells[0]), args.slug)

    out: list[str] = []
    fig_n = 0
    figures_dir.mkdir(parents=True, exist_ok=True)

    for idx, cell in enumerate(cells):
        if idx == 0:
            continue  # title/author block — frontmatter covers it
        src = join_source(cell).rstrip("\n")

        if cell["cell_type"] == "markdown":
            if src:
                out.append(src)
            continue

        if cell["cell_type"] != "code":
            continue

        if src:
            out.append(f"```python\n{src}\n```")

        for output in cell.get("outputs", []):
            data = output.get("data", {})
            if "image/png" in data:
                fig_n += 1
                payload = data["image/png"]
                b64 = "".join(payload) if isinstance(payload, list) else payload
                (figures_dir / f"figure-{fig_n}.png").write_bytes(
                    base64.b64decode(b64)
                )
                out.append(
                    f"![Figure {fig_n}](/blog/{args.slug}/figure-{fig_n}.png)"
                )
            elif output.get("output_type") == "stream" and output.get("text"):
                text = "".join(output["text"]).rstrip("\n")
                if text.strip():
                    out.append(f"```text\n{text}\n```")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(existing_fm + "\n".join(out).rstrip() + "\n")
    print(
        f"{args.notebook.name} -> {args.output} "
        f"({fig_n} figures, {len(out)} blocks)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
