# Teacher Workflow

A repository that turns [OpenCode](https://opencode.ai) into a **Romanian-only teaching assistant** for primary school teachers (grades Pregatitoare–IV).

The teacher asks in plain Romanian:

- „Caută o planificare calendaristică la matematică pentru clasa a III-a, anul 2025-2026.”
- „Găsește un test de evaluare inițială pentru clasa a II-a.”
- „Fă-mi un test la matematică pentru clasa a III-a, pe baza testului de anul trecut.”
- „Adaugă un exercițiu cu fracții în testul acela.”

The assistant searches the web, returns links, downloads on request, files everything into a clean folder tree, and generates new PDFs (with a barem) from templates and past materials.

The teacher never sees models, sub-agents, APIs, prompts, or JSON.

## What it does

| Need | What the teacher gets |
| --- | --- |
| Find a material | 3–5 ranked links with title, class, subject, type, year and source |
| Download it | The file is downloaded (when allowed) or opened in the browser, then filed automatically |
| File a manual download | Drop any file in `Materiale/De_Aranjat/` and ask „aranjează fișierele” |
| Generate a new document | A print-ready PDF, plus a separate barem PDF by default |
| Change a generated document | A new version (`_v2`, `_v3`), with the old one kept |
| See what exists | A short table from the local catalog |

## How it works

```
Teacher (Romanian, no technical knowledge)
        │
        ▼
  profesor  (primary agent, Romanian only)
        │
        ├── cautator    → web research, returns links + metadata
        ├── descarcator → downloads approved files / opens didactic.ro pages
        ├── aranjator   → files everything from Materiale/De_Aranjat
        ├── creator     → generates PDF + barem from templates and past materials
        └── verificator → QA: diacritics, points, barem, curriculum, no PII
```

All side effects go through small Python scripts, so behaviour is deterministic and auditable.

## Folder layout

```
Materiale/                 # the teacher's library (gitignored)
├── De_Aranjat/            # drop zone for manual downloads
├── Gasite/                # materials found/downloaded from the web
│   └── Clasa_III/
│       └── Matematica/
│           ├── Planificari/
│           └── Teste/
├── Generare/              # AI-generated materials
│   └── Clasa_III/
│       └── Matematica/
│           ├── Teste/
│           └── Bareme/
└── _index/                # catalog.json + istoric.md

Sabloane/                  # document templates (committed)
Programe/                  # official curriculum references (committed)
docs/                      # setup, architecture, teacher guide
scripts/                   # index, render, download, organize, extract, doctor
.opencode/                 # agents and commands
```

The full tree and naming rules are in [`docs/structura-foldere.md`](docs/structura-foldere.md).

## Quick start (Windows)

1. Install **Git for Windows**, **Python 3.11+** (tick “Add python.exe to PATH”) and **OpenCode Desktop**.
2. Clone this repository.
3. Run:

   ```powershell
   powershell -ExecutionPolicy Bypass -File setup.ps1
   ```

4. Open the folder in OpenCode. The `profesor` agent is selected by default.
5. Ask, in Romanian: „Caută o planificare la matematică pentru clasa a III-a.”

If something is blocked or missing, run `python scripts/doctor.py` from the project folder. The repository config supports both OpenCode 1 and OpenCode 2.

Detailed steps: [`docs/instalare-windows.md`](docs/instalare-windows.md).

## Design principles

- **Romanian only for the teacher.** Every user-facing word is Romanian, with diacritics. No jargon.
- **Links first.** The assistant never invents a link and never bypasses a login or paywall.
- **Respect the source.** `didactic.ro` explicitly disallows automated search and download paths, so those go through the teacher's browser.
- **The library is separate from the code.** `Materiale/` is gitignored: it contains copyrighted materials and possibly student data.
- **One source of truth.** Each material has a `.meta.json` sidecar; `catalog.json` is generated from those files.
- **Small, sandboxed sub-agents.** The search agent cannot write; the downloader cannot touch generated files; the creator cannot leave `Materiale/Generare/`.
- **Deterministic side effects.** Downloads, moves, rendering and indexing are Python scripts, not free-form model actions.

## Status

The workflow, folder structure, agents, templates and tooling are in place. The next step is to run it on the Windows laptop with real teacher requests and refine the prompts and templates.

## License and content

The code and documentation in this repository are project assets. The materials stored under `Materiale/` belong to their respective authors and are **not** redistributed by this repository.
