$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Invoke-RastaPython {
    & .\.venv\Scripts\python.exe @args
    if ($LASTEXITCODE) { throw 'Django command failed' }
}
if (-not (Test-Path .venv\Scripts\python.exe)) {
    uv venv --python 3.12
    if ($LASTEXITCODE) { throw 'Failed to create virtual environment' }
}
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
if ($LASTEXITCODE) { throw 'Failed to install dependencies' }
Invoke-RastaPython manage.py migrate
Invoke-RastaPython manage.py runserver 127.0.0.1:8765
