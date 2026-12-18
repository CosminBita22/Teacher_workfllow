"""Write a .meta.json sidecar for a material and rebuild the catalog.

The files must already exist in the target folder. The caller supplies the
base name and version (from target.py) so that register.py never renames an
existing document by mistake.

Example:

    python scripts/register.py --status generat --clasa III \
        --materie Matematica --tip test_initial --an 2025-2026 \
        --base Test_Initial_Matematica_III_2025-2026 --version 1 \
        --files "Test_Initial_Matematica_III_2025-2026_v1.pdf,Test_Initial_Matematica_III_2025-2026_v1.md" \
        --sursa generat
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import index
from common import (
    build_title,
    current_school_year,
    normalize_class,
    normalize_school_year,
    normalize_subject,
    normalize_type,
    repo_relative,
    sha256_file,
    target_directory,
    write_json,
)


def register(
    *,
    status: str,
    clasa: str,
    materie: str,
    tip: str,
    an: str,
    base: str,
    version: int,
    files: list[str],
    titlu: str = "",
    sursa: str = "",
    note: str = "",
    nume_original: str = "",
) -> dict[str, Any]:
    clasa = normalize_class(clasa)
    materie = normalize_subject(materie)
    tip = normalize_type(tip)
    an = normalize_school_year(an) if an else current_school_year()

    directory = target_directory(status, clasa, materie, tip)
    directory.mkdir(parents=True, exist_ok=True)

    meta_filename = f"{base}_v{version}.meta.json"
    meta_path = directory / meta_filename
    if meta_path.exists():
        raise FileExistsError(f"Metadatele există deja: {repo_relative(meta_path)}")

    if not files:
        raise ValueError("Lipsește lista de fișiere (--files).")

    files_info: list[dict[str, Any]] = []
    resolved_files: list[Path] = []
    for name in files:
        candidate = Path(name)
        if not candidate.is_absolute():
            candidate = directory / candidate
        if not candidate.exists():
            # Also accept a repo-relative path.
            candidate = Path(name)
        if not candidate.exists():
            raise FileNotFoundError(f"Fișierul nu există: {name}")
        resolved_files.append(candidate)
        files_info.append(
            {
                "nume": candidate.name,
                "hash_sha256": sha256_file(candidate),
                "dimensiune_bytes": candidate.stat().st_size,
            }
        )

    now = datetime.now().isoformat(timespec="seconds")
    title = titlu.strip() or build_title(clasa, materie, tip, an)
    main_file = files_info[0]["nume"]
    action_detail = note.strip() or (
        "Document generat." if status == "generat" else "Fișier adăugat în bibliotecă."
    )

    meta: dict[str, Any] = {
        "id": f"{an}-{clasa}-{materie}-{tip}-v{version}".lower(),
        "titlu": title,
        "tip": tip,
        "clasa": clasa,
        "materie": materie,
        "an_scolar": an,
        "status": status,
        "sursa": sursa.strip(),
        "nume_original": nume_original.strip(),
        "folder": repo_relative(directory),
        "cale": repo_relative(directory / main_file),
        "fisiere": files_info,
        "hash_sha256": files_info[0]["hash_sha256"],
        "dimensiune_bytes": sum(item["dimensiune_bytes"] for item in files_info),
        "data_adaugare": now,
        "versiune": version,
        "note": note.strip(),
        "istoric": [
            {
                "data": now,
                "versiune": version,
                "actiune": "adaugat",
                "detaliu": action_detail,
            }
        ],
    }

    write_json(meta_path, meta)
    summary = index.build()

    return {
        "ok": True,
        "meta": repo_relative(meta_path),
        "cale": meta["cale"],
        "folder": meta["folder"],
        "fisiere": files_info,
        "catalog": summary,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", required=True)
    parser.add_argument("--clasa", required=True)
    parser.add_argument("--materie", required=True)
    parser.add_argument("--tip", required=True)
    parser.add_argument("--an", default="")
    parser.add_argument("--base", required=True)
    parser.add_argument("--version", type=int, required=True)
    parser.add_argument("--files", required=True, help="Comma-separated file names")
    parser.add_argument("--titlu", default="")
    parser.add_argument("--sursa", default="")
    parser.add_argument("--note", default="")
    parser.add_argument("--nume-original", default="")
    args = parser.parse_args()

    files = [item.strip() for item in args.files.split(",") if item.strip()]

    try:
        result = register(
            status=args.status,
            clasa=args.clasa,
            materie=args.materie,
            tip=args.tip,
            an=args.an,
            base=args.base,
            version=args.version,
            files=files,
            titlu=args.titlu,
            sursa=args.sursa,
            note=args.note,
            nume_original=args.nume_original,
        )
    except (ValueError, FileNotFoundError, FileExistsError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
