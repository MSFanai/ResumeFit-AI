$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path '.venv\Scripts\python.exe')) { throw 'Create the virtual environment and install requirements first. See README.' }
if (!(Test-Path 'frontend\node_modules')) { throw 'Run npm install inside frontend first.' }
Start-Process powershell -ArgumentList '-NoExit','-Command',"Set-Location '$PSScriptRoot\backend'; & '$PSScriptRoot\.venv\Scripts\python.exe' -m uvicorn main:app --host 127.0.0.1 --port 8000"
Set-Location frontend
npm run dev
