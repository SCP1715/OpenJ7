param(
    [Parameter(Mandatory = $true)]
    [string]$GeneratorPath,

    [Parameter(Mandatory = $true)]
    [string]$ValidatorPath,

    [string]$AssemblerPath,
    [string]$MacroPath
)

$ErrorActionPreference = 'Stop'
$enginePath = (Get-Process -Id $PID).Path
$GeneratorPath = (Resolve-Path -LiteralPath $GeneratorPath).Path
$ValidatorPath = (Resolve-Path -LiteralPath $ValidatorPath).Path
if ($AssemblerPath -and (Test-Path -LiteralPath $AssemblerPath)) {
    $AssemblerPath = (Resolve-Path -LiteralPath $AssemblerPath).Path
}
if ($MacroPath -and (Test-Path -LiteralPath $MacroPath)) {
    $MacroPath = (Resolve-Path -LiteralPath $MacroPath).Path
}
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) (
    'openj7-generator-test-' + [Guid]::NewGuid().ToString('N'))
$null = [System.IO.Directory]::CreateDirectory($tempRoot)
$listingPath = Join-Path $tempRoot 'fixture.lst'
$binPath = Join-Path $tempRoot 'fixture.bin'
$manifestPath = Join-Path $tempRoot 'manifest.json'
$utf8 = [System.Text.UTF8Encoding]::new($false, $true)
$listingEncoding = [System.Text.UTF8Encoding]::new($true, $true)
$binBytes = [byte[]]::new(64)
$binBytes[0] = 0
$binBytes[1] = 100
$binBytes[2] = 200
$binBytes[4] = 10
$binBytes[5] = 30
$binBytes[24] = 0x58
$binBytes[25] = 0x02
$binBytes[26] = 0xE8
$binBytes[27] = 0x03
[System.IO.File]::WriteAllBytes($binPath, $binBytes)

$baseListing = @'
  90:                   OPENJ7_AXIS PEDAL_AXIS, PEDAL_AXIS_START, PEDAL_AXIS_END, <Положение педали>, <percent>, u8, 1, 0
  91:                   OPENJ7_AXIS RPM_AXIS, RPM_AXIS_START, RPM_AXIS_END, <Обороты>, <rpm>, u16le, 1, 0
  92:                   OPENJ7_AXIS LOAD_AXIS, LOAD_AXIS_START, LOAD_AXIS_END, <Наполнение>, <mg/cycle>, u8, 1, 0
  100:                  OPENJ7_MAP1D CURVE, CURVE_START, CURVE_END, <Коэффициент педали>, <Sensors/Pedal>, u8, PEDAL_AXIS, <coefficient>, 0.5, 0, -
  110:                  OPENJ7_MAP2D GRID, GRID_START, GRID_END, <Топливная коррекция>, <Working modes/Fuel>, u8, RPM_AXIS, LOAD_AXIS, <coefficient>, 0.25, -1, -

SYMBOL                          TYPE     VALUE        LINE
PEDAL_AXIS_START                CODE     0000         15
PEDAL_AXIS_END                  CODE     0003         20
RPM_AXIS_START                  CODE     0018         15
RPM_AXIS_END                    CODE     001C         20
LOAD_AXIS_START                 CODE     0004         20
LOAD_AXIS_END                   CODE     0006         24
CURVE_START                     CODE     0008         20
CURVE_END                       CODE     000B         24
GRID_START                      CODE     0010         30
GRID_END                        CODE     0014         35
'@

function Write-Listing([string]$Text) {
    [System.IO.File]::WriteAllText($listingPath, $Text, $listingEncoding)
}

function Invoke-Generator([bool]$ShouldSucceed, [string]$CaseName) {
    $previousPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $output = & $enginePath -NoProfile -ExecutionPolicy Bypass -File $GeneratorPath `
        -ListingPath $listingPath -BinPath $binPath -Target 'test-fixture' `
        -OutputPath $manifestPath -ValidatorPath $ValidatorPath 2>&1
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = $previousPreference
    if (($exitCode -eq 0) -ne $ShouldSucceed) {
        throw "Test '$CaseName' failed (exit=$exitCode): $($output -join [Environment]::NewLine)"
    }
    "PASS $CaseName"
}

function Get-IHexBytes([string]$Path) {
    $result = @{}
    $baseAddress = 0
    foreach ($line in [System.IO.File]::ReadAllLines($Path)) {
        if ($line.Length -lt 11 -or $line[0] -ne ':') { continue }
        $count = [Convert]::ToInt32($line.Substring(1, 2), 16)
        $address = [Convert]::ToInt32($line.Substring(3, 4), 16)
        $recordType = [Convert]::ToInt32($line.Substring(7, 2), 16)
        if ($recordType -eq 4) {
            $baseAddress = [Convert]::ToInt32($line.Substring(9, 4), 16) * 65536
        }
        elseif ($recordType -eq 0) {
            for ($offset = 0; $offset -lt $count; $offset++) {
                $byte = [Convert]::ToByte($line.Substring(9 + 2 * $offset, 2), 16)
                $result[$baseAddress + $address + $offset] = $byte
            }
        }
    }
    return $result
}

try {
    Write-Listing $baseListing
    Invoke-Generator $true '1D and 2D declarations generate a valid manifest'
    $manifest = ConvertFrom-Json -InputObject ([System.IO.File]::ReadAllText($manifestPath, $utf8))
    if ($manifest.maps.Count -ne 2 -or $manifest.maps[0].address -ne '0x8' -or
        $manifest.maps[1].dimensions.x -ne 2 -or $manifest.maps[1].dimensions.y -ne 2 -or
        $manifest.maps[1].axes.y.values.Count -ne 2 -or
        $manifest.maps[1].axes.x.values[0] -ne 600 -or
        $manifest.maps[1].axes.x.values[1] -ne 1000) {
        throw ('Generated manifest does not preserve map addresses, dimensions, or axes: ' +
            (ConvertTo-Json -InputObject $manifest -Depth 10 -Compress))
    }
    'PASS manifest content and coordinates'

    Write-Listing ($baseListing -replace 'CURVE_END\s+CODE\s+000B', 'CURVE_END                     CODE     000A')
    Invoke-Generator $false 'data length mismatch rejected'

    $duplicateListing = $baseListing + "`r`n  120: OPENJ7_MAP1D CURVE, CURVE_START, CURVE_END, <Duplicate>, <Test>, u8, PEDAL_AXIS, <raw>, 1, 0, -`r`n"
    Write-Listing $duplicateListing
    Invoke-Generator $false 'duplicate map id rejected'

    $outOfBoundsListing = $baseListing -replace 'GRID_START\s+CODE\s+0010', 'GRID_START                     CODE     003E' `
        -replace 'GRID_END\s+CODE\s+0014', 'GRID_END                       CODE     0042'
    Write-Listing $outOfBoundsListing
    Invoke-Generator $false 'map range outside BIN rejected'

    $emptyListing = "SYMBOL                          TYPE     VALUE        LINE`r`n"
    Write-Listing $emptyListing
    Invoke-Generator $false 'missing declarations rejected'

    $missingListing = Join-Path $tempRoot 'missing.lst'
    $previousPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $null = & $enginePath -NoProfile -ExecutionPolicy Bypass -File $GeneratorPath `
        -ListingPath $missingListing -BinPath $binPath -Target 'test-fixture' `
        -OutputPath $manifestPath -ValidatorPath $ValidatorPath 2>&1
    $missingExit = $LASTEXITCODE
    $ErrorActionPreference = $previousPreference
    if ($missingExit -eq 0) { throw 'Missing listing was not rejected.' }
    'PASS missing listing rejected'

    if ($AssemblerPath -and $MacroPath -and (Test-Path -LiteralPath $AssemblerPath)) {
        $assemblerRoot = Join-Path $tempRoot 'asem'
        $null = [System.IO.Directory]::CreateDirectory($assemblerRoot)
        Copy-Item -LiteralPath $MacroPath -Destination (Join-Path $assemblerRoot 'openj7_calibration_macros.inc')
        $annotatedSource = @'
$NOMOD51
$PAGEWIDTH (255)
$INCLUDE (openj7_calibration_macros.inc)
CSEG AT 0
OPENJ7_AXIS PEDAL_AXIS, PEDAL_AXIS_START, PEDAL_AXIS_END, <Pedal>, <percent>, u8, 1, 0
DB 0,100,200
OPENJ7_AXIS_END PEDAL_AXIS_END
ORG 8
OPENJ7_MAP1D CURVE, CURVE_START, CURVE_END, <Curve>, <Test>, u8, PEDAL_AXIS, <coefficient>, 0.5, 0, -
DB 1,2,3
OPENJ7_MAP_END CURVE_END
ORG 16
OPENJ7_MAP2D GRID, GRID_START, GRID_END, <Grid>, <Test>, u8, LOAD_AXIS, LOAD_AXIS, <coefficient>, 1, 0, -
DB 4,5,6,7
OPENJ7_MAP_END GRID_END
ORG 32
OPENJ7_AXIS LOAD_AXIS, LOAD_AXIS_START, LOAD_AXIS_END, <Load>, <raw>, u8, 1, 0
DB 10,30
OPENJ7_AXIS_END LOAD_AXIS_END
END
'@
        $plainSource = @'
$NOMOD51
CSEG AT 0
DB 0,100,200
ORG 8
DB 1,2,3
ORG 16
DB 4,5,6,7
ORG 32
DB 10,30
END
'@
        [System.IO.File]::WriteAllText((Join-Path $assemblerRoot 'annotated.asm'), $annotatedSource, $utf8)
        [System.IO.File]::WriteAllText((Join-Path $assemblerRoot 'plain.asm'), $plainSource, $utf8)
        Push-Location $assemblerRoot
        try {
            & $AssemblerPath 'annotated.asm' 'annotated.hex' 'annotated.lst' | Out-Null
            if ($LASTEXITCODE -ne 0) { throw 'ASEM51 failed to assemble annotated fixture.' }
            & $AssemblerPath 'plain.asm' 'plain.hex' 'plain.lst' | Out-Null
            if ($LASTEXITCODE -ne 0) { throw 'ASEM51 failed to assemble baseline fixture.' }
            $annotatedBytes = Get-IHexBytes (Join-Path $assemblerRoot 'annotated.hex')
            $plainBytes = Get-IHexBytes (Join-Path $assemblerRoot 'plain.hex')
            if ($annotatedBytes.Count -ne $plainBytes.Count) {
                throw 'Annotation macros changed the number of emitted bytes.'
            }
            foreach ($address in $plainBytes.Keys) {
                if (-not $annotatedBytes.ContainsKey($address) -or
                    $annotatedBytes[$address] -ne $plainBytes[$address]) {
                    throw "Annotation macros changed BIN byte at 0x$('{0:X}' -f $address)."
                }
            }
            $assembledBin = [byte[]]::new(64)
            for ($index = 0; $index -lt $assembledBin.Length; $index++) {
                $assembledBin[$index] = 0xFF
            }
            foreach ($address in $annotatedBytes.Keys) {
                if ($address -lt $assembledBin.Length) {
                    $assembledBin[$address] = [byte]$annotatedBytes[$address]
                }
            }
            $assembledBinPath = Join-Path $assemblerRoot 'annotated.bin'
            $assembledManifestPath = Join-Path $assemblerRoot 'annotated.json'
            [System.IO.File]::WriteAllBytes($assembledBinPath, $assembledBin)
            $generatorOutput = & $enginePath -NoProfile -ExecutionPolicy Bypass -File $GeneratorPath `
                -ListingPath (Join-Path $assemblerRoot 'annotated.lst') `
                -BinPath $assembledBinPath -Target 'asem-fixture' `
                -OutputPath $assembledManifestPath -ValidatorPath $ValidatorPath 2>&1
            if ($LASTEXITCODE -ne 0) {
                throw "Generator rejected real ASEM51 listing: $($generatorOutput -join ' ')"
            }
            $assembledManifest = ConvertFrom-Json -InputObject `
                ([System.IO.File]::ReadAllText($assembledManifestPath, $utf8))
            if ($assembledManifest.maps.Count -ne 2 -or
                $assembledManifest.maps[0].address -ne '0x8' -or
                $assembledManifest.maps[0].dimensions.x -ne 3 -or
                $assembledManifest.maps[1].address -ne '0x10' -or
                $assembledManifest.maps[1].dimensions.x -ne 2 -or
                $assembledManifest.maps[1].dimensions.y -ne 2) {
                throw ('Generated manifest did not resolve symbols from real ASEM51 output: ' +
                    (ConvertTo-Json -InputObject $assembledManifest -Depth 10 -Compress))
            }
        }
        finally { Pop-Location }
        'PASS ASEM51 annotations emit no bytes'
        'PASS manifest generated from real ASEM51 listing'
    }
    else {
        'SKIP ASEM51 byte-identity check (assembler unavailable)'
    }
}
finally {
    $resolvedTempRoot = (Resolve-Path -LiteralPath $tempRoot).Path
    $resolvedTempPrefix = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
    if (-not $resolvedTempRoot.StartsWith($resolvedTempPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to remove test path outside temp directory: $resolvedTempRoot"
    }
    Remove-Item -LiteralPath $resolvedTempRoot -Recurse -Force
}
