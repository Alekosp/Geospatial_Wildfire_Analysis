# Runs notebooks 01-03 for one fire and saves copies with all outputs in runs\<fire>\.
# The notebooks themselves keep their Ziria outputs.
# Usage (from the repository folder):  .\run_fire.ps1 evia
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("ziria", "attica", "evia")]
    [string]$Fire
)

$notebooks = @(
    "01_Sentinel2_NBR_Extraction.ipynb",
    "02_Burn_Area_Vectorization.ipynb",
    "03_Infrastructure_Damage_Assessment.ipynb"
)
$outDir = Join-Path "runs" $Fire
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$env:FIRE = $Fire
try {
    foreach ($nb in $notebooks) {
        Write-Host "Running $nb for $Fire ..."
        & .\.venv\Scripts\jupyter.exe nbconvert --to notebook --execute $nb `
            --output-dir $outDir --ExecutePreprocessor.timeout=-1
        if ($LASTEXITCODE -ne 0) { throw "Stopped: $nb failed." }
    }
    Write-Host "Done. Executed notebooks are in $outDir"
}
finally {
    Remove-Item Env:FIRE -ErrorAction SilentlyContinue
}
