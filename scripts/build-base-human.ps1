<# Fresh private Base Human test ROM, matched fighter packages and offline checks. #>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^H[0-9]+[a-z]?$')]
    [string]$Version,
    [string]$BlenderPath = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $python = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
    $blender = (Resolve-Path -LiteralPath $BlenderPath).Path
    $node = (Get-Command node.exe -CommandType Application | Select-Object -First 1).Source
    $out = "artifacts/base-human/$Version-input"
    $result = "$out/$Version"
    if ((Test-Path -LiteralPath $out) -or (Test-Path -LiteralPath "artifacts/base-human/$Version")) {
        throw "Choose a fresh version. The $Version evidence is already present."
    }
    function Invoke-BaseHumanStep([string]$Step,[string[]]$Program) {
        & $python scripts/heavy_resource.py --timeout 1200 --task "Base Human $Version $Step" -- @Program
        if ($LASTEXITCODE -ne 0) { throw "Base Human $Step failed. Inspect $out." }
    }
    $scene = @($blender,'-b','-t','2','--factory-startup','--disable-autoexec','--python-exit-code','1','--python','scripts/base_human/scene.py','--')
    Invoke-BaseHumanStep 'shared actions' ($scene + @('library',"$out/shared"))
    Invoke-BaseHumanStep 'saved action fidelity' ($scene + @('compare',"$out/shared"))
    Invoke-BaseHumanStep 'fitted scenes' ($scene + @('fit',$out))
    Invoke-BaseHumanStep 'portraits' @($python,'scripts/base_human/review.py',$out)
    Invoke-BaseHumanStep 'build' @($python,'scripts/base_human/build.py',$out,$Version)
    Invoke-BaseHumanStep 'verify' @($python,'scripts/base_human/check.py',$out,$Version)
    Invoke-BaseHumanStep 'paired grips' @($python,'scripts/base_human/check.py',$out,$Version,'--paired')
    Invoke-BaseHumanStep 'viewer' @($python,'scripts/base_human/review.py',$out,$Version)
    Invoke-BaseHumanStep 'joins and arm clearance' @($python,'scripts/base_human/motion_checks.py',$result)
    Invoke-BaseHumanStep 'complete motion reel' @($python,'scripts/base_human/reel.py',$result)
    Invoke-BaseHumanStep 'viewer check' @($node,'scripts/base_human/test_viewer.cjs',"$result/index.html")
    Get-FileHash -LiteralPath "$result/BaseHuman-$Version-SRAM96.z64"
} finally {
    Pop-Location
}
