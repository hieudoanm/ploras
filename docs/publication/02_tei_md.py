"""Convert GROBID TEI XML in ``02-tei/`` to Markdown in ``03-md/``.

Usage:
    uv run 02_tei_md.py
"""

from __future__ import annotations

import csv
import re
import sys
import time
from pathlib import Path

from lxml import etree

NS = {"tei": "http://www.tei-c.org/ns/1.0"}

TEI_DIR = Path(__file__).with_name("02-tei")
MD_DIR = Path(__file__).with_name("03-md")
PUBLICATIONS_CSV = Path(__file__).with_name("00-publications") / "publications.csv"

META_FIELDS = ("authors", "year", "title", "journal", "issue", "pages", "doi", "doi_link")


def log(message):
    print(message, flush=True)


def normalize(text: str) -> str:
    """Normalise a title for matching (case- and punctuation-insensitive)."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def yaml_string(value: str) -> str:
    """Quote a value for safe inclusion in YAML frontmatter."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def frontmatter(meta: dict) -> str:
    """Build a YAML frontmatter block from publication metadata."""
    lines = ["---"]
    for field in META_FIELDS:
        value = (meta.get(field) or "").strip()
        if field == "year" and value.isdigit():
            lines.append(f"{field}: {value}")
        else:
            lines.append(f"{field}: {yaml_string(value)}")
    lines.append("---")
    return "\n".join(lines)


def load_metadata() -> dict:
    """Load publication metadata keyed by normalised title."""
    if not PUBLICATIONS_CSV.exists():
        return {}
    with PUBLICATIONS_CSV.open(newline="", encoding="utf-8") as handle:
        return {normalize(row["title"]): row for row in csv.DictReader(handle)}


def metadata_for(metadata: dict, tei_path: Path) -> dict | None:
    """Find the publication row matching a TEI file by its filename."""
    return metadata.get(normalize(tei_path.name.removesuffix(".tei.xml")))


def text_content(element: etree._Element) -> str:
    """Extract text while normalising whitespace."""
    return re.sub(r"\s+", " ", "".join(element.itertext())).strip()


def inline(element: etree._Element) -> str:
    """Convert inline TEI elements into Markdown."""
    parts = [element.text or ""]

    for child in element:
        tag = etree.QName(child).localname
        content = inline(child)

        if tag == "hi":
            rend = (child.get("rend") or "").lower()
            if "italic" in rend:
                content = f"*{content}*"
            elif "bold" in rend:
                content = f"**{content}**"
        elif tag == "ref":
            target = child.get("target", "")
            if target.startswith(("https://", "http://")) and content:
                content = f"[{content}]({target})"
        elif tag == "lb":
            content = "  \n"

        parts.append(content)
        parts.append(child.tail or "")

    return re.sub(r"[ \t]+", " ", "".join(parts)).strip()


def render_list(element: etree._Element, depth: int = 0) -> str:
    lines = []

    for item in element.xpath("./tei:item", namespaces=NS):
        paragraphs = item.xpath("./tei:p", namespaces=NS)
        content = " ".join(inline(p) for p in paragraphs)

        if not content:
            content = inline(item)

        lines.append(f'{"  " * depth}- {content}')

        for nested in item.xpath("./tei:list", namespaces=NS):
            lines.append(render_list(nested, depth + 1))

    return "\n".join(lines)


def render_table(element: etree._Element) -> str:
    """Render simple TEI tables as Markdown tables."""
    rows = []

    for row in element.xpath(".//tei:row", namespaces=NS):
        cells = row.xpath("./tei:cell", namespaces=NS)
        rows.append([inline(cell).replace("|", r"\|") for cell in cells])

    if not rows:
        return text_content(element)

    width = max(map(len, rows))
    rows = [row + [""] * (width - len(row)) for row in rows]

    output = ["| " + " | ".join(rows[0]) + " |"]
    output.append("| " + " | ".join(["---"] * width) + " |")
    output.extend("| " + " | ".join(row) + " |" for row in rows[1:])
    return "\n".join(output)


def render(element: etree._Element, depth: int = 2) -> str:
    """Render supported TEI block elements."""
    tag = etree.QName(element).localname

    if tag == "head":
        heading = inline(element)
        return f'{"#" * min(depth, 6)} {heading}'

    if tag == "p":
        return inline(element)

    if tag == "list":
        return render_list(element)

    if tag == "table":
        return render_table(element)

    if tag == "formula":
        return f"$$\n{text_content(element)}\n$$"

    if tag == "figure":
        label = " ".join(element.xpath("./tei:label//text()", namespaces=NS))
        caption = " ".join(
            element.xpath("./tei:figDesc//text() | ./tei:head//text()", namespaces=NS)
        )
        graphic = element.xpath(".//tei:graphic/@url", namespaces=NS)
        description = " ".join(x for x in [label, caption] if x)

        if graphic:
            return f"![{description}]({graphic[0]})"
        return f"> {description}" if description else ""

    if tag == "div":
        return render_children(element, depth + 1)

    return ""


def render_children(element: etree._Element, depth: int = 2) -> str:
    blocks = []

    for child in element:
        tag = etree.QName(child).localname

        if tag in {"head", "p", "div", "list", "table", "formula", "figure"}:
            result = render(child, depth)
            if result:
                blocks.append(result)

    return "\n\n".join(blocks)


def first_element(root: etree._Element, xpath: str):
    results = root.xpath(xpath, namespaces=NS)
    return results[0] if results else None


def convert(input_path: Path, meta: dict | None = None) -> str:
    parser = etree.XMLParser(resolve_entities=False, no_network=True, recover=False)
    root = etree.parse(str(input_path), parser).getroot()

    title_node = first_element(
        root,
        "/tei:TEI/tei:teiHeader/tei:fileDesc/tei:titleStmt/tei:title",
    )
    title = inline(title_node) if title_node is not None else input_path.stem

    author_nodes = root.xpath(
        "/tei:TEI/tei:teiHeader/tei:fileDesc/tei:sourceDesc//tei:biblStruct[1]/"
        "tei:analytic/tei:author",
        namespaces=NS,
    )

    authors = []
    for author in author_nodes:
        name = " ".join(
            author.xpath(
                ".//tei:forename//text() | .//tei:surname//text()", namespaces=NS
            )
        )
        name = re.sub(r"\s+", " ", name).strip()
        if name:
            authors.append(name)

    abstract_node = first_element(root, "//tei:profileDesc/tei:abstract")
    body_node = first_element(root, "//tei:text/tei:body")

    sections = []

    if meta:
        sections.append(frontmatter(meta))

    sections.append(f"# {title}")

    if authors:
        sections.append("**Authors:** " + ", ".join(authors))

    if abstract_node is not None:
        abstract = render_children(abstract_node, 2)
        if abstract:
            sections.extend(["## Abstract", abstract])

    if body_node is not None:
        body = render_children(body_node, 2)
        if body:
            sections.extend(["## Article", body])

    references = []

    for ref in root.xpath(
        "//tei:listBibl/tei:biblStruct | //tei:listBibl/tei:bibl", namespaces=NS
    ):
        reference = text_content(ref)
        if reference:
            references.append(f"- {reference}")

    if references:
        sections.extend(["## References", "\n".join(references)])

    return "\n\n".join(sections).strip() + "\n"


def md_path(tei_path: Path) -> Path:
    return MD_DIR / f"{tei_path.name.removesuffix('.tei.xml')}.md"


def tei_files():
    if not TEI_DIR.is_dir():
        return []
    return sorted(TEI_DIR.glob("*.tei.xml"))


def main():
    MD_DIR.mkdir(parents=True, exist_ok=True)
    log(f"Input TEI: {TEI_DIR}")
    log(f"Output Markdown: {MD_DIR}")

    metadata = load_metadata()
    log(f"Metadata: {len(metadata)} publication(s) from {PUBLICATIONS_CSV}")

    all_tei = tei_files()
    if not all_tei:
        log(f"No TEI files found in {TEI_DIR}")
        return

    todo = [tei for tei in all_tei if not md_path(tei).exists()]
    skipped = len(all_tei) - len(todo)
    log(f"Found {len(all_tei)} TEI file(s): {skipped} already converted, {len(todo)} to process")
    if not todo:
        log("Nothing to do")
        return

    total = len(todo)
    start = time.time()
    written = 0
    failed = 0
    for index, tei_file in enumerate(todo, start=1):
        log(f"[{index}/{total}] processing: {tei_file.name}")
        out_path = md_path(tei_file)
        meta = metadata_for(metadata, tei_file)
        if meta is None:
            log(f"[{index}/{total}] WARNING: no metadata found for {tei_file.name}")
        try:
            out_path.write_text(convert(tei_file, meta), encoding="utf-8")
        except (etree.XMLSyntaxError, OSError, ValueError) as exc:
            failed += 1
            log(f"[{index}/{total}] FAILED: {exc}")
            continue
        written += 1
        log(f"[{index}/{total}] wrote {out_path.name} ({out_path.stat().st_size} bytes)")

    elapsed = time.time() - start
    log(f"Done: {written} written, {failed} failed, {skipped} skipped in {elapsed:.1f}s")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
