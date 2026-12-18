"""Rebuild Materiale/_index/catalog.json and istoric.md from *.meta.json.

Run after every add, move or generated document:

    python scripts/index.py
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from common import (
    CATALOG_PATH,
    ISTORIC_PATH,
    MATERIALE,
    read_json,
    repo_relative,
    write_json,
)


def _load_materials() -> list[dict[str, Any]]:
    materials: list[dict[str, Any]] = []
    if not MATERIALE.exists():
        return materials

    for meta_path in sorted(MATERIALE.rglob("*.meta.json")):
        if "_index" in meta_path.parts:
            continue
        meta = read_json(meta_path)
        if not isinstance(meta, dict):
            continue
        meta.setdefault("folder", repo_relative(meta_path.parent))
        meta["meta_file"] = repo_relative(meta_path)
        materials.append(meta)

    materials.sort(
        key=lambda item: (
            item.get("data_adaugare", ""),
            item.get("titlu", ""),
        ),
        reverse=True,
    )
    return materials


def _file_path(material: dict[str, Any]) -> str:
    folder = material.get("folder", "")
    files = material.get("fisiere") or []
    if files and isinstance(files[0], dict):
        return f"{folder}/{files[0].get('nume', '')}"
    return folder


def _write_istoric(materials: list[dict[str, Any]]) -> None:
    by_date: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for material in materials:
        events = material.get("istoric") or []
        if not events:
            events = [
                {
                    "data": material.get("data_adaugare", ""),
                    "versiune": material.get("versiune", 1),
                    "actiune": "adaugat",
                    "detaliu": "",
                }
            ]
        for event in events:
            date = (event.get("data") or material.get("data_adaugare", ""))[:10]
            if not date:
                date = "fără dată"
            by_date[date].append({"material": material, "event": event})

    lines = [
        "# Istoric materiale",
        "",
        f"Actualizat: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "Acest fișier este generat automat. Nu îl modificați manual.",
        "",
    ]

    if not materials:
        lines.extend(["Nu există materiale în bibliotecă.", ""])
        ISTORIC_PATH.parent.mkdir(parents=True, exist_ok=True)
        ISTORIC_PATH.write_text("\n".join(lines), encoding="utf-8")
        return

    for date in sorted(by_date, reverse=True):
        lines.append(f"## {date}")
        lines.append("")
        for entry in by_date[date]:
            material = entry["material"]
            event = entry["event"]
            title = material.get("titlu") or material.get("id") or "Material"
            clasa = material.get("clasa", "?")
            materie = material.get("materie", "?")
            status = material.get("status", "?")
            action = event.get("actiune", "actualizat")
            version = event.get("versiune", material.get("versiune", 1))
            detail = event.get("detaliu") or ""
            path = _file_path(material)
            lines.append(
                f"- **{title}** — Clasa {clasa}, {materie}, {status} "
                f"(v{version}, {action})"
            )
            lines.append(f"  - `{path}`")
            if detail:
                lines.append(f"  - {detail}")
        lines.append("")

    ISTORIC_PATH.parent.mkdir(parents=True, exist_ok=True)
    ISTORIC_PATH.write_text("\n".join(lines), encoding="utf-8")


def build() -> dict[str, Any]:
    materials = _load_materials()
    catalog = {
        "generat_la": datetime.now().isoformat(timespec="seconds"),
        "total": len(materials),
        "materiale": materials,
    }
    write_json(CATALOG_PATH, catalog)
    _write_istoric(materials)

    by_class: dict[str, int] = defaultdict(int)
    by_status: dict[str, int] = defaultdict(int)
    for material in materials:
        by_class[str(material.get("clasa", "?"))] += 1
        by_status[str(material.get("status", "?"))] += 1

    return {
        "ok": True,
        "total": len(materials),
        "catalog": repo_relative(CATALOG_PATH),
        "istoric": repo_relative(ISTORIC_PATH),
        "pe_clase": dict(sorted(by_class.items())),
        "pe_status": dict(sorted(by_status.items())),
    }


def main() -> int:
    print(json.dumps(build(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
