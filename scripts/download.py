"""Download one approved public file into Materiale/De_Aranjat.

Respects the site's robots.txt: direct downloads from didactic.ro's blocked
paths are refused. For didactic.ro pages the agent opens the page in the
teacher's browser and then runs preia_descarcari.py.

Example:

    python scripts/download.py --url "https://example.com/test.pdf"
"""

from __future__ import annotations

import argparse
import json
import os
import re
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from common import MATERIALE, ROOT, ensure_under, repo_relative

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
    ".xls",
    ".xlsx",
    ".zip",
    ".jpg",
    ".jpeg",
    ".png",
    ".txt",
    ".md",
}

CONTENT_TYPE_EXTENSIONS = {
    "application/pdf": ".pdf",
    "application/msword": ".doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "application/vnd.ms-powerpoint": ".ppt",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
    "application/vnd.ms-excel": ".xls",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
    "application/zip": ".zip",
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "text/plain": ".txt",
}

DENY_HOSTS = {"didactic.ro", "www.didactic.ro"}
DENY_PATH_FRAGMENTS = (
    "/files/",
    "/materiale-didactice/descarcare/",
    "/pdf/",
    "/search/",
)

USER_AGENT = "Mozilla/5.0 (compatible; TeacherWorkflow/1.0)"


def safe_filename(name: str) -> str:
    name = (name or "").replace("\\", "/").split("/")[-1]
    name = re.sub(r'[<>:"|?*\x00-\x1f]', "_", name).strip(" .")
    return name or "descarcare"


def extension_for(url: str, name: str, content_type: str) -> str:
    suffix = Path(name).suffix.lower()
    if suffix in ALLOWED_EXTENSIONS:
        return suffix
    url_suffix = Path(urllib.parse.urlparse(url).path).suffix.lower()
    if url_suffix in ALLOWED_EXTENSIONS:
        return url_suffix
    return CONTENT_TYPE_EXTENSIONS.get((content_type or "").split(";")[0].strip().lower(), "")


def filename_from_headers(headers) -> str:
    disposition = headers.get("Content-Disposition", "") if headers else ""
    if not disposition:
        return ""
    # filename*=UTF-8''... takes priority over filename="..."
    match = re.search(r"filename\*\s*=\s*[^']*'[^']*'([^;]+)", disposition, re.IGNORECASE)
    if match:
        return urllib.parse.unquote(match.group(1).strip().strip('"'))
    match = re.search(r'filename\s*=\s*"?([^";]+)"?', disposition, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--name", default="")
    parser.add_argument("--dest", default="Materiale/De_Aranjat")
    parser.add_argument("--max-mb", type=int, default=50)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    parsed = urllib.parse.urlparse(args.url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        print(
            json.dumps(
                {"ok": False, "error": "Linkul nu este valid (trebuie http sau https)."},
                ensure_ascii=False,
            )
        )
        return 1

    host = parsed.netloc.lower()
    path = parsed.path.lower()
    if host in DENY_HOSTS and any(fragment in path for fragment in DENY_PATH_FRAGMENTS):
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": (
                        "didactic.ro nu permite descărcarea automată pentru această adresă. "
                        "Deschideți pagina în browser și descărcați manual, apoi folosiți "
                        "preia_descarcari.py."
                    ),
                },
                ensure_ascii=False,
            )
        )
        return 1

    destination_dir = Path(args.dest)
    if not destination_dir.is_absolute():
        destination_dir = ROOT / destination_dir
    try:
        ensure_under(destination_dir, MATERIALE, "Dosarul de destinație")
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    destination_dir.mkdir(parents=True, exist_ok=True)

    request = urllib.request.Request(
        args.url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            content_type = response.headers.get("Content-Type", "")
            header_name = filename_from_headers(response.headers)
            url_name = Path(urllib.parse.unquote(parsed.path)).name
            base_name = safe_filename(args.name or header_name or url_name or "descarcare")
            extension = extension_for(args.url, base_name, content_type)
            if extension and not base_name.lower().endswith(extension):
                base_name = f"{base_name}{extension}"

            if Path(base_name).suffix.lower() not in ALLOWED_EXTENSIONS:
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "error": (
                                "Tipul fișierului nu este permis pentru descărcare automată "
                                f"({base_name})."
                            ),
                        },
                        ensure_ascii=False,
                    )
                )
                return 1

            if args.dry_run:
                print(
                    json.dumps(
                        {
                            "ok": True,
                            "dry_run": True,
                            "filename": base_name,
                            "content_type": content_type,
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                )
                return 0

            max_bytes = args.max_mb * 1024 * 1024
            declared = response.headers.get("Content-Length")
            if declared and declared.isdigit() and int(declared) > max_bytes:
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "error": f"Fișierul depășește limita de {args.max_mb} MB.",
                        },
                        ensure_ascii=False,
                    )
                )
                return 1

            temp_fd, temp_name = tempfile.mkstemp(
                prefix=".descarcare_", suffix=".part", dir=destination_dir
            )
            total = 0
            temp_path = Path(temp_name)
            try:
                with os.fdopen(temp_fd, "wb") as handle:
                    while True:
                        chunk = response.read(64 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > max_bytes:
                            raise ValueError(
                                f"Fișierul depășește limita de {args.max_mb} MB."
                            )
                        handle.write(chunk)
            except Exception:
                temp_path.unlink(missing_ok=True)
                raise

            final_path = destination_dir / base_name
            if final_path.exists():
                stem = final_path.stem
                suffix = final_path.suffix
                counter = 2
                while final_path.exists():
                    final_path = destination_dir / f"{stem} ({counter}){suffix}"
                    counter += 1
            temp_path.replace(final_path)

            print(
                json.dumps(
                    {
                        "ok": True,
                        "path": repo_relative(final_path),
                        "bytes": total,
                        "content_type": content_type,
                        "filename": final_path.name,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

    except urllib.error.HTTPError as exc:
        message = f"Descărcarea a eșuat (HTTP {exc.code})."
    except urllib.error.URLError as exc:
        message = f"Descărcarea a eșuat (rețea): {exc.reason}"
    except ValueError as exc:
        message = str(exc)
    except OSError as exc:
        message = f"Descărcarea a eșuat: {exc}"

    print(json.dumps({"ok": False, "error": message}, ensure_ascii=False))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
