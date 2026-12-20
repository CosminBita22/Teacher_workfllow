"""Shared constants and helpers for the Teacher Workflow scripts.

All scripts are run from the repository root, e.g.:

    python scripts/index.py

The module deliberately uses only the Python standard library so that the
Windows setup is as small as possible.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MATERIALE = ROOT / "Materiale"
GASITE = MATERIALE / "Gasite"
GENERARE = MATERIALE / "Generare"
DE_ARANJAT = MATERIALE / "De_Aranjat"
INDEX_DIR = MATERIALE / "_index"
CATALOG_PATH = INDEX_DIR / "catalog.json"
ISTORIC_PATH = INDEX_DIR / "istoric.md"
CONFIG_PATH = ROOT / "config.local.json"

CLASSES = ["Pregatitoare", "I", "II", "III", "IV"]

CLASS_ALIASES = {
    "pregatitoare": "Pregatitoare",
    "preg": "Pregatitoare",
    "0": "Pregatitoare",
    "i": "I",
    "1": "I",
    "intai": "I",
    "prima": "I",
    "ii": "II",
    "2": "II",
    "doi": "II",
    "doua": "II",
    "iii": "III",
    "3": "III",
    "trei": "III",
    "treia": "III",
    "iv": "IV",
    "4": "IV",
    "patru": "IV",
    "patra": "IV",
}

SUBJECTS = [
    "Romana",
    "Matematica",
    "Stiinte",
    "Istorie",
    "Geografie",
    "Educatie_civica",
    "Dezvoltare_personala",
    "Religie",
    "Muzica",
    "Arte_vizuale",
    "Educatie_fizica",
    "Altele",
]

SUBJECT_ALIASES = {
    "romana": "Romana",
    "limba romana": "Romana",
    "comunicare": "Romana",
    "comunicare in limba romana": "Romana",
    "limba si literatura romana": "Romana",
    "literatura": "Romana",
    "matematica": "Matematica",
    "matematica si explorarea mediului": "Matematica",
    "explorarea mediului": "Matematica",
    "mate": "Matematica",
    "stiinte": "Stiinte",
    "stiinte ale naturii": "Stiinte",
    "istorie": "Istorie",
    "geografie": "Geografie",
    "geo": "Geografie",
    "educatie civica": "Educatie_civica",
    "civica": "Educatie_civica",
    "dezvoltare personala": "Dezvoltare_personala",
    "dp": "Dezvoltare_personala",
    "religie": "Religie",
    "muzica": "Muzica",
    "muzica si miscare": "Muzica",
    "arte": "Arte_vizuale",
    "arte vizuale": "Arte_vizuale",
    "arte vizuale si abilitati practice": "Arte_vizuale",
    "educatie fizica": "Educatie_fizica",
    "educatie fizica si sport": "Educatie_fizica",
    "sport": "Educatie_fizica",
    "altele": "Altele",
}

TYPE_FOLDERS = {
    "planificare": "Planificari",
    "test_initial": "Teste",
    "test_final": "Teste",
    "test": "Teste",
    "evaluare": "Teste",
    "fisa": "Fise",
    "proiect": "Proiecte",
    "lectie": "Lectii",
    "barem": "Bareme",
}

TYPE_LABELS = {
    "planificare": "Planificare",
    "test_initial": "Test_Initial",
    "test_final": "Test_Final",
    "test": "Test",
    "evaluare": "Evaluare",
    "fisa": "Fisa",
    "proiect": "Proiect",
    "lectie": "Lectie",
    "barem": "Barem",
}

TYPE_TITLES = {
    "planificare": "Planificare calendaristică",
    "test_initial": "Test inițial",
    "test_final": "Test final",
    "test": "Test de evaluare",
    "evaluare": "Evaluare",
    "fisa": "Fișă de lucru",
    "proiect": "Proiect",
    "lectie": "Lecție",
    "barem": "Barem",
}

TYPE_ALIASES = {
    "planificare": "planificare",
    "planificari": "planificare",
    "planificare calendaristica": "planificare",
    "planificare anuala": "planificare",
    "proiectare": "planificare",
    "test initial": "test_initial",
    "testul initial": "test_initial",
    "evaluare initiala": "test_initial",
    "initial": "test_initial",
    "test final": "test_final",
    "testul final": "test_final",
    "evaluare finala": "test_final",
    "final": "test_final",
    "test": "test",
    "teste": "test",
    "test de evaluare": "test",
    "test scris": "test",
    "lucrare": "test",
    "lucrare de evaluare": "test",
    "lucrare de verificare": "test",
    "teza": "test",
    "evaluare": "evaluare",
    "evaluare sumativa": "evaluare",
    "fisa": "fisa",
    "fise": "fisa",
    "fisa de lucru": "fisa",
    "proiect": "proiect",
    "proiecte": "proiect",
    "lectie": "lectie",
    "lectii": "lectie",
    "barem": "barem",
    "bareme": "barem",
    "rezolvari": "barem",
}

STATUS_BUCKETS = {
    "descarcat": "Gasite",
    "gasit": "Gasite",
    "link": "Gasite",
    "generat": "Generare",
    "creat": "Generare",
}

DEFAULT_CONFIG: dict[str, Any] = {
    "profesor": "",
    "scoala": "",
    "localitate": "",
    "an_scolar": "",
    "limba": "ro",
}


# ---------------------------------------------------------------------------
# Text normalisation
# ---------------------------------------------------------------------------


def strip_diacritics(value: str) -> str:
    """Return *value* without Romanian (or any other) combining marks."""
    decomposed = unicodedata.normalize("NFD", value or "")
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def normalize_text(value: str) -> str:
    """Lowercase, strip diacritics and collapse punctuation into spaces."""
    value = strip_diacritics(value or "").lower()
    value = re.sub(r"[_/\\]+", " ", value)
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def normalize_class(value: str) -> str:
    text = normalize_text(value)
    text = re.sub(r"\b(clasa|clasele|cls)\b", " ", text)
    text = re.sub(r"\ba\b", " ", text)
    text = text.replace("-a", " ")
    text = re.sub(r"\s+", " ", text).strip(" .-")
    if text in CLASS_ALIASES:
        return CLASS_ALIASES[text]
    raise ValueError(f"Clasă necunoscută: {value!r}")


def normalize_subject(value: str) -> str:
    text = normalize_text(value)
    if text in SUBJECT_ALIASES:
        return SUBJECT_ALIASES[text]
    for subject in SUBJECTS:
        if normalize_text(subject) == text:
            return subject
    raise ValueError(f"Materie necunoscută: {value!r}")


def normalize_type(value: str) -> str:
    text = normalize_text(value)
    if text in TYPE_ALIASES:
        return TYPE_ALIASES[text]
    for tip in TYPE_FOLDERS:
        if normalize_text(tip) == text:
            return tip
    raise ValueError(f"Tip necunoscut: {value!r}")


def normalize_school_year(value: str) -> str:
    text = strip_diacritics(value or "")
    match = re.search(r"(20\d{2})\s*[-–/]\s*(20\d{2})", text)
    if match:
        return f"{match.group(1)}-{match.group(2)}"
    match = re.search(r"(20\d{2})", text)
    if match:
        start = int(match.group(1))
        return f"{start}-{start + 1}"
    raise ValueError(f"An școlar necunoscut: {value!r}")


def current_school_year(now: datetime | None = None) -> str:
    now = now or datetime.now()
    start = now.year if now.month >= 9 else now.year - 1
    return f"{start}-{start + 1}"


def slugify(value: str, max_length: int = 80) -> str:
    value = strip_diacritics(value or "")
    value = re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_")
    return value[:max_length] or "document"


# ---------------------------------------------------------------------------
# Files and JSON
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path, default: Any = None) -> Any:
    try:
        # utf-8-sig tolerates the BOM written by Windows PowerShell 5.
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def repo_relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def is_under(path: Path, parent: Path) -> bool:
    """Return True when *path* is inside *parent* after resolving both."""
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def ensure_under(path: Path, parent: Path, label: str) -> None:
    """Raise ValueError when *path* is not inside *parent*."""
    if not is_under(path, parent):
        raise ValueError(
            f"{label} trebuie să fie în {repo_relative(parent)}: {repo_relative(path)}"
        )


def load_config() -> dict[str, Any]:
    config = read_json(CONFIG_PATH, {}) or {}
    return {**DEFAULT_CONFIG, **config}


# ---------------------------------------------------------------------------
# Target paths and naming
# ---------------------------------------------------------------------------


def bucket_for_status(status: str) -> str:
    key = normalize_text(status)
    if key not in STATUS_BUCKETS:
        raise ValueError(f"Status necunoscut: {status!r}")
    return STATUS_BUCKETS[key]


def target_directory(status: str, clasa: str, materie: str, tip: str) -> Path:
    bucket = bucket_for_status(status)
    return MATERIALE / bucket / f"Clasa_{clasa}" / materie / TYPE_FOLDERS[tip]


def build_base(clasa: str, materie: str, tip: str, an: str) -> str:
    return f"{TYPE_LABELS[tip]}_{materie}_{clasa}_{an}"


def build_title(clasa: str, materie: str, tip: str, an: str) -> str:
    return f"{TYPE_TITLES[tip]} — {materie}, clasa {clasa}, anul școlar {an}"


def next_version(directory: Path, base: str, extension: str) -> int:
    """Return the first version not used by any file with this base name.

    Checking every extension (not just the requested one) prevents a new
    render from overwriting a leftover .md, .pdf or .meta.json from a failed
    run.
    """
    del extension  # kept for signature compatibility
    version = 1
    if not directory.exists():
        return version
    while True:
        prefix = f"{base}_v{version}."
        if not any(item.name.startswith(prefix) for item in directory.iterdir()):
            return version
        version += 1


def resolve_target(
    status: str,
    clasa: str,
    materie: str,
    tip: str,
    an: str,
    extension: str,
) -> dict[str, Any]:
    clasa = normalize_class(clasa)
    materie = normalize_subject(materie)
    tip = normalize_type(tip)
    an = normalize_school_year(an) if an else current_school_year()
    if not extension.startswith("."):
        extension = "." + extension
    extension = extension.lower()

    directory = target_directory(status, clasa, materie, tip)
    base = build_base(clasa, materie, tip, an)
    version = next_version(directory, base, extension)

    return {
        "clasa": clasa,
        "materie": materie,
        "tip": tip,
        "an_scolar": an,
        "status": status,
        "extension": extension,
        "directory": directory,
        "base": base,
        "version": version,
        "filename": f"{base}_v{version}{extension}",
        "meta_filename": f"{base}_v{version}.meta.json",
        "title": build_title(clasa, materie, tip, an),
    }


def human_title(clasa: str, materie: str, tip: str, an: str) -> str:
    return build_title(clasa, materie, tip, an)
