"""Print the canonical target path and next version for a material.

Used by the agents to avoid guessing paths. Example:

    python scripts/target.py --status generat --clasa III \
        --materie Matematica --tip test_initial --an 2025-2026 --ext .pdf
"""

from __future__ import annotations

import argparse
import json

from common import repo_relative, resolve_target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", required=True, help="descarcat, link or generat")
    parser.add_argument("--clasa", required=True)
    parser.add_argument("--materie", required=True)
    parser.add_argument("--tip", required=True)
    parser.add_argument("--an", default="", help="School year, e.g. 2025-2026")
    parser.add_argument("--ext", default=".pdf")
    args = parser.parse_args()

    try:
        target = resolve_target(
            status=args.status,
            clasa=args.clasa,
            materie=args.materie,
            tip=args.tip,
            an=args.an,
            extension=args.ext,
        )
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    print(
        json.dumps(
            {
                "ok": True,
                "clasa": target["clasa"],
                "materie": target["materie"],
                "tip": target["tip"],
                "an_scolar": target["an_scolar"],
                "status": target["status"],
                "dir": repo_relative(target["directory"]),
                "base": target["base"],
                "version": target["version"],
                "filename": target["filename"],
                "meta": target["meta_filename"],
                "title": target["title"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
