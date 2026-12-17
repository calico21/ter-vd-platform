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

switch ($Only) {
    "all" {
        Write-Host "[setup.ps1] Initializing all submodules recursively..."
        git submodule update --init --recursive
    }
    "vehicle-dynamics" {
        Write-Host "[setup.ps1] Initializing vehicle-dynamics and nested submodules (rclgd)..."
        git submodule update --init --recursive -- vehicle-dynamics
    }
    "ter-vd-lab" {
        Write-Host "[setup.ps1] Initializing ter-vd-lab..."
        git submodule update --init --recursive -- ter-vd-lab
    }
}

Write-Host "[setup.ps1] Current submodule status:"
git submodule status --recursive
