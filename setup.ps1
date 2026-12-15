<#
.SYNOPSIS
  Sets up this PC to use the photo kit in this folder. Safe to run again:
  every step checks first and skips what is already done.

.DESCRIPTION
  1. Checks that the darktable nightly (5.7, darktable-dev) and its MCP
     program are installed.
  2. Makes darktable-mcp's own settings and cache folders.
  3. Registers the darktable MCP server with Claude Code for your user.
  4. Checks Python and the Pillow library (asks before installing Pillow).
  5. Writes CLAUDE.local.md with this PC's export folder (asks for it).
  6. Makes the inbox and work folders.
  7. Runs quick checks and prints a summary.

  It installs nothing else, changes no darktable settings, and never touches
  photos. It does not install darktable or Python for you.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\setup.ps1

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\setup.ps1 -ExportDir "Z:\Photos\Edits" -Yes
#>
[CmdletBinding()]
param(
  [string]$ExportDir,
  [string]$DarktableMcp = (Join-Path $env:ProgramFiles 'darktable-dev\bin\darktable-mcp.exe'),
  [switch]$SkipPillow,
  [switch]$Yes
)

# Continue, not Stop: Windows PowerShell 5.1 turns a native program's
# stderr into errors, which Stop would make fatal. Each step checks its own result.
$ErrorActionPreference = 'Continue'
$Root = $PSScriptRoot
$Problems = New-Object System.Collections.Generic.List[string]
$Done = New-Object System.Collections.Generic.List[string]

function Step($text) { Write-Host ""; Write-Host "== $text" -ForegroundColor Cyan }
function Ok($text) { Write-Host "   ok: $text" -ForegroundColor Green; $Done.Add($text) | Out-Null }
function Warn($text) { Write-Host "   !! $text" -ForegroundColor Yellow; $Problems.Add($text) | Out-Null }
function Ask($question) {
  if ($Yes) { return $true }
  $a = Read-Host "   $question [y/N]"
  return ($a -match '^(y|yes)$')
}
function Write-Utf8($path, $text) {
  [System.IO.File]::WriteAllText($path, $text, (New-Object System.Text.UTF8Encoding($false)))
}

Write-Host "Photo kit setup in $Root"

# 1. darktable and its MCP program -------------------------------------------
Step "darktable MCP program"
if (Test-Path -LiteralPath $DarktableMcp) {
  Ok "found $DarktableMcp"
} else {
  Warn "darktable-mcp.exe not found at $DarktableMcp"
  Write-Host "   Install the darktable nightly (5.7, installs as darktable-dev) from"
  Write-Host "   https://github.com/darktable-org/darktable/releases/tag/nightly"
  Write-Host "   or pass its location with -DarktableMcp. Then run this again."
  exit 1
}

# 2. darktable-mcp folders ------------------------------------------------------
Step "darktable-mcp settings and cache folders"
$ConfigDir = Join-Path $env:LOCALAPPDATA 'darktable-mcp'
$CacheDir = Join-Path $ConfigDir 'cache'
if (Test-Path -LiteralPath $CacheDir) {
  Ok "already there: $ConfigDir"
} else {
  New-Item -ItemType Directory -Force -Path $CacheDir | Out-Null
  Ok "made $ConfigDir"
}

# 3. Claude Code registration ---------------------------------------------------
Step "Claude Code: darktable MCP server"
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
  Warn "Claude Code (claude) is not on PATH. Install it and sign in, then run this again for this step."
} else {
  & claude mcp get darktable *> $null
  if ($LASTEXITCODE -eq 0) {
    Ok "darktable already registered (to change it: claude mcp remove darktable -s user, then run this again)"
  } else {
    & claude mcp add darktable -s user -- $DarktableMcp --core --configdir $ConfigDir --cachedir $CacheDir
    if ($LASTEXITCODE -eq 0) { Ok "registered darktable for your user" }
    else { Warn "claude mcp add failed (exit $LASTEXITCODE)" }
  }
}

# 4. Python and Pillow ----------------------------------------------------------
Step "Python and Pillow (for Instagram and share copies)"
$Py = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
  $Py = @('py')
} else {
  $cmd = Get-Command python -ErrorAction SilentlyContinue
  if ($cmd -and $cmd.Source -notlike '*\WindowsApps\*') { $Py = @('python') }
}
if (-not $Py) {
  Warn "Python not found. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again."
} else {
  $ver = & $Py[0] --version 2>&1
  Ok "Python: $ver"
  & $Py[0] -c "import PIL" *> $null
  if ($LASTEXITCODE -eq 0) {
    Ok "Pillow already installed"
  } elseif ($SkipPillow) {
    Warn "Pillow missing (skipped). Share commands will not work until: $($Py[0]) -m pip install --user pillow"
  } elseif (Ask "Pillow is missing. Install it now with '$($Py[0]) -m pip install --user pillow'?") {
    & $Py[0] -m pip install --user pillow
    if ($LASTEXITCODE -eq 0) { Ok "installed Pillow" } else { Warn "pip install pillow failed" }
  } else {
    Warn "Pillow not installed. Share commands need it."
  }
}

# 5. CLAUDE.local.md (this PC's export folder) --------------------------------
Step "This PC's export folder (CLAUDE.local.md)"
$Local = Join-Path $Root 'CLAUDE.local.md'
if (Test-Path -LiteralPath $Local) {
  Ok "CLAUDE.local.md already there; left as it is"
} else {
  if (-not $ExportDir) {
    $default = Join-Path $env:USERPROFILE 'Pictures\Edit\export'
    $ExportDir = Read-Host "   Folder for approved exports (Enter for $default)"
    if (-not $ExportDir) { $ExportDir = $default }
  }
  $text = @"
# This PC

- ``EXPORT_DIR = $ExportDir``
  (a mapped drive letter is more reliable than ``\\NAS\...`` for a NAS folder)
"@
  Write-Utf8 $Local $text
  Ok "wrote CLAUDE.local.md with EXPORT_DIR = $ExportDir"
  if (-not (Test-Path -LiteralPath $ExportDir)) {
    if (Ask "The folder $ExportDir does not exist yet. Make it now?") {
      New-Item -ItemType Directory -Force -Path $ExportDir | Out-Null
      Ok "made $ExportDir"
    } else {
      Warn "export folder does not exist yet: $ExportDir"
    }
  }
}

# 6. inbox and work -----------------------------------------------------------
Step "inbox and work folders"
foreach ($d in 'inbox', 'work') {
  $p = Join-Path $Root $d
  if (-not (Test-Path -LiteralPath $p)) { New-Item -ItemType Directory -Path $p | Out-Null }
}
Ok "inbox and work are ready"

# 7. Checks -------------------------------------------------------------------
Step "Checks"
if ($Py) {
  $presets = & $Py[0] (Join-Path $Root 'tools\photo_out.py') presets 2>&1
  if ($LASTEXITCODE -eq 0) { Ok "share script runs ($(@($presets).Count) presets)" }
  else { Warn "share script failed: $presets" }
}
if (Get-Command claude -ErrorAction SilentlyContinue) {
  $line = (& claude mcp list 2>&1) | Where-Object { $_ -match 'darktable' }
  if ($line) { Ok "claude mcp list: $line" } else { Warn "darktable not shown by claude mcp list" }
}

Write-Host ""
Write-Host "== Summary" -ForegroundColor Cyan
Write-Host "   Done: $($Done.Count)   Needs you: $($Problems.Count)"
foreach ($p in $Problems) { Write-Host "   - $p" -ForegroundColor Yellow }
Write-Host ""
Write-Host "   Start editing:  cd `"$Root`"  then  claude   (or  claude remote-control  for your phone)"
if ($Problems.Count -gt 0) { exit 2 } else { exit 0 }
