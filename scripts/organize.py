"""Move one file into the teacher's library, rename it and register metadata.

Typically called by the aranjator sub-agent for a file in Materiale/De_Aranjat:

    python scripts/organize.py --file "Materiale/De_Aranjat/planificare.pdf" \
        --clasa III --materie Matematica --tip planificare --an 2025-2026 \
        --sursa "https://www.didactic.ro/..."
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import register
from common import MATERIALE, ROOT, ensure_under, repo_relative, resolve_target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True)
    parser.add_argument("--clasa", required=True)
    parser.add_argument("--materie", required=True)
    parser.add_argument("--tip", required=True)
    parser.add_argument("--an", default="")
    parser.add_argument("--status", default="descarcat")
    parser.add_argument("--titlu", default="")
    parser.add_argument("--sursa", default="")
    parser.add_argument("--note", default="")
    parser.add_argument("--nume-original", default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    source = Path(args.file)
    if not source.is_absolute():
        source = ROOT / source
    if not source.exists() or not source.is_file():
        print(
            json.dumps(
                {"ok": False, "error": f"Fișierul nu există: {args.file}"},
                ensure_ascii=False,
            )
        )
        return 1

    try:
        ensure_under(source, MATERIALE, "Fișierul sursă")
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    original_name = args.nume_original.strip() or source.name

    try:
        target = resolve_target(
            status=args.status,
            clasa=args.clasa,
            materie=args.materie,
            tip=args.tip,
            an=args.an,
            extension=source.suffix,
        )
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    directory: Path = target["directory"]
    destination: Path = directory / target["filename"]

    if args.dry_run:
        print(
            json.dumps(
                {
                    "ok": True,
                    "dry_run": True,
                    "from": repo_relative(source),
                    "to": repo_relative(destination),
                    "meta": repo_relative(directory / target["meta_filename"]),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    directory.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": f"Destinația există deja: {repo_relative(destination)}",
                },
                ensure_ascii=False,
            )
        )
        return 1

    shutil.move(str(source), str(destination))

    try:
        result = register.register(
            status=args.status,
            clasa=target["clasa"],
            materie=target["materie"],
            tip=target["tip"],
            an=target["an_scolar"],
            base=target["base"],
            version=target["version"],
            files=[destination.name],
            titlu=args.titlu.strip() or target["title"],
            sursa=args.sursa,
            note=args.note,
            nume_original=original_name,
        )
    except (ValueError, FileNotFoundError, FileExistsError) as exc:
        # Put the file back if metadata registration failed.
        try:
            shutil.move(str(destination), str(source))
        except OSError:
            pass
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    print(
        json.dumps(
            {
                "ok": True,
                "from": repo_relative(source),
                "to": repo_relative(destination),
                "meta": result["meta"],
                "clasa": target["clasa"],
                "materie": target["materie"],
                "tip": target["tip"],
                "an_scolar": target["an_scolar"],
                "catalog": result["catalog"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
