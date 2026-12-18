# Folder structure

The repository has two separate worlds:

- **Committed assets** — the workflow itself: agents, scripts, templates, documentation.
- **The teacher's library** — `Materiale/`, gitignored, because it contains copyrighted materials and possibly student data.

## Top level

```
.
├── AGENTS.md                  # the workflow the model follows
├── README.md
├── opencode.jsonc             # OpenCode project config
├── config.example.json        # template for config.local.json
├── config.local.json          # gitignored: teacher name, school, town
├── setup.ps1                  # one-time Windows setup
├── requirements.txt
├── .opencode/
│   ├── agents/                # profesor, cautator, descarcator, aranjator, creator, verificator
│   └── commands/              # /cauta, /descarca, /aranjeaza, /genereaza, /modifica, /listeaza
├── Sabloane/                  # committed document templates
├── Programe/                  # committed curriculum references (links + notes)
├── docs/                      # setup, architecture, teacher guide, glossary
├── scripts/                   # deterministic Python tooling
└── Materiale/                 # gitignored teacher library
```

`Sabloane/` and `Programe/` live at the root, **not** inside `Materiale/`, because `Materiale/` is gitignored. Templates and curriculum references must ship with the repository.

## The library

```
Materiale/
├── README.md                  # the only committed file in this folder
├── De_Aranjat/                # drop zone for manual downloads
├── Gasite/                    # downloaded / found materials
│   ├── Clasa_Pregatitoare/
│   ├── Clasa_I/
│   ├── Clasa_II/
│   ├── Clasa_III/
│   └── Clasa_IV/
├── Generare/                  # AI-generated materials
│   ├── Clasa_Pregatitoare/
│   ├── Clasa_I/
│   ├── Clasa_II/
│   ├── Clasa_III/
│   └── Clasa_IV/
└── _index/
    ├── catalog.json           # generated index of every material
    └── istoric.md             # human-readable activity log
```

Subject and type folders are created on demand, only when a material needs them:

```
Materiale/
├── Gasite/
│   └── Clasa_III/
│       └── Matematica/
│           ├── Planificari/
│           │   └── Planificare_Matematica_III_2025-2026_v1.pdf
│           └── Teste/
│               ├── Test_Initial_Matematica_III_2025-2026_v1.pdf
│               └── Test_Final_Matematica_III_2025-2026_v1.pdf
└── Generare/
    └── Clasa_III/
        └── Matematica/
            ├── Teste/
            │   ├── Test_Initial_Matematica_III_2025-2026_v1.md
            │   ├── Test_Initial_Matematica_III_2025-2026_v1.pdf
            │   └── Test_Initial_Matematica_III_2025-2026_v1.meta.json
            └── Bareme/
                └── Barem_Test_Initial_Matematica_III_2025-2026_v1.pdf
```

## Canonical names

### Classes

| Folder | Accepted input |
| --- | --- |
| `Clasa_Pregatitoare` | `pregatitoare`, `preg`, `clasa 0` |
| `Clasa_I` | `I`, `1`, `a I-a`, `întâi`, `prima` |
| `Clasa_II` | `II`, `2`, `a II-a`, `doi`, `doua` |
| `Clasa_III` | `III`, `3`, `a III-a`, `trei`, `treia` |
| `Clasa_IV` | `IV`, `4`, `a IV-a`, `patru`, `patra` |

### Subjects

`Romana`, `Matematica`, `Stiinte`, `Istorie`, `Geografie`, `Educatie_civica`, `Dezvoltare_personala`, `Religie`, `Muzica`, `Arte_vizuale`, `Educatie_fizica`, `Altele`.

For grades Pregatitoare–II, `Matematica` also covers „Matematică și explorarea mediului”, and `Romana` covers „Comunicare în limba română”. The exact official name goes in the metadata, not in the folder.

### Types

| `tip` in metadata | Folder | Filename prefix |
| --- | --- | --- |
| `planificare` | `Planificari` | `Planificare` |
| `test_initial` | `Teste` | `Test_Initial` |
| `test_final` | `Teste` | `Test_Final` |
| `test` | `Teste` | `Test` |
| `evaluare` | `Teste` | `Evaluare` |
| `fisa` | `Fise` | `Fisa` |
| `proiect` | `Proiecte` | `Proiect` |
| `lectie` | `Lectii` | `Lectie` |
| `barem` | `Bareme` | `Barem` |

### School year

Always `YYYY-YYYY`, e.g. `2025-2026`. A single year (`2025`) is interpreted as the school year that starts in that year. If the teacher says only „anul 2025”, the agent confirms „anul școlar 2025-2026?”.

## Naming convention

```
{Tip}_{Materie}_{Clasa}_{An}_v{Versiune}.{ext}
```

Examples:

```
Planificare_Matematica_III_2025-2026_v1.pdf
Test_Initial_Matematica_III_2025-2026_v1.pdf
Test_Initial_Matematica_III_2025-2026_v2.pdf
Barem_Test_Initial_Matematica_III_2025-2026_v1.pdf
```

Rules:

- ASCII only in paths and filenames. Romanian diacritics are allowed inside the documents, not in the filenames.
- Never overwrite. A new version gets `_v2`, `_v3`, and so on.
- The original filename is preserved in metadata as `nume_original`.
- Generated documents keep their `.md` source next to the PDF, so edits do not require regenerating from scratch.

## Metadata sidecar

Every material has a `.meta.json` next to it, with the same base name:

```json
{
  "id": "2025-2026-iii-matematica-test_initial-v1",
  "titlu": "Test inițial — Matematica, clasa III, anul școlar 2025-2026",
  "tip": "test_initial",
  "clasa": "III",
  "materie": "Matematica",
  "an_scolar": "2025-2026",
  "status": "generat",
  "sursa": "generat",
  "nume_original": "",
  "folder": "Materiale/Generare/Clasa_III/Matematica/Teste",
  "fisiere": [
    {
      "nume": "Test_Initial_Matematica_III_2025-2026_v1.pdf",
      "hash_sha256": "...",
      "dimensiune_bytes": 48123
    }
  ],
  "data_adaugare": "2026-12-18T21:30:00",
  "versiune": 1,
  "note": "",
  "istoric": [
    {
      "data": "2026-12-18T21:30:00",
      "versiune": 1,
      "actiune": "adaugat",
      "detaliu": "Document generat."
    }
  ]
}
```

`status` is one of:

- `descarcat` — downloaded from the web, stored in `Gasite/`.
- `link` — known only by URL, not downloaded yet.
- `generat` — created by the assistant, stored in `Generare/`.

## `De_Aranjat` flow

This is the bridge between the teacher's manual downloads and the library.

1. The teacher downloads a file from didactic.ro (or anywhere) and drops it in `Materiale/De_Aranjat/`.
2. The teacher says: „Am pus un fișier în De_Aranjat, aranjează-l.”
3. The `aranjator` sub-agent reads the filename and content, infers class / subject / type / year.
4. If something is unclear, it asks the teacher.
5. `scripts/organize.py` moves the file, renames it, writes the `.meta.json`, and updates the catalog.
6. If the file is not a school material, it asks before filing it under `Altele`.

Automatic downloads use the same path: `scripts/download.py` saves into `De_Aranjat/`, then `aranjator` files it. One code path for both flows.

## Why the library is gitignored

- **Copyright.** Most materials on didactic.ro are uploaded by teachers and have no clear redistribution license.
- **Student data.** Tests, catalogs and attendance sheets can contain names.
- **Repository size.** PDFs and scans grow quickly.

The repository versions the workflow and the metadata schema, not the materials. Back up `Materiale/` separately (USB or cloud).

## Index

`Materiale/_index/catalog.json` is generated by `scripts/index.py` from every `.meta.json` file. It is the first thing the agent reads before searching the web: it answers „am deja asta?” instantly, avoids duplicate downloads, and works offline.

`Materiale/_index/istoric.md` is a plain-Romanian activity log the teacher can read.
