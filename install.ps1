# Resume Skill installer (Windows PowerShell)
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\install.ps1

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "== 1/4 Check Python =="
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Host "python not found. Install Python 3.10+ and enable Add to PATH." -ForegroundColor Red
    exit 1
}
$ver = & python -c "import sys; print('.'.join(map(str, sys.version_info[:2])))"
if ([version]$ver -lt [version]"3.10") {
    Write-Host "Python $ver is too old; need 3.10+." -ForegroundColor Red
    exit 1
}
Write-Host "Python $ver OK"

Write-Host "== 2/4 Install Python packages =="
& python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }
& python -m pip install -r (Join-Path $root "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "dependency install failed" }
& python -c "import docx, fitz, playwright; print('core deps ok')"
if ($LASTEXITCODE -ne 0) { throw "dependency import failed" }

Write-Host "== 3/4 Check PDF renderer =="
$edge = @(
    "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ }
if ($edge) {
    Write-Host "Microsoft Edge OK (used for PDF)"
} else {
    Write-Host "Edge not found. Installing Playwright Chromium..." -ForegroundColor Yellow
    & python -m playwright install chromium
    if ($LASTEXITCODE -ne 0) { throw "Playwright Chromium install failed" }
    Write-Host "Playwright Chromium installed (renderer will fall back to it)."
}
$word = @(
    "C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE"
) | Where-Object { Test-Path $_ }
if ($word) {
    Write-Host "Microsoft Word OK (--verify-docx available)"
} else {
    Write-Host "Word not found; PDF/DOCX still work, only DOCX page check is skipped." -ForegroundColor Yellow
}

Write-Host "== 4/4 Run tests =="
& python (Join-Path $root "resume.py") doctor
if ($LASTEXITCODE -ne 0) { throw "doctor failed" }
& python (Join-Path $root "tests\run_fixtures.py")
if ($LASTEXITCODE -ne 0) { throw "fixtures test failed" }
& python (Join-Path $root "tests\run_confirm.py")
if ($LASTEXITCODE -ne 0) { throw "confirm test failed" }
& python (Join-Path $root "tests\run_layouts.py")
if ($LASTEXITCODE -ne 0) { throw "layouts test failed" }

Write-Host ""
Write-Host "Install complete." -ForegroundColor Green
Write-Host "Next steps:"
Write-Host "OpenCode edition: put this folder under your skills path;"
Write-Host "  add its parent folder to skills.paths in opencode.json."
Write-Host "CLI edition: python resume.py init --dest .\my-resume"
Write-Host "  then: python resume.py build --project .\my-resume --mode mentor --layout classic-2p"
Write-Host "Both: copy examples\demo-project as a safe test project first."
