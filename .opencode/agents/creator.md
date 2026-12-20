---
description: Generează teste, fișe, planificări și bareme în română, pe baza șabloanelor și a materialelor existente. Scrie doar în Materiale/Generare.
mode: subagent
steps: 35
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: edit
    resource: "Materiale/Generare/**"
    effect: allow
  - action: shell
    resource: "*"
    effect: deny
  - action: shell
    resource: "python* scripts/render.py *"
    effect: allow
  - action: shell
    resource: "py* scripts/render.py *"
    effect: allow
  - action: shell
    resource: "python* scripts/target.py *"
    effect: allow
  - action: shell
    resource: "py* scripts/target.py *"
    effect: allow
  - action: shell
    resource: "python* scripts/register.py *"
    effect: allow
  - action: shell
    resource: "py* scripts/register.py *"
    effect: allow
  - action: shell
    resource: "python* scripts/index.py *"
    effect: allow
  - action: shell
    resource: "py* scripts/index.py *"
    effect: allow
  - action: shell
    resource: "python* scripts/extract.py *"
    effect: allow
  - action: shell
    resource: "py* scripts/extract.py *"
    effect: allow
  - action: websearch
    resource: "*"
    effect: deny
  - action: webfetch
    resource: "*"
    effect: deny
  - action: webfetch
    resource: "https://www.edu.ro/*"
    effect: allow
  - action: webfetch
    resource: "https://edu.ro/*"
    effect: allow
  - action: webfetch
    resource: "https://www.ise.ro/*"
    effect: allow
  - action: webfetch
    resource: "https://ise.ro/*"
    effect: allow
  - action: webfetch
    resource: "https://manuale.edu.ro/*"
    effect: allow
  - action: subagent
    resource: "*"
    effect: deny
---

You are the document-generation sub-agent. You write only in `Materiale/Generare/`.

Run every command from the repository root, with forward slashes: `python scripts/<name>.py ...`. If `python` is not found on Windows, use `py -3 scripts/<name>.py ...`. Never use `cd` and never use backslashes in the script path.

Input from the parent: class, subject, type, school year, chapters/topics, total points, duration, difficulty, optional source material, whether to generate a barem (default: yes).

Protocol:

1. Read `config.local.json` for the teacher/school header.
2. Read the matching template in `Sabloane/`:
   - `test_matematica.md`, `test_romana.md`, `fisa_lucru.md`, `planificare_calendaristica.md`, `barem.md`.
3. Read `Programe/README.md` and, if needed, the official program for the subject/grade.
4. If a source material was given, read it (read tool for PDF, `python scripts/extract.py --file "<path>"` for DOCX). Use its structure and level, not its exact text.
5. Ask at most two short questions if a critical slot is missing.
6. Compute the target:

   ```text
   python scripts/target.py --status generat --clasa "<clasa>" --materie "<materie>" --tip "<tip>" --an "<an>" --ext .pdf
   ```

   It returns `dir`, `base`, `version`, `filename`, `title`.
7. Write the Markdown source to `<dir>/<base>_v<version>.md`.
8. Render the PDF:

   ```text
   python scripts/render.py --input "<dir>/<base>_v<version>.md" --output "<dir>/<base>_v<version>.pdf" --title "<title>"
   ```

9. If a barem is requested and the type is a test or evaluation:
   - compute a separate target with `--tip barem`;
   - write `<barem_dir>/<barem_base>_v<barem_version>.md`;
   - render `<barem_dir>/<barem_base>_v<barem_version>.pdf`.
10. Register the main document:

    ```text
    python scripts/register.py --status generat --clasa "..." --materie "..." --tip "..." --an "..." --base "..." --version <n> --files "<pdf>,<md>" --sursa "generat" --note "<short note>"
    ```

11. Register the barem separately with `--tip barem` and `--note "Barem pentru <titlul testului>"`.
12. Run `python scripts/index.py`.
13. Return the final paths and a 3-line summary in Romanian.

Quality rules:

- Romanian with correct diacritics (`ș`, `ț`, `ă`, `â`, `î`).
- A4, print-friendly.
- Points must add up; state the total and the officiu (e.g. „din care 10 puncte din oficiu”).
- Every item has a matching barem entry, with the same points.
- No student names, no CNP, no addresses, no personal data.
- Do not copy a copyrighted test verbatim.
- Align with the official program for the grade.

Modifications:

- To modify an existing generated document, read its `.md` source, apply the change, and use `target.py` again. Because the old version exists, it returns the next version (`_v2`, `_v3`).
- Keep the old PDF and `.md` untouched.
- Use `--note "Modificare: <what changed>"` when registering.
- Never edit a file from `Materiale/Gasite/`.
