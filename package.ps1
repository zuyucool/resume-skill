# Package Resume Skill into two editions (no real resume / PII)
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\package.ps1

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$stage = Join-Path $env:TEMP "resume-skill-package"
$dist = Join-Path $root "dist"

Write-Host "== Clean staging =="
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force -Path $dist | Out-Null

function Copy-Skill([string]$dest) {
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    robocopy $root $dest /E `
      /XD "$root\_archive" "$root\_drafts" "$root\dist" "$root\tests\.tmp" "__pycache__" "_audit" `
      /XF "*.pyc" "qc.json" "qc-*.json" | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy failed: $LASTEXITCODE" }
}

function New-Zip([string]$source, [string]$zip) {
    if (Test-Path $zip) { Remove-Item $zip -Force }
    Compress-Archive -Path (Join-Path $source "*") -DestinationPath $zip -Force
}

# OpenCode edition: full skill + SKILL.md + install-opencode
$oc = Join-Path $stage "opencode"
Copy-Skill (Join-Path $oc "resume")
Copy-Item (Join-Path $root "examples\demo-project") (Join-Path $oc "demo-project") -Recurse -Force
if (Test-Path (Join-Path $root "dist\resume-skill-manual.pdf")) {
    Copy-Item (Join-Path $root "dist\resume-skill-manual.pdf") (Join-Path $oc "manual.pdf") -Force
}
if (Test-Path (Join-Path $root "dist\resume-skill-manual-en.pdf")) {
    Copy-Item (Join-Path $root "dist\resume-skill-manual-en.pdf") (Join-Path $oc "manual-en.pdf") -Force
}
New-Zip $oc (Join-Path $dist "resume-opencode.zip")

# CLI edition: same core, no SKILL.md / no OpenCode install doc
$cli = Join-Path $stage "cli"
Copy-Skill (Join-Path $cli "resume-cli")
Copy-Item (Join-Path $root "examples\demo-project") (Join-Path $cli "demo-project") -Recurse -Force
Remove-Item (Join-Path $cli "resume-cli\SKILL.md") -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path $cli "resume-cli\INSTALL-opencode.md") -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path $cli "resume-cli\INSTALL.md") -Force -ErrorAction SilentlyContinue
if (Test-Path (Join-Path $root "dist\resume-skill-manual.pdf")) {
    Copy-Item (Join-Path $root "dist\resume-skill-manual.pdf") (Join-Path $cli "manual.pdf") -Force
}
if (Test-Path (Join-Path $root "dist\resume-skill-manual-en.pdf")) {
    Copy-Item (Join-Path $root "dist\resume-skill-manual-en.pdf") (Join-Path $cli "manual-en.pdf") -Force
}
New-Zip $cli (Join-Path $dist "resume-cli.zip")

Write-Host ""
Write-Host "Done:" -ForegroundColor Green
Write-Host "  $dist\resume-opencode.zip"
Write-Host "  $dist\resume-cli.zip"
Write-Host "Includes: skill + demo-project (fake data)"
Write-Host "Excludes: real resume, photo, phone, _archive, _drafts"
