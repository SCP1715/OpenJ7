param(
    [Parameter(Mandatory = $true)]
    [string]$GeneratorPath,

    [Parameter(Mandatory = $true)]
    [string]$ValidatorPath
)

$ErrorActionPreference = 'Stop'
$enginePath = (Get-Process -Id $PID).Path
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) (
    'openj7-a2l-test-' + [Guid]::NewGuid().ToString('N'))
$null = [System.IO.Directory]::CreateDirectory($tempRoot)
$binPath = Join-Path $tempRoot 'fixture.bin'
$manifestPath = Join-Path $tempRoot 'manifest.json'
$a2lPath = Join-Path $tempRoot 'generated.a2l'
$utf8 = [System.Text.UTF8Encoding]::new($false, $true)

function New-Map([string]$Id, [string]$Storage, [string]$Address,
    [int]$X, [int]$Y, [object[]]$XValues, [object[]]$YValues,
    [double]$Scale, [double]$Offset) {
    return [pscustomobject]@{
        id = $Id
        label = "Calibration $Id"
        tree_path = 'Test/Maps'
        address = $Address
        storage = $Storage
        dimensions = [pscustomobject]@{ x = $X; y = $Y }
        axes = [pscustomobject]@{
            x = [pscustomobject]@{ label = 'Engine speed'; unit = 'rpm'; values = $XValues }
            y = [pscustomobject]@{ label = 'Load'; unit = '%'; values = $YValues }
        }
        value = [pscustomobject]@{ unit = 'coefficient'; scale = $Scale; offset = $Offset }
    }
}

function Write-Manifest($Manifest) {
    $json = ConvertTo-Json -InputObject $Manifest -Depth 16
    [System.IO.File]::WriteAllText($manifestPath, $json, $utf8)
}

function Invoke-Generator([bool]$ShouldSucceed, [string]$CaseName,
    [long]$TestAddressBase = 32768) {
    $previousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $output = & $enginePath -NoProfile -ExecutionPolicy Bypass -File $GeneratorPath `
        -ManifestPath $manifestPath -BinPath $binPath -OutputPath $a2lPath `
        -AddressBase $TestAddressBase -ValidatorPath $ValidatorPath 2>&1
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = $previousErrorActionPreference
    if (($exitCode -eq 0) -ne $ShouldSucceed) {
        throw "Test '$CaseName' failed (exit=$exitCode): $($output -join [Environment]::NewLine)"
    }
    "PASS $CaseName"
}

try {
    [System.IO.File]::WriteAllBytes($binPath, [byte[]](0..127))
    $manifest = [pscustomobject]@{
        schema_version = 1
        target = 'openj7-test-fixture'
        binary = [pscustomobject]@{
            expected_size = 128
            sha256 = (Get-FileHash -LiteralPath $binPath -Algorithm SHA256).Hash
        }
        maps = @(
            (New-Map 'pressure-map' 'u8' '0x10' 2 2 @(600, 1200) @(10, 90) 0.5 -1.0),
            (New-Map 'idle-curve' 'i16le' '0x20' 3 1 @(500, 1000, 1500) @(0) 0.25 2.0)
        )
    }
    Write-Manifest $manifest
    Invoke-Generator $true 'generates validated curve and map'
    $bytes = [System.IO.File]::ReadAllBytes($a2lPath)
    if ($bytes.Length -lt 3 -or $bytes[0] -ne 0xEF -or
        $bytes[1] -ne 0xBB -or $bytes[2] -ne 0xBF) {
        throw 'Generated A2L is missing its required UTF-8 BOM.'
    }
    $text = [System.Text.Encoding]::UTF8.GetString($bytes)
    $manifestHash = (Get-FileHash -LiteralPath $binPath -Algorithm SHA256).Hash
    foreach ($token in @(
        'BIN_SIZE=128',
        "BIN_SHA256=$manifestHash",
        'ADDRESS_BASE=0x8000',
        'ASAP2_VERSION 1 71',
        '/begin CHARACTERISTIC pressure_map',
        '/begin CHARACTERISTIC idle_curve',
        ' MAP 0x8010 ',
        ' CURVE 0x8020 ',
        '/begin FIX_AXIS_PAR_LIST',
        '"Engine speed"',
        'COEFFS 0 2 2 0 0 1',
        'BYTE_ORDER MSB_LAST'
    )) {
        if (-not $text.Contains($token)) { throw "Generated A2L lacks '$token'." }
    }
    'PASS A2L structure, offsets, axes, scaling, and UTF-8 BOM'

    $manifest.binary.sha256 = ('0' * 64)
    Write-Manifest $manifest
    Invoke-Generator $false 'rejects BIN identity mismatch'

    $manifest.binary.sha256 = (Get-FileHash -LiteralPath $binPath -Algorithm SHA256).Hash
    $manifest.maps += (New-Map 'second-endian-curve' 'u16be' '0x30' 2 1 @(1, 2) @(0) 1.0 0.0)
    Write-Manifest $manifest
    Invoke-Generator $false 'rejects mixed 16-bit endian module'

    $manifest.maps = @(
        (New-Map 'same-map' 'u8' '0x10' 2 2 @(1, 2) @(1, 2) 1.0 0.0),
        (New-Map 'same_map' 'u8' '0x20' 2 2 @(1, 2) @(1, 2) 1.0 0.0)
    )
    Write-Manifest $manifest
    Invoke-Generator $false 'rejects A2L identifier collisions'

    $manifest.maps = @(
        (New-Map 'overflow' 'u8' '0x10' 2 2 @(1, 2) @(1, 2) 1.0 0.0)
    )
    Write-Manifest $manifest
    Invoke-Generator $false 'rejects translated address overflow' 4294967280

    $manifest.maps[0] | Add-Member -NotePropertyName row_stride_bytes `
        -NotePropertyValue 3
    Write-Manifest $manifest
    Invoke-Generator $false 'rejects unsupported padded map rows'
}
finally {
    $resolvedTempRoot = (Resolve-Path -LiteralPath $tempRoot).Path
    $resolvedTempPrefix = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
    if (-not $resolvedTempRoot.StartsWith($resolvedTempPrefix,
        [StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to remove test path outside temp directory: $resolvedTempRoot"
    }
    Remove-Item -LiteralPath $resolvedTempRoot -Recurse -Force
}
