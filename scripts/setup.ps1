param(
    [ValidateSet("all", "vehicle-dynamics", "ter-vd-lab")]
    [string]$Only = "all"
)

$ErrorActionPreference = "Stop"
$HubRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $HubRoot

if (-not (Test-Path ".env") -and (Test-Path ".env.workspace.example")) {
    Copy-Item ".env.workspace.example" ".env"
    Write-Host "[setup.ps1] Created .env from .env.workspace.example"
}

function Clone-IfMissing($Name, $Url, $Branch, $Recursive) {
    $Target = Join-Path $HubRoot $Name
    if (Test-Path (Join-Path $Target ".git")) {
        Write-Host "[setup.ps1] $Name/ already exists (preserving local changes)."
        return
    }
    if ($Url -like "TODO_*") {
        Write-Host "[setup.ps1] $Name/ remote_url is '$Url'. Set remote_url in repos.json before cloning."
        return
    }
    if ($Recursive) {
        git clone --recurse-submodules -b $Branch $Url $Target
    } else {
        git clone -b $Branch $Url $Target
    }
}

if ($Only -eq "all" -or $Only -eq "vehicle-dynamics") {
    Clone-IfMissing "vehicle-dynamics" "https://github.com/calico21/ter27-vehicle-dynamics.git" "chore/godot-only-cleanup" $true
}
if ($Only -eq "all" -or $Only -eq "ter-vd-lab") {
    Clone-IfMissing "ter-vd-lab" "TODO_SET_REMOTE_URL" "main" $false
}
