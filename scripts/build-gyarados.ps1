<# Assemble and verify the checked-in Gyarados fighter using the private build tree. #>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^G[0-9]+[a-z]?$')]
    [string]$Version,
    [switch]$Refresh,
    [switch]$Preview
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $python = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
    function Invoke-GyaradosJob([string]$Program, [string]$Target) {
        & $python scripts/heavy_resource.py --timeout 1800 --task "Gyarados $Program $Target" -- $python -B -u "scripts/gyarados/stadium/$Program.py" $Target
        if ($LASTEXITCODE -ne 0) { throw "Gyarados $Program $Target failed" }
    }
    if (Test-Path -LiteralPath "artifacts/gyarados/stadium/$Version") {
        throw "The $Version folder already exists. Keep that build and choose a new version."
    }
    if ($Refresh -or !(Test-Path -LiteralPath 'artifacts/gyarados/stadium/workspace/character_appender.py')) {
        Invoke-GyaradosJob build prepare
    }
    Invoke-GyaradosJob build $Version
    $viewer = @()
    if ($Preview) { $viewer += '--preview' }
    & $python scripts/heavy_resource.py --timeout 1800 --task "Gyarados verification $Version" -- $python -B -u scripts/gyarados/stadium/verify.py $Version @viewer
    if ($LASTEXITCODE -ne 0) { throw "Gyarados verification failed. See the individual logs in $Version." }
    Get-FileHash -LiteralPath "artifacts/gyarados/stadium/$Version/GYARADOS-$Version-SRAM32.z64"
} finally {
    Pop-Location
}
