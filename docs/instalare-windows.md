# Windows setup

This guide is for the person who installs the workflow on the teacher's Windows laptop. The teacher only needs to open OpenCode and type in Romanian after this one-time setup.

## Requirements

- Windows 10 or 11
- [Git for Windows](https://git-scm.com/download/win)
- [Python 3.11 or newer](https://www.python.org/downloads/windows/) — tick **“Add python.exe to PATH”** during installation
- [OpenCode Desktop](https://opencode.ai)
- Microsoft Edge (preinstalled on Windows 10/11) or Google Chrome — used to print PDFs
- Internet access for search and for the first setup (Python package install)

No LaTeX, Pandoc, Node.js or database is required.

## 1. Install the prerequisites

1. Install Git for Windows with the default options.
2. Install Python. On the first installer screen, tick **Add python.exe to PATH**. Verify in a new PowerShell window:

   ```powershell
   python --version
   git --version
   ```

   Both commands should print a version.

3. Install OpenCode Desktop.

## 2. Get the repository

Clone it into a normal folder, for example `C:\TeacherWorkflow`:

```powershell
cd C:\
git clone <repository-url> TeacherWorkflow
cd TeacherWorkflow
```

If you received a ZIP instead, extract it and open PowerShell in that folder.

## 3. Run the setup script

From the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

The script:

1. checks Python;
2. installs the `Markdown` package for the current user;
3. creates the `Materiale/` folder tree;
4. asks for the teacher's name, school and town, and writes `config.local.json`;
5. checks whether Microsoft Edge is available.

It is safe to run again later.

If PowerShell blocks the script, the `-ExecutionPolicy Bypass` part above handles it for that one run. You do not need to change the machine-wide policy.

## 4. Open the project in OpenCode

1. Start OpenCode Desktop.
2. Open `C:\TeacherWorkflow` as the project folder.
3. The default agent is **`profesor`**. If another agent is selected, pick `profesor` from the agent menu.
4. Ask in Romanian:

   > Caută o planificare calendaristică la matematică pentru clasa a III-a, anul 2025-2026.

## 5. Check the installation

Useful first requests:

- „Caută un test de evaluare inițială la matematică pentru clasa a II-a.”
- „Ce materiale am la clasa a III-a?”
- „Ajutor.”

If the assistant answers in Romanian and returns links or a short catalog table, the setup works.

## 6. Configure the teacher's details

`setup.ps1` asks for the name, school and town once. If you skipped it, or want to change it later, edit `config.local.json` in Notepad:

```json
{
  "profesor": "Nume Prenume",
  "scoala": "Școala Gimnazială ...",
  "localitate": "...",
  "an_scolar": "",
  "limba": "ro"
}
```

Leave `an_scolar` empty to use the current school year.

## Updating the workflow

```powershell
cd C:\TeacherWorkflow
git pull
powershell -ExecutionPolicy Bypass -File setup.ps1
```

`Materiale/` and `config.local.json` are gitignored, so `git pull` does not touch the teacher's materials or settings.

## Moving to another laptop

Copy or clone the repository, then copy these two items from the old laptop:

- the entire `Materiale/` folder;
- `config.local.json`.

Run `setup.ps1` on the new laptop once.

## Backup

`Materiale/` is **not** stored in Git. Back it up regularly to a USB drive or OneDrive/Google Drive. Copying the whole `Materiale/` folder and `config.local.json` is enough.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `python` is not recognized | Reinstall Python and tick “Add python.exe to PATH”, or run `py -3` instead. The agents expect `python`, so the PATH option is preferred. |
| `pip` fails | Run `python -m pip install --user Markdown` manually. |
| “Lipsește pachetul Python 'Markdown'” | Run `python -m pip install --user -r requirements.txt`. |
| PDF generation fails | Check that Microsoft Edge or Chrome is installed. In an emergency, `python scripts/render.py --html-only ...` writes an HTML file that can be printed from the browser. |
| Diacritics look wrong in a PDF | Update Edge/Chrome. The stylesheet uses Segoe UI; if it is missing, install the Romanian language pack or use DejaVu Sans. |
| A permission prompt appears | Allow the action. The workflow only writes inside the project folder and reads the Downloads folder for manual downloads. |
| `setup.ps1` is blocked | Run it with `powershell -ExecutionPolicy Bypass -File setup.ps1`. |
| didactic.ro download does not start | The site requires a login and disallows automated downloads. The assistant opens the page; the teacher clicks “Descarcă”, then says „gata”. |
| A scanned PDF cannot be read | The assistant asks for the class/subject/type. Add the details in the filename or tell the assistant. |
| OpenCode does not use the `profesor` agent | Check that `opencode.jsonc` has `"default_agent": "profesor"` and that `.opencode/agents/profesor.md` exists. Use `/reload` if needed. |

## Uninstall

Delete the repository folder. Nothing is installed system-wide except the `Markdown` Python package and the user-level `config.local.json` inside the folder.
