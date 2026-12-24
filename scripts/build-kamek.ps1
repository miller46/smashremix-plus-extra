<# Assemble and verify the checked-in Kamek fighter using the private build tree. #>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^K[0-9]+[a-z]?$')]
    [string]$Version,
    [switch]$Refresh,
    [switch]$Preview
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $python = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
    function Invoke-KamekJob([string]$Program, [string]$Target) {
        & $python scripts/heavy_resource.py --timeout 1800 --task "Kamek $Program $Target" -- $python -B -u "scripts/kamek/$Program.py" $Target
        if ($LASTEXITCODE -ne 0) { throw "Kamek $Program $Target failed" }
    }
    if (Test-Path -LiteralPath "artifacts/kamek/$Version") {
        throw "The $Version folder already exists. Keep that build and choose a new version."
    }
    if ($Refresh -or !(Test-Path -LiteralPath 'artifacts/kamek/workspace/character_appender.py')) {
        Invoke-KamekJob build prepare
    }
    Invoke-KamekJob build $Version
    Invoke-KamekJob check $Version
    if ($Preview) { Invoke-KamekJob preview $Version }
    Get-FileHash -LiteralPath "artifacts/kamek/$Version/KAMEK-$Version-SRAM32.z64"
} finally {
    Pop-Location
}
