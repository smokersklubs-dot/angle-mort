param(
    [string]$Workspace = (Join-Path $PSScriptRoot 'workspace-local'),
    [int]$Port = 8765,
    [switch]$NoBrowser
)
$ErrorActionPreference = 'Stop'
$studioPython = Get-Command py -ErrorAction SilentlyContinue
if ($studioPython) {
    $studioExecutable = $studioPython.Source
    $studioPrefix = @('-3')
} else {
    $studioPython = Get-Command python -ErrorAction SilentlyContinue
    if (-not $studioPython) { throw 'Python 3.10 minimum est requis. Voir README.md.' }
    $studioExecutable = $studioPython.Source
    $studioPrefix = @()
}
& $studioExecutable @studioPrefix -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else "Python 3.10 minimum")'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$studioArguments = @((Join-Path $PSScriptRoot 'studio.py'), 'serve', '--workspace', $Workspace, '--port', "$Port")
if (-not $NoBrowser) { $studioArguments += '--open' }
& $studioExecutable @studioPrefix @studioArguments
exit $LASTEXITCODE
