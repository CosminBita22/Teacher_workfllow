"""Render a Markdown document to a print-ready A4 PDF.

The Markdown is converted to HTML with the ``markdown`` package and printed
to PDF with Microsoft Edge (or Chrome) in headless mode. No LaTeX or Pandoc
is required on the Windows laptop.

Example:

    python scripts/render.py --input "Materiale/Generare/.../test.md" \
        --output "Materiale/Generare/.../test.pdf" --title "Test inițial"
"""

from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from common import ROOT, repo_relative

DEFAULT_CSS = r"""
@page {
  size: A4;
  margin: 18mm 16mm 18mm 16mm;
}

* { box-sizing: border-box; }

body {
  font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
  font-size: 11pt;
  line-height: 1.45;
  color: #111;
  margin: 0;
}

h1 {
  font-size: 18pt;
  text-align: center;
  margin: 0 0 10pt 0;
}

h2 {
  font-size: 14pt;
  margin: 16pt 0 6pt 0;
  border-bottom: 1px solid #333;
  padding-bottom: 2pt;
}

h3 {
  font-size: 12pt;
  margin: 12pt 0 4pt 0;
}

p { margin: 4pt 0; }

ul, ol { margin: 4pt 0 8pt 18pt; padding: 0; }

li { margin: 3pt 0; }

table {
  width: 100%;
  border-collapse: collapse;
  margin: 8pt 0;
  font-size: 10pt;
}

th, td {
  border: 1px solid #333;
  padding: 4pt 6pt;
  vertical-align: top;
  text-align: left;
}

th { background: #f0f0f0; }

hr {
  border: none;
  border-top: 1px solid #999;
  margin: 10pt 0;
}

blockquote {
  margin: 6pt 0;
  padding: 4pt 10pt;
  border-left: 3px solid #888;
  color: #333;
}

code {
  font-family: Consolas, "DejaVu Sans Mono", monospace;
  font-size: 10pt;
}

.page-break { page-break-before: always; }

li, tr, blockquote { page-break-inside: avoid; }

em { font-style: italic; }
strong { font-weight: 600; }
"""

HTML_TEMPLATE = """<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""


def find_browser() -> Path | None:
    candidates: list[Path] = []
    if os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            base = os.environ.get(key)
            if not base:
                continue
            candidates.extend(
                [
                    Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                    Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe",
                ]
            )
    for name in (
        "msedge",
        "microsoft-edge",
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
    ):
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))
    candidates.extend(
        [
            Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
            Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        ]
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def markdown_to_html(text: str, title: str, css: str) -> str:
    import markdown  # imported lazily so --help works without the package

    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )
    return HTML_TEMPLATE.format(
        title=html.escape(title),
        css=css,
        body=body,
    )


def render_pdf(html_path: Path, output_path: Path, browser: Path) -> tuple[bool, str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="teacher-workflow-") as temp_dir:
        command = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={Path(temp_dir) / 'profile'}",
            "--no-pdf-header-footer",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={output_path.resolve()}",
            html_path.resolve().as_uri(),
        ]
        try:
            completed = subprocess.run(
                command,
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            return False, "Motorul PDF (Edge/Chrome) a depășit timpul de așteptare."
        except OSError as exc:
            return False, f"Nu am putut porni motorul PDF: {exc}"

        if completed.returncode != 0 or not output_path.exists():
            stderr = (completed.stderr or b"").decode("utf-8", errors="replace")
            return False, stderr.strip()[-800:] or "Motorul PDF nu a produs fișierul."

    if output_path.stat().st_size == 0:
        return False, "Fișierul PDF rezultat este gol."
    return True, ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", default="")
    parser.add_argument("--css", default="")
    parser.add_argument("--html-only", action="store_true")
    parser.add_argument("--keep-html", action="store_true")
    args = parser.parse_args()

    source = Path(args.input)
    if not source.is_absolute():
        source = ROOT / source
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output

    if not source.exists() or not source.is_file():
        print(
            json.dumps(
                {"ok": False, "error": f"Fișierul sursă nu există: {args.input}"},
                ensure_ascii=False,
            )
        )
        return 1

    try:
        text = source.read_text(encoding="utf-8-sig")
    except OSError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    css = DEFAULT_CSS
    if args.css:
        css_path = Path(args.css)
        if not css_path.is_absolute():
            css_path = ROOT / css_path
        css = css_path.read_text(encoding="utf-8-sig")

    title = args.title.strip() or source.stem.replace("_", " ")
    try:
        document = markdown_to_html(text, title, css)
    except ImportError:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": (
                        "Lipsește pachetul Python 'Markdown'. Rulați: "
                        "python -m pip install --user -r requirements.txt"
                    ),
                },
                ensure_ascii=False,
            )
        )
        return 1

    if args.html_only:
        html_output = output.with_suffix(".html")
        html_output.parent.mkdir(parents=True, exist_ok=True)
        html_output.write_text(document, encoding="utf-8")
        print(
            json.dumps(
                {"ok": True, "html": repo_relative(html_output)},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    browser = find_browser()
    if browser is None:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": (
                        "Nu am găsit Microsoft Edge sau Google Chrome. "
                        "Instalați Microsoft Edge sau folosiți --html-only."
                    ),
                },
                ensure_ascii=False,
            )
        )
        return 1

    keep_html = args.keep_html
    html_path = output.with_suffix(".html")
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(document, encoding="utf-8")

    try:
        ok, error = render_pdf(html_path, output, browser)
    except Exception as exc:  # pragma: no cover - defensive
        ok, error = False, str(exc)

    if not ok:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": error,
                    "html_pastrat": repo_relative(html_path),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1

    if not keep_html:
        try:
            html_path.unlink()
        except OSError:
            pass

    print(
        json.dumps(
            {
                "ok": True,
                "pdf": repo_relative(output),
                "bytes": output.stat().st_size,
                "browser": browser.name,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
