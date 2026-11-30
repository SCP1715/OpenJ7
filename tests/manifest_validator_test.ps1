param(
    [Parameter(Mandatory = $true)]
    [string]$ValidatorPath
)

$ErrorActionPreference = 'Stop'
$enginePath = (Get-Process -Id $PID).Path
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) (
    'openj7-manifest-test-' + [Guid]::NewGuid().ToString('N'))
$null = [System.IO.Directory]::CreateDirectory($tempRoot)
$binPath = Join-Path $tempRoot 'fixture.bin'
$manifestPath = Join-Path $tempRoot 'manifest.json'
$utf8 = [System.Text.UTF8Encoding]::new($false, $true)
$binBytes = [byte[]](0..63)
[System.IO.File]::WriteAllBytes($binPath, $binBytes)
$binHash = (Get-FileHash -LiteralPath $binPath -Algorithm SHA256).Hash

function Write-TestManifest($Manifest) {
    $json = ConvertTo-Json -InputObject $Manifest -Depth 12
    [System.IO.File]::WriteAllText($manifestPath, $json, $utf8)
}

function Invoke-Validator([bool]$ShouldSucceed, [string]$CaseName) {
    $previousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $output = & $enginePath -NoProfile -ExecutionPolicy Bypass -File $ValidatorPath `
        -ManifestPath $manifestPath -BinPath $binPath 2>&1
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = $previousErrorActionPreference
    if (($exitCode -eq 0) -ne $ShouldSucceed) {
        throw "Test '$CaseName' failed (exit=$exitCode): $($output -join [Environment]::NewLine)"
    }
    "PASS $CaseName"
}

function New-TestMap([string]$Id, [int]$Address) {
    return [pscustomobject]@{
        id = $Id
        label = "Test $Id"
        tree_path = 'Test/Maps'
        address = ('0x{0:X}' -f $Address)
        storage = 'u8'
        dimensions = [pscustomobject]@{ x = 2; y = 2 }
        axes = [pscustomobject]@{
            x = [pscustomobject]@{ label = 'RPM'; unit = 'rpm'; values = @(1000, 2000) }
            y = [pscustomobject]@{ label = 'Load'; unit = '%'; values = @(10, 90) }
        }
        value = [pscustomobject]@{ unit = 'coefficient'; scale = 0.5; offset = 0.0 }
    }
}

try {
    $manifest = [pscustomobject]@{
        schema_version = 1
        target = 'synthetic-test-fixture'
        binary = [pscustomobject]@{ expected_size = 64; sha256 = $binHash }
        maps = @((New-TestMap 'map-a' 8))
    }
    Write-TestManifest $manifest
    Invoke-Validator $true 'valid map and BIN bounds'

    $manifest.maps[0].axes.y.values = @(10)
    Write-TestManifest $manifest
    Invoke-Validator $false 'axis count mismatch'

    $manifest.maps[0] = New-TestMap 'map-a' 63
    Write-TestManifest $manifest
    Invoke-Validator $false 'map extends past BIN'

    $manifest.maps = @((New-TestMap 'map-a' 8), (New-TestMap 'map-b' 10))
    Write-TestManifest $manifest
    Invoke-Validator $false 'undeclared overlapping maps'

    $manifest.maps[0] | Add-Member -NotePropertyName overlay_group `
        -NotePropertyValue 'alternate-view' -Force
    $manifest.maps[1] | Add-Member -NotePropertyName overlay_group `
        -NotePropertyValue 'alternate-view' -Force
    Write-TestManifest $manifest
    Invoke-Validator $true 'declared alternate-view overlay'
}
finally {
    $resolvedTempRoot = (Resolve-Path -LiteralPath $tempRoot).Path
    $resolvedTempPrefix = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
    if (-not $resolvedTempRoot.StartsWith($resolvedTempPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to remove test path outside temp directory: $resolvedTempRoot"
    }
    Remove-Item -LiteralPath $resolvedTempRoot -Recurse -Force
}
