$ErrorActionPreference = "Stop"
$Remote = "https://github.com/3more102/vegacore.git"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git is not installed." }
if (-not (Test-Path ".git")) { git init }
git branch -M main
git add .
$staged = git diff --cached --name-only
if ($staged) { git commit -m "Initial VegaCore V2 release" }
try { $null = git remote get-url origin 2>$null; git remote set-url origin $Remote }
catch { git remote add origin $Remote }
git push -u origin main
