"""Extract plain text from a DOCX, PPTX, XLSX, TXT or PDF file.

Used by the aranjator sub-agent to infer class / subject / type from the
content of a file in Materiale/De_Aranjat.

    python scripts/extract.py --file "Materiale/De_Aranjat/test.docx"
"""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from common import ROOT

WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DRAWING_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def clean(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    paragraphs: list[str] = []
    for paragraph in root.iter(f"{WORD_NS}p"):
        pieces: list[str] = []
        for node in paragraph.iter():
            if node.tag == f"{WORD_NS}t" and node.text:
                pieces.append(node.text)
            elif node.tag == f"{WORD_NS}tab":
                pieces.append("\t")
            elif node.tag == f"{WORD_NS}br":
                pieces.append("\n")
        paragraphs.append("".join(pieces))
    return clean("\n".join(paragraphs))


def extract_pptx(path: Path) -> str:
    slides: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = sorted(
            name
            for name in archive.namelist()
            if name.startswith("ppt/slides/slide") and name.endswith(".xml")
        )
        for name in names:
            root = ElementTree.fromstring(archive.read(name))
            text = " ".join(
                node.text for node in root.iter(f"{DRAWING_NS}t") if node.text
            )
            if text.strip():
                slides.append(clean(text))
    return clean("\n\n".join(slides))


def extract_xlsx(path: Path) -> str:
    pieces: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if "xl/sharedStrings.xml" in names:
            root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.iter(f"{SHEET_NS}si"):
                text = "".join(
                    node.text for node in item.iter(f"{SHEET_NS}t") if node.text
                )
                if text.strip():
                    pieces.append(text.strip())
        for name in sorted(
            n for n in names if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")
        ):
            root = ElementTree.fromstring(archive.read(name))
            for cell in root.iter(f"{SHEET_NS}c"):
                inline = "".join(
                    node.text for node in cell.iter(f"{SHEET_NS}t") if node.text
                )
                if inline.strip():
                    pieces.append(inline.strip())
    return clean("\n".join(pieces))


def extract_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        return (
            "PDF-ul nu poate fi citit cu extract.py (lipsește pachetul pypdf). "
            "Folosiți instrumentul de citire pentru PDF."
        )
    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return clean("\n\n".join(pages))


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return extract_docx(path)
    if suffix == ".pptx":
        return extract_pptx(path)
    if suffix == ".xlsx":
        return extract_xlsx(path)
    if suffix == ".pdf":
        return extract_pdf(path)
    if suffix in {".txt", ".md", ".csv"}:
        return clean(path.read_text(encoding="utf-8-sig", errors="replace"))
    raise ValueError(f"Tip de fișier nesuportat: {suffix}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True)
    parser.add_argument("--max-chars", type=int, default=60000)
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_absolute():
        path = ROOT / path
    if not path.exists() or not path.is_file():
        print(
            json.dumps(
                {"ok": False, "error": f"Fișierul nu există: {args.file}"},
                ensure_ascii=False,
            )
        )
        return 1

    try:
        text = extract_text(path)
    except (ValueError, zipfile.BadZipFile, ElementTree.ParseError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    truncated = len(text) > args.max_chars
    if truncated:
        text = text[: args.max_chars]

    print(
        json.dumps(
            {
                "ok": True,
                "file": args.file,
                "chars": len(text),
                "truncated": truncated,
                "text": text,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
