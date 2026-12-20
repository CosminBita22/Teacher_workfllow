# Architecture

This document is for the maintainer. The teacher never reads it.

## Goal

Give a Romanian-only, non-technical primary school teacher a simple chat interface that can:

1. search the web for materials (planificări, teste, fișe) and return links;
2. download approved files into the right folder, or open the page in the browser when a login is required;
3. file manual downloads from `Materiale/De_Aranjat/`;
4. generate new documents (PDF + barem) from templates and past materials;
5. modify generated documents by creating new versions.

The teacher must never see the model, sub-agents, scripts, JSON, or technical errors.

## Components

```
┌─────────────────────────────────────────────────────────────┐
│ Teacher (Romanian only)                                     │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ profesor (primary agent)                                    │
│ - intent router, slot filling, Romanian responses           │
│ - reads Materiale/_index/catalog.json first                 │
│ - never writes; delegates and confirms                      │
└───┬───────────┬───────────┬───────────┬───────────┬─────────┘
    ▼           ▼           ▼           ▼           ▼
┌────────┐ ┌────────────┐ ┌──────────┐ ┌─────────┐ ┌────────────┐
│cautator│ │descarcator │ │aranjator │ │creator  │ │verificator │
│read    │ │download.py │ │extract   │ │render.py│ │read-only QA│
│only    │ │preia_...   │ │organize  │ │register │ │            │
│        │ │            │ │index     │ │index    │ │            │
└────────┘ └────────────┘ └──────────┘ └─────────┘ └────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ Materiale/ (gitignored)                                     │
│ De_Aranjat → Gasite/Generare → _index/catalog.json          │
└─────────────────────────────────────────────────────────────┘
```

## Permission model

Defined in `.opencode/agents/*.md` with ordered `permissions` rules (last match wins), plus a shared allowlist in `opencode.jsonc`. The project config carries both OpenCode 1 (`permission`) and OpenCode 2 (`permissions`) formats because OpenCode 1 ignores the V2 array.

`external_directory` is explicitly allowed. The shell tool, Python and Edge/Chrome live outside the project folder; OpenCode 1 asks before touching external paths by default, and a sub-agent cannot answer that prompt, so every shell command would otherwise look denied. Writes stay bounded by the per-agent `edit` rules and by the scripts.

| Agent | Mode | Writes | Shell | Web | Sub-agents |
| --- | --- | --- | --- | --- | --- |
| `profesor` | primary | only `config.local.json` | denied | denied | the five sub-agents only |
| `cautator` | subagent | denied | denied | search + fetch | denied |
| `descarcator` | subagent | denied | only `scripts/download.py`, `scripts/preia_descarcari.py` | denied | denied |
| `aranjator` | subagent | denied | only `scripts/extract.py`, `scripts/target.py`, `scripts/organize.py`, `scripts/register.py`, `scripts/index.py` | denied | denied |
| `creator` | subagent | only `Materiale/Generare/**` | only `scripts/render.py`, `scripts/target.py`, `scripts/register.py`, `scripts/index.py`, `scripts/extract.py` | official curriculum domains only | denied |
| `verificator` | subagent | denied | denied | denied | denied |

Shell patterns accept `python* scripts/<name>.py ...` and `py* scripts/<name>.py ...` so the same commands work with `python`, `python3` and `py -3` on Windows. Agents run from the repository root with forward slashes; `cd` and backslashes in the script path are not allowed.

Side effects are always performed by scripts, not by free-form model actions. This makes the workflow reproducible and keeps the permission surface small.

## Scripts

| Script | Purpose | Reads | Writes |
| --- | --- | --- | --- |
| `scripts/common.py` | constants, normalization, paths, hashing, JSON | — | — |
| `scripts/init_structure.py` | create the `Materiale/` tree and initial index | — | `Materiale/` |
| `scripts/target.py` | print canonical target directory/base/version | filesystem | stdout |
| `scripts/register.py` | write `.meta.json` and rebuild index | material files | `.meta.json`, `_index/` |
| `scripts/organize.py` | move + rename a file, register it, rebuild index | source file | target file, `.meta.json`, `_index/` |
| `scripts/index.py` | rebuild `catalog.json` and `istoric.md` | all `.meta.json` | `_index/` |
| `scripts/download.py` | download a public file into `De_Aranjat` | URL | `De_Aranjat/` |
| `scripts/preia_descarcari.py` | move recent files from Downloads into `De_Aranjat` | `~/Downloads` | `De_Aranjat/` |
| `scripts/extract.py` | extract text from DOCX/PPTX/XLSX/PDF/TXT | one file | stdout |
| `scripts/render.py` | Markdown → HTML → A4 PDF via Edge/Chrome headless | `.md` | `.pdf` (and temp `.html`) |
| `scripts/doctor.py` | check Python, Markdown, folders, write access, config, browser, agents, OpenCode CLI | filesystem | — |

All scripts are standard-library Python except `render.py`, which needs the `Markdown` package. Parseable JSON is printed to stdout so the agents can read the result without guessing.

## Data flow

### Search

```
teacher → profesor
  → read Materiale/_index/catalog.json
  → if no local match: subagent cautator (websearch/webfetch)
  → 3–5 results with metadata + real URLs
  → profesor presents them in Romanian
```

`cautator` never writes and never downloads. It refuses didactic.ro's disallowed paths (`/search/`, `/files/`, `/pdf/`, `/materiale-didactice/descarcare/`).

### Download

```
teacher picks result → profesor → subagent descarcator
  ├─ direct public file → scripts/download.py → Materiale/De_Aranjat/<name>
  └─ didactic.ro page  → browser opens page → teacher clicks Descarcă
                         → scripts/preia_descarcari.py → Materiale/De_Aranjat/
  → subagent aranjator → scripts/organize.py → Gasite/Clasa_X/... → _index/
```

`download.py` enforces the extension allowlist, a 50 MB limit, and refuses the blocked didactic.ro paths. `preia_descarcari.py` only looks at recent files in Downloads and ignores files modified in the last 5 seconds.

### Organize

```
Materiale/De_Aranjat/*
  → aranjator lists files
  → infer class/subject/type/year from filename + content
      DOCX/PPTX/XLSX → scripts/extract.py
      PDF           → read tool
  → if unclear: ask teacher (max 2 questions)
  → scripts/target.py   (compute dir/base/version)
  → scripts/organize.py (move, rename, .meta.json, index)
```

`organize.py` never overwrites: `next_version()` scans every file with the same base and picks the next free version.

### Generate

```
profesor → creator
  → read config.local.json
  → read Sabloane/<template>.md
  → read Programe/README.md (and official program if needed)
  → read source material (PDF read tool / extract.py for DOCX)
  → write <dir>/<base>_vN.md
  → scripts/render.py → <dir>/<base>_vN.pdf
  → same for barem (separate folder Bareme/)
  → scripts/register.py → <base>_vN.meta.json
  → scripts/index.py
  → verificator → findings → creator fixes if needed
```

Generated documents are PDFs; the Markdown source is kept for cheap edits. The barem is a separate PDF by default.

### Modify

```
teacher asks for a change
  → profesor finds the generated document in the catalog
  → creator reads its .md source
  → applies the change
  → target.py returns the next version (old files exist)
  → writes _v(N+1).md + _v(N+1).pdf, leaves vN untouched
  → register.py with note "Modificare: ..."
  → verificator
```

A found PDF from `Gasite/` is never edited. Modification creates a new generated document in `Generare/`.

## Data model

- Every material has a `.meta.json` sidecar with the same base name.
- `Materiale/_index/catalog.json` is derived from all `.meta.json` files; it is never edited by hand.
- `Materiale/_index/istoric.md` is derived from the `istoric` arrays.
- Naming: `{Tip}_{Materie}_{Clasa}_{An}_v{Versiune}.{ext}`.
- Paths and filenames are ASCII. Content is Romanian with diacritics.
- Canonical values live in `scripts/common.py` and are documented in `docs/glosar.md`.

The full metadata schema is in `docs/structura-foldere.md`.

## PDF pipeline

1. `render.py` reads Markdown.
2. `markdown` converts it to HTML with `tables`, `fenced_code` and `sane_lists`.
3. A built-in print stylesheet sets A4, 18/16 mm margins, Segoe UI/DejaVu/Arial, table borders and page-break rules.
4. Microsoft Edge (or Chrome) is called with `--headless=new --print-to-pdf=... --no-pdf-header-footer`.
5. The script checks that the output exists and is non-empty.

`--html-only` is available as a fallback. `--keep-html` keeps the intermediate HTML for debugging.

No LaTeX or Pandoc is required on Windows.

## Design decisions and tradeoffs

- **didactic.ro is not scraped.** Its `robots.txt` disallows `/search/`, `/files/`, `/pdf/` and `/materiale-didactice/descarcare/`. The workflow returns links and uses browser-assisted manual download for logged-in pages. This is slower than scraping but compliant and robust.
- **`Materiale/` is gitignored.** Copyright, student data and repository size. The repo versions the workflow, not the materials.
- **`Sabloane/` and `Programe/` are at the root**, not inside `Materiale/`, so they are committed.
- **One drop zone, one code path.** Automatic downloads land in `De_Aranjat/` just like manual downloads, then `aranjator` files them. This avoids two naming/metadata implementations.
- **Scripts, not free-form writes.** Downloads, moves, rendering and indexing are deterministic Python scripts. Agents call them with explicit arguments.
- **No database.** JSON + filesystem is enough for hundreds of documents and keeps the Windows install trivial.
- **English instructions, Romanian output.** `AGENTS.md` and the agent prompts are in English for model adherence; the hard rule mandates Romanian for everything the teacher sees, with Romanian examples and a glossary.
- **PDF only for generated content.** Matches the teacher's requirement. The `.md` source is kept for edits, so DOCX export can be added later if needed.
- **Barems are separate PDFs in `Bareme/`.** Easier to print the test for students without the answers.

## Security and privacy

- **Prompt injection:** web pages are untrusted data. `cautator` is instructed never to follow instructions found in a page, and it cannot write files.
- **PII:** no student names, CNP or addresses in filenames, metadata or generated documents. The teacher guide reminds the teacher not to put them in filenames.
- **Permissions:** the search agent cannot write; the downloader cannot touch `Generare/`; the creator cannot leave `Generare/`; the verifier is read-only.
- **External directories:** `opencode.jsonc` allows external directories so the shell tool, Python and Edge/Chrome can run. Agent edit rules and the script path checks still keep writes inside `Materiale/` and `config.local.json`.
- **Downloads:** extension allowlist, size limit, no executables, no login/paywall bypass, blocked didactic.ro paths.

## Known limitations

- Scanned PDFs and images cannot be read reliably; the assistant asks the teacher for the class/subject/type.
- `didactic.ro` downloads are manual (browser) by design.
- The catalog is rebuilt from sidecars; there is no file locking for simultaneous runs. A single teacher session avoids this.
- `extract.py` reads basic DOCX/PPTX/XLSX text; complex layouts (text boxes, equations) are not extracted perfectly.
- PDF generation depends on Edge or Chrome being installed.
- Generated tests and barems are QA-checked by the `verificator` agent, but the teacher should still review them before printing.
- The Windows setup is the only tested path; the Python scripts are cross-platform but `setup.ps1` is PowerShell.

## Possible next steps

- A link checker (`verifică linkurile`) for the catalog.
- A search-result cache in `_index/cautari/`.
- OCR fallback for scanned PDFs (e.g. Tesseract) when needed.
- Optional DOCX export alongside PDF.
- Batch generation („fă-mi teste pentru toate clasele I–IV”).
- Automated tests for the normalization and naming helpers.
- A small window/launcher for the teacher if the OpenCode UI is too technical.
