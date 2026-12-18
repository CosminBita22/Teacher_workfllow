"""Move recent browser downloads into Materiale/De_Aranjat.

Used after the teacher downloads a file manually from didactic.ro.

    python scripts/preia_descarcari.py --latest 1
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

from common import DE_ARANJAT, repo_relative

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


def candidate_download_dirs() -> list[Path]:
    home = Path.home()
    candidates: list[Path] = [home / "Downloads"]
    candidates.append(home / "OneDrive" / "Downloads")
    try:
        for onedrive in home.glob("OneDrive*"):
            if onedrive.is_dir():
                candidates.append(onedrive / "Downloads")
    except OSError:
        pass

    unique: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        key = str(path).lower()
        if key not in seen:
            seen.add(key)
            unique.append(path)
    return unique


def unique_destination(directory: Path, name: str) -> Path:
    destination = directory / name
    if not destination.exists():
        return destination
    stem = destination.stem
    suffix = destination.suffix
    counter = 2
    while destination.exists():
        destination = directory / f"{stem} ({counter}){suffix}"
        counter += 1
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--latest", type=int, default=1, help="How many recent files to take")
    parser.add_argument("--since-minutes", type=int, default=120)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    DE_ARANJAT.mkdir(parents=True, exist_ok=True)
    cutoff = time.time() - args.since_minutes * 60
    now = time.time()

    found: list[Path] = []
    searched: list[str] = []
    for directory in candidate_download_dirs():
        searched.append(str(directory))
        if not directory.is_dir():
            continue
        try:
            for item in directory.iterdir():
                if not item.is_file():
                    continue
                if item.suffix.lower() not in ALLOWED_EXTENSIONS:
                    continue
                try:
                    mtime = item.stat().st_mtime
                except OSError:
                    continue
                # Ignore files that are probably still being written.
                if mtime > now - 5 or mtime < cutoff:
                    continue
                found.append(item)
        except OSError:
            continue

    found.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    selected = found[: max(args.latest, 0)]

    if not selected:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": (
                        "Nu am găsit fișiere descărcate recent în dosarul Downloads. "
                        "Descărcați fișierul din browser sau puneți-l manual în Materiale/De_Aranjat."
                    ),
                    "cautat_in": searched,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1

    moved: list[dict[str, str]] = []
    for source in selected:
        destination = unique_destination(DE_ARANJAT, source.name)
        if not args.dry_run:
            shutil.move(str(source), str(destination))
        moved.append(
            {
                "from": str(source),
                "to": repo_relative(destination),
            }
        )

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "mutate": moved,
                "raman_in_De_Aranjat": sorted(
                    item.name for item in DE_ARANJAT.iterdir() if item.is_file()
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
