# Safe Windows upgrade

This package is based on the latest retrieved React/FastAPI archive, not the Streamlit prototype. Stop both development servers before copying. Do not delete or overwrite your current directory. The archive has no personal records or Python environment.

## Side-by-side upgrade (PowerShell)

Extract the ZIP into a new parent directory, for example `D:\PROJECTS\ResumeFit-Upgrade`, so that its contained directory is `ResumeFit-AI`. Run these commands after extraction:

```powershell
$old = 'D:\PROJECTS\ResumeFit-AI\ResumeFit-AI'
$new = 'D:\PROJECTS\ResumeFit-Upgrade\ResumeFit-AI'
$py = Join-Path $old '.venv\Scripts\python.exe'
Test-Path $py
Get-ChildItem "$old\data" -Filter *.db
& $py -m pip check
Set-Location $new
& $py backend\migrate.py "$old\data\portfolio.db"
& $py -m pytest -q tests
Set-Location "$new\frontend"
npm install
npm run build
```

Only run migration if the source is the correct database and the new `data\portfolio.db` does not exist. The migration uses SQLite's backup API, preserves IDs, and skips reimporting legacy rows when the source already has `studio_records`. The old database is never written by migration. Keep the original directory (and `.venv`) in place; do not move a Windows virtual environment. If dependencies are missing, inspect `backend/requirements.txt` and install only necessary packages into the existing environment, or create a separate environment if conflicts occur. Review `npm audit` rather than blindly applying forced major upgrades.

In one PowerShell terminal:

```powershell
Set-Location "$new\backend"
& $py -m uvicorn main:app --host 127.0.0.1 --port 8000
```

In a second terminal (redefine `$new` if necessary):

```powershell
Set-Location 'D:\PROJECTS\ResumeFit-Upgrade\ResumeFit-AI\frontend'
npm run dev
```

Open http://127.0.0.1:5173. Confirm all portfolio records, saved resumes, applications and comparisons are present. Generate a resume, confirm PDF text and page count, export DOCX, try AI wording with Ollama running, and confirm semantic matching has no fallback warning. Check both themes. Use My Portfolio > Backup to export the active application data. Treat JSON and SQLite snapshots as private. Rollback: stop the new servers and restart the untouched old project. Any new changes in the upgraded database will not automatically sync back to the original.

## Existing-folder upgrade alternative

Use only after backing up the entire original project or retaining the original source and an independent copy of `data` while servers are stopped. Extract this ZIP separately (never directly over the working folder). From the extracted `ResumeFit-AI` folder copy `backend`, `frontend`, `tests`, `.github` and the root documentation/configuration/startup files into the existing project; do not delete or overwrite `data` or `.venv`. This correction retains the current database schema and uses existing startup initialization. No legacy migration is needed when the current database stays in its original place. Do not use robocopy /MIR or /PURGE. Run `python -m pytest -q tests` from the project root, then `cd frontend`, `npm ci`, `npm run build`, `npm audit`. If a test/build fails, stop and keep the backup; do not proceed to use the upgraded application with live records until it passes. Start the backend and frontend using the commands above (use the original project path for an in-place upgrade). Verify existing records and both models. If rolling back, restore the saved source and, if needed, the independent database backup after stopping servers; new records created after the backup would be lost if restoring that database.

## Latest correction acceptance

For the existing installation that already ran the previous 16-test package, keep its `.venv` and `data` directories in place. The latest source needs no additional Python or npm dependencies and no new schema migration. With both servers stopped, copy the updated `backend`, `frontend`, `tests`, `benchmarks`, `.github`, and root documentation/configuration files from the extracted archive after making an independent backup. Do not overwrite the existing database. Then run from the root:

```powershell
python -m pip check
python -m pytest -q tests
python benchmarks/run.py
cd frontend
npm ci
npm run build
npm audit
```

Expected backend results: 32 passed; 8/8 synthetic matching expectations. Start the servers only after the local build succeeds. Verify the six changed areas: paste an unlabeled company/role job description, check evidence-based suggestions, try summary-only AI wording and inspect the review/provider, try moving projects before skills using safe controls, open Career prep, and confirm saved records remain. These targeted checks are not a requirement to repeat the entire original 108-item checklist.
