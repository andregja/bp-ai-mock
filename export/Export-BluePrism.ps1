<#
  Nattlig eksport: Blue Prism -> Git.  (MOCK – må tilpasses og verifiseres mot 7.4)

  Leser prosesser/objekter direkte fra databasen (BPAProcess.processxml) – én fil per element –
  og miljøvariabler fra BPAEnvironmentVar. Alternativt kan AutomateC.exe /export brukes per element.
  Kjøres som tjenestekonto med LESE-tilgang til BP-databasen (DEV).

  Verifiser tabell-/kolonnenavn og AutomateC-switcher i dokumentasjonen for 7.4:
  https://bpdocs.blueprism.com  ->  "Command line options"
#>
param(
  [string]$SqlServer = "bp-sql-dev",
  [string]$Database  = "BluePrism",
  [string]$Repo      = "D:\git\bp-robots"
)
$ErrorActionPreference = "Stop"
$raw = Join-Path $Repo "raw-export"
Remove-Item $raw -Recurse -Force -ErrorAction SilentlyContinue
New-Item $raw -ItemType Directory | Out-Null

# 1) Prosesser og objekter (ProcessType 'P' = prosess, 'O' = objekt)
$rows = Invoke-Sqlcmd -ServerInstance $SqlServer -Database $Database -MaxCharLength 50000000 -Query @"
SELECT name, ProcessType, processxml FROM BPAProcess
"@
foreach ($r in $rows) {
  $ext  = if ($r.ProcessType -eq 'O') { 'bpobject' } else { 'bpprocess' }
  $file = Join-Path $raw ("{0}.{1}" -f ($r.name -replace '[\\/:*?"<>|]', '_'), $ext)
  [IO.File]::WriteAllText($file, $r.processxml, [Text.UTF8Encoding]::new($false))
}

# Alternativ via AutomateC (per element):
#   & "C:\Program Files\Blue Prism Limited\Blue Prism Automate\AutomateC.exe" /sso /export "Faktura - Godkjenning"

# 2) Miljøvariabler
$env = @{ _kilde = "BPAEnvironmentVar ($SqlServer)" }
Invoke-Sqlcmd -ServerInstance $SqlServer -Database $Database -Query "SELECT name, value FROM BPAEnvironmentVar" |
  ForEach-Object { $env[$_.name] = $_.value }
$env | ConvertTo-Json | Set-Content (Join-Path $raw "miljovariabler.json") -Encoding UTF8

# 3) Rydd, valider, generer dokumentasjon, commit
Push-Location $Repo
try {
  python tools/bptools.py normalize
  python tools/bptools.py all
  git add src config docs
  if (git status --porcelain) {
    git commit -m ("Nattlig eksport {0:yyyy-MM-dd}" -f (Get-Date))
    git push
  }
} finally { Pop-Location }
