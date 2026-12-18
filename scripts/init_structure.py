"""Create the Materiale/ tree and the initial index files.

Idempotent: safe to run on every setup or after pulling a new version.

    python scripts/init_structure.py
"""

from __future__ import annotations

import json

from common import (
    CLASSES,
    DE_ARANJAT,
    GASITE,
    GENERARE,
    INDEX_DIR,
    MATERIALE,
    repo_relative,
)
import index


def main() -> int:
    directories = [MATERIALE, DE_ARANJAT, GASITE, GENERARE, INDEX_DIR]
    for clasa in CLASSES:
        directories.append(GASITE / f"Clasa_{clasa}")
        directories.append(GENERARE / f"Clasa_{clasa}")

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

    summary = index.build()
    print(
        json.dumps(
            {
                "ok": True,
                "materiale": repo_relative(MATERIALE),
                "dosare_create": len(directories),
                "index": summary,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
