param(
    [string]$SdccPath = 'C:\Program Files\SDCC\bin\sdcc.exe',
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build-int6-vector-bridge-smoke')
)

$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $SdccPath -PathType Leaf)) {
    throw "SDCC compiler not found: $SdccPath"
}
$sdccBin = Split-Path -Parent $SdccPath
$assemblerPath = Join-Path $sdccBin 'sdas8051.exe'
$simulatorPath = Join-Path $sdccBin 's51.exe'
foreach ($tool in @($assemblerPath, $simulatorPath)) {
    if (-not (Test-Path -LiteralPath $tool -PathType Leaf)) {
        throw "SDCC MCS-51 tool not found: $tool"
    }
}

$sourceRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$includeDirectory = Join-Path $sourceRoot 'include'
$configurationIncludeDirectory = Join-Path $sourceRoot 'cfg'
$outputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null

$objects = @(
    @{ Source = 'tests\int6_vector_bridge_c509_smoke.c'; Name = 'bridge_smoke' },
    @{ Source = 'src\int6_vector_c509.c'; Name = 'vector' },
    @{ Source = 'src\c509_startup_sdcc.c'; Name = 'startup' },
    @{ Source = 'src\c509_idata_symbols.c'; Name = 'idata_symbols' }
)
foreach ($item in $objects) {
    $sourcePath = Join-Path $sourceRoot $item.Source
    $objectPath = Join-Path $outputDirectory ($item.Name + '.rel')
    & $SdccPath -mmcs51 --model-large --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
        -c -o $objectPath $sourcePath
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $objectPath -PathType Leaf)) {
        throw "SDCC failed to compile the vector bridge smoke source: $($item.Source)"
    }
}

$crtObject = Join-Path $outputDirectory 'crtstart.rel'
$crtSource = Join-Path $sourceRoot 'src\c509_crtstart_sdcc.asm'
$vectorObject = Join-Path $outputDirectory 'vector_bridge.rel'
$vectorSource = Join-Path $sourceRoot 'src\int6_vector_c509_sdcc.asm'
foreach ($assembly in @(@($crtSource, $crtObject),
        @($vectorSource, $vectorObject))) {
    & $assemblerPath -plosgff $assembly[1] $assembly[0]
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $assembly[1] -PathType Leaf)) {
        throw "SDCC failed to assemble target startup/vector source: $($assembly[0])"
    }
}

$imagePath = Join-Path $outputDirectory 'int6_vector_bridge_c509_smoke.ihx'
& $SdccPath -mmcs51 --model-large --xram-loc 0xF800 --xram-size 0x0800 `
    -o $imagePath $crtObject $vectorObject `
    (Join-Path $outputDirectory 'bridge_smoke.rel') `
    (Join-Path $outputDirectory 'vector.rel') `
    (Join-Path $outputDirectory 'startup.rel')
if ($LASTEXITCODE -ne 0 -or
    -not (Test-Path -LiteralPath $imagePath -PathType Leaf)) {
    throw "SDCC failed to link the focused vector-bridge image ($LASTEXITCODE)."
}

$listingPath = Join-Path $outputDirectory 'bridge_smoke.rst'
$listing = [System.IO.File]::ReadAllText($listingPath)
if ($listing -notmatch '(?im)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:') {
    throw 'SDCC did not expose the bridge-smoke exit address.'
}
$exitAddress = [Convert]::ToUInt32($Matches[1], 16)
$commands = @(
    ('break 0x{0:X4}' -f $exitAddress)
    'run'
    'dump xram 0xFA00 0xFA08'
    'dump sfr 0x81 0x81'
    'quit'
) -join "`n"
Push-Location $outputDirectory
try {
    $simulatorOutput = $commands | & $simulatorPath -c - -q `
        (Split-Path -Leaf $imagePath) 2>&1 | Out-String
    $simulatorExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($simulatorExitCode -ne 0) {
    throw "uCsim failed to execute the vector-bridge smoke:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0xfa00\s+01\s+64\s+00\s+38\s+00\s+64\s+00\s+39\b' -or
    $simulatorOutput -notmatch '(?im)^0xfa08\s+1b\b') {
    throw "Vector bridge did not pass/restore bank-3 R4:R7 correctly:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0x81 SP:.*0x90\b') {
    throw "Vector bridge did not return to the C509 startup SP:`n$simulatorOutput"
}
Write-Output 'C509 vector bridge live-interval capture and register restoration passed.'
Write-Output "Diagnostic Intel HEX: $imagePath"
