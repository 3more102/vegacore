# Upload VegaCore to GitHub

Target repository: `https://github.com/3more102/vegacore`

## Linux / macOS / WSL

```bash
cd vegacore
bash push_to_github.sh
```

## Windows PowerShell

```powershell
cd vegacore
powershell -ExecutionPolicy Bypass -File .\push_to_github.ps1
```

The scripts initialize Git if needed, create the `main` branch, commit the repository, configure the target remote, and push. GitHub may ask you to authenticate the first time.

## Manual commands

```bash
git init
git branch -M main
git add .
git commit -m "Initial VegaCore V2 release"
git remote add origin https://github.com/3more102/vegacore.git
git push -u origin main
```

Do not upload the ZIP itself as the repository contents. Extract it first, then push the extracted project tree.
