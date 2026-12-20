"""Check that the Teacher Workflow can run on this computer.

Run from the repository root:

    python scripts/doctor.py

The script is read-only: it checks Python, the Markdown package, the
Materiale/ folder tree, write access, config.local.json, the PDF browser,
the agent files and the OpenCode CLI. It is meant for the person who
installs the workflow, not for the teacher.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys

from common import CONFIG_PATH, DE_ARANJAT, MATERIALE, ROOT
from render import find_browser

MIN_PYTHON = (3, 11)

REQUIRED_DIRS = [
    DE_ARANJAT,
    MATERIALE / "Gasite",
    MATERIALE / "Generare",
    MATERIALE / "_index",
]

AGENT_NAMES = [
    "profesor",
    "cautator",
    "descarcator",
    "aranjator",
    "creator",
    "verificator",
]


def add(checks: list[dict[str, str]], name: str, status: str, detail: str) -> None:
    checks.append({"name": name, "status": status, "detail": detail})


def check_python(checks: list[dict[str, str]]) -> None:
    version = platform.python_version()
    if sys.version_info >= MIN_PYTHON:
        add(checks, "Python", "ok", f"{version} ({sys.executable})")
    else:
        add(
            checks,
            "Python",
            "fail",
            f"{version} is too old; install Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer.",
        )


def check_markdown(checks: list[dict[str, str]]) -> None:
    try:
        import markdown
    except ImportError:
        add(
            checks,
            "Markdown package",
            "fail",
            "missing; run: python -m pip install --user -r requirements.txt",
        )
        return
    version = getattr(markdown, "__version__", "installed")
    add(checks, "Markdown package", "ok", str(version))


def check_materiale(checks: list[dict[str, str]]) -> None:
    missing = [str(path.relative_to(ROOT)) for path in REQUIRED_DIRS if not path.is_dir()]
    if missing:
        add(
            checks,
            "Materiale folders",
            "fail",
            "missing: " + ", ".join(missing) + "; run: python scripts/init_structure.py",
        )
    else:
        add(checks, "Materiale folders", "ok", "De_Aranjat, Gasite, Generare, _index")


def check_write_access(checks: list[dict[str, str]]) -> None:
    if not DE_ARANJAT.is_dir():
        add(checks, "Write access", "fail", "Materiale/De_Aranjat does not exist")
        return
    probe = DE_ARANJAT / ".doctor_write_test"
    try:
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
    except OSError as exc:
        add(checks, "Write access", "fail", f"cannot write in Materiale/De_Aranjat: {exc}")
        return
    add(checks, "Write access", "ok", "can write in Materiale/De_Aranjat")


def check_config(checks: list[dict[str, str]]) -> None:
    if not CONFIG_PATH.exists():
        add(
            checks,
            "config.local.json",
            "warn",
            "missing; run setup.ps1 or create it from config.example.json",
        )
        return
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        add(checks, "config.local.json", "fail", f"invalid JSON: {exc}")
        return
    if not isinstance(data, dict):
        add(checks, "config.local.json", "fail", "must be a JSON object")
        return
    missing = [
        field
        for field in ("profesor", "scoala", "localitate")
        if not str(data.get(field, "")).strip()
    ]
    if missing:
        add(
            checks,
            "config.local.json",
            "warn",
            "empty fields: " + ", ".join(missing),
        )
    else:
        add(checks, "config.local.json", "ok", "teacher, school and town are set")


def check_browser(checks: list[dict[str, str]]) -> None:
    browser = find_browser()
    if browser is None:
        add(
            checks,
            "PDF browser",
            "fail",
            "Microsoft Edge or Google Chrome not found; PDF generation will not work",
        )
        return
    add(checks, "PDF browser", "ok", str(browser))


def check_agents(checks: list[dict[str, str]]) -> None:
    missing = [
        name
        for name in AGENT_NAMES
        if not (ROOT / ".opencode" / "agents" / f"{name}.md").is_file()
    ]
    if missing:
        add(checks, "Agents", "fail", "missing files: " + ", ".join(missing))
    else:
        add(checks, "Agents", "ok", ", ".join(AGENT_NAMES))

    if not (ROOT / "opencode.jsonc").is_file():
        add(checks, "OpenCode config", "fail", "opencode.jsonc is missing")
    else:
        add(checks, "OpenCode config", "ok", "opencode.jsonc")


def check_opencode(checks: list[dict[str, str]]) -> None:
    executable = shutil.which("opencode")
    if not executable:
        add(
            checks,
            "OpenCode CLI",
            "warn",
            "opencode is not on PATH; the desktop app can still work",
        )
        return
    try:
        completed = subprocess.run(
            [executable, "--version"],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        add(checks, "OpenCode CLI", "warn", f"could not run opencode --version: {exc}")
        return
    output = (completed.stdout or completed.stderr or "").strip().splitlines()
    version = output[0] if output else "unknown"
    add(checks, "OpenCode CLI", "ok", version)


def run_checks() -> list[dict[str, str]]:
    checks: list[dict[str, str]] = []
    check_python(checks)
    check_markdown(checks)
    check_materiale(checks)
    check_write_access(checks)
    check_config(checks)
    check_browser(checks)
    check_agents(checks)
    check_opencode(checks)
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print JSON only")
    args = parser.parse_args()

    checks = run_checks()
    failed = sum(1 for item in checks if item["status"] == "fail")
    warned = sum(1 for item in checks if item["status"] == "warn")
    passed = len(checks) - failed - warned

    if args.json:
        print(
            json.dumps(
                {
                    "ok": failed == 0,
                    "passed": passed,
                    "warnings": warned,
                    "failed": failed,
                    "checks": checks,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if failed == 0 else 1

    print("Teacher Workflow doctor")
    print("=" * 60)
    print(f"Platform: {platform.platform()}")
    print(f"Project:  {ROOT}")
    print()

    labels = {"ok": "OK", "warn": "WARN", "fail": "FAIL"}
    for item in checks:
        print(f"[{labels[item['status']]:4}] {item['name']}: {item['detail']}")

    print()
    print(f"Result: {passed} passed, {warned} warnings, {failed} failed.")
    if failed:
        print("Fix the FAIL items above, then run this script again.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
