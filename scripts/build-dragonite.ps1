<# Assemble and verify the checked-in Dragonite fighter using the private build tree. #>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^D[0-9]+[a-z]?$')]
    [string]$Version,
    [switch]$Refresh,
    [switch]$Preview
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $python = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
    function Invoke-DragoniteJob([string]$Program, [string]$Target) {
        & $python scripts/heavy_resource.py --timeout 1800 --task "Dragonite $Program $Target" -- $python -B -u "scripts/dragonite/stadium/$Program.py" $Target
        if ($LASTEXITCODE -ne 0) { throw "Dragonite $Program $Target failed" }
    }
    if (Test-Path -LiteralPath "artifacts/dragonite/stadium/$Version") {
        throw "The $Version folder already exists. Keep that build and choose a new version."
    }
    if ($Refresh -or !(Test-Path -LiteralPath 'artifacts/dragonite/stadium/workspace/character_appender.py')) {
        Invoke-DragoniteJob build prepare
    }
    Invoke-DragoniteJob build $Version
    Invoke-DragoniteJob size $Version
    Invoke-DragoniteJob flight $Version
    Invoke-DragoniteJob check $Version
    Invoke-DragoniteJob contact $Version
    Invoke-DragoniteJob reach $Version
    Invoke-DragoniteJob release $Version
    if ($Preview) {
        Invoke-DragoniteJob preview $Version
        Invoke-DragoniteJob reel $Version
        Invoke-DragoniteJob transitions $Version
        if (Test-Path -LiteralPath 'artifacts/dragonite/stadium/D6/index.html') {
            Invoke-DragoniteJob polish $Version
        }
        & $python scripts/heavy_resource.py --timeout 1800 --task "Dragonite player $Version" -- node scripts/dragonite/stadium/player_test.cjs $Version
        if ($LASTEXITCODE -ne 0) { throw "Dragonite player $Version failed" }
    }
    Get-FileHash -LiteralPath "artifacts/dragonite/stadium/$Version/DRAGONITE-$Version-SRAM32.z64"
} finally {
    Pop-Location
}
