param(
    [string]$SdccPath = 'C:\Program Files\SDCC\bin\sdcc.exe',
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build-mcs51-int6-runtime-smoke')
)

$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $SdccPath -PathType Leaf)) {
    throw "SDCC compiler not found: $SdccPath"
}
$sdccBin = Split-Path -Parent $SdccPath
$env:Path = "$sdccBin;$env:Path"
$runtimeLibraryDirectory = [System.IO.Path]::GetFullPath(
    (Join-Path $sdccBin '..\lib\large-stack-auto'))
$simulatorPath = Join-Path $sdccBin 's51.exe'
$assemblerPath = Join-Path $sdccBin 'sdas8051.exe'
if (-not (Test-Path -LiteralPath $simulatorPath -PathType Leaf)) {
    throw "uCsim simulator not found: $simulatorPath"
}
if (-not (Test-Path -LiteralPath $assemblerPath -PathType Leaf)) {
    throw "SDCC MCS-51 assembler not found: $assemblerPath"
}
if (-not (Test-Path -LiteralPath (Join-Path $runtimeLibraryDirectory 'mcs51.lib') -PathType Leaf)) {
    throw "SDCC large xstack-auto libraries not found: $runtimeLibraryDirectory"
}

$sourceRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$includeDirectory = Join-Path $sourceRoot 'include'
$configurationIncludeDirectory = Join-Path $sourceRoot 'cfg'
$outputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null

$sources = @(
    'tests\int6_runtime_context_c509_smoke.c',
    'src\ccu_compare_c509.c',
    'src\ccu_event_schedule.c',
    'src\ccu_event_value.c',
    'src\int6_capture_window.c',
    'src\int6_cc1_capture.c',
    'src\int6_cc1_capture_c509.c',
    'src\int6_cmu_event_c509.c',
    'src\int6_common_state.c',
    'src\int6_common_state_c509.c',
    'src\int6_event_counter.c',
    'src\int6_event_counter_c509.c',
    'src\int6_event_runtime.c',
    'src\int6_event_runtime_c509.c',
    'src\int6_ignition_slot.c',
    'src\int6_ignition_slot_c509.c',
    'src\int6_knock_sample.c',
    'src\int6_knock_sample_c509.c',
    'src\int6_phase_decision.c',
    'src\int6_phase_entry.c',
    'src\int6_phase_interval.c',
    'src\int6_phase_machine.c',
    'src\int6_phase_recovery.c',
    'src\int6_phase_recovery_c509.c',
    'src\int6_runtime_context.c',
    'src\int6_runtime_context_c509.c',
    'src\timer0_event.c',
    'src\timer0_event_c509.c',
    'src\c509_idata_symbols.c'
)

$objects = [System.Collections.Generic.List[string]]::new()
foreach ($relativeSource in $sources) {
    $source = Join-Path $sourceRoot $relativeSource
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "INT6 smoke source not found: $source"
    }
    $name = [System.IO.Path]::GetFileNameWithoutExtension($relativeSource)
    $object = Join-Path $outputDirectory "${name}_xstack.rel"
    if (-not (Test-Path -LiteralPath $object -PathType Leaf) -or
        (Get-Item -LiteralPath $source).LastWriteTimeUtc -gt
        (Get-Item -LiteralPath $object).LastWriteTimeUtc) {
        & $SdccPath -mmcs51 --model-large --stack-auto --xstack `
            --xstack-loc 0xFC00 --std-c11 `
            -I $includeDirectory -I $configurationIncludeDirectory -c -o $object $source
        if ($LASTEXITCODE -ne 0 -or
            -not (Test-Path -LiteralPath $object -PathType Leaf)) {
            throw "SDCC failed to compile the INT6 service module: $relativeSource"
        }
    }
    $objects.Add($object)
}

# SDCC's installed large-stack-auto memcpy uses the non-xstack ABI. Compile
# that small runtime primitive with the same xstack options as the firmware.
$memcpySource = Join-Path $sdccBin '..\lib\src\__memcpy.c'
$memcpyObject = Join-Path $outputDirectory 'sdcc_xstack_memcpy.rel'
& $SdccPath -mmcs51 --model-large --stack-auto --xstack `
    --xstack-loc 0xFC00 --std-c11 -c -o $memcpyObject $memcpySource
if ($LASTEXITCODE -ne 0 -or
    -not (Test-Path -LiteralPath $memcpyObject -PathType Leaf)) {
    throw 'SDCC failed to compile the xstack-compatible memory copy helper.'
}

$crtObject = Join-Path $outputDirectory 'c509_crtstart_sdcc_xstack.rel'
$crtSource = Join-Path $sourceRoot 'src\c509_crtstart_sdcc.asm'
if (-not (Test-Path -LiteralPath $crtObject -PathType Leaf) -or
    (Get-Item -LiteralPath $crtSource).LastWriteTimeUtc -gt
    (Get-Item -LiteralPath $crtObject).LastWriteTimeUtc) {
    & $assemblerPath -plosgff $crtObject $crtSource
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $crtObject -PathType Leaf)) {
        throw 'SDCC failed to assemble the C509 startup used by this smoke.'
    }
}

$imagePath = Join-Path $outputDirectory 'int6_runtime_context_c509_smoke.ihx'
& $SdccPath -mmcs51 --model-large --stack-auto --xstack `
    --xstack-loc 0xFC00 --xram-loc 0xF800 --xram-size 0x0800 `
    --nostdlib --lib-path $runtimeLibraryDirectory `
    -l mcs51 -l libsdcc -l libint -l liblong -l libfloat `
    -Wl-m -o $imagePath $crtObject $objects.ToArray() $memcpyObject
$mapPath = [System.IO.Path]::ChangeExtension($imagePath, '.map')
if (-not (Test-Path -LiteralPath $imagePath -PathType Leaf) -or
    -not (Test-Path -LiteralPath $mapPath -PathType Leaf) -or
    [System.IO.File]::ReadAllText($mapPath).Contains('UNRESOLVED')) {
    throw 'SDCC failed to link the integrated C509 INT6 runtime smoke image.'
}

$listingPath = Join-Path $outputDirectory `
    'int6_runtime_context_c509_smoke_xstack.rst'
$listing = [System.IO.File]::ReadAllText($listingPath)
if ($listing -notmatch '(?im)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:') {
    throw 'SDCC did not expose the integrated INT6 smoke exit address.'
}
$exitAddress = [Convert]::ToUInt32($Matches[1], 16)
$simulatorCommands = @(
    ('break 0x{0:X4}' -f $exitAddress)
    'run'
    'dump xram 0xF400 0xF40E'
    'dump sfr 0x81 0x81'
    'quit'
) -join "`n"
Push-Location -LiteralPath $outputDirectory
try {
    $simulatorOutput = $simulatorCommands | & $simulatorPath -c - -q `
        (Split-Path -Leaf $imagePath) 2>&1 | Out-String
    $simulatorExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($simulatorExitCode -ne 0) {
    throw "uCsim failed to execute the integrated INT6 smoke ($simulatorExitCode):`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0xf400\s+01\s+01\s+01\s+01\s+00\s+88\s+06\s+06\s+\.{8}\s*$') {
    throw "C509 runtime-context/knock route assertions failed:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0xf408\s+01\s+07\s+([0-9a-f]{2})\s+([0-9a-f]{2})\s+50\s+00\s+00') {
    throw "C509 stack/ADC output assertions failed:`n$simulatorOutput"
}
$stackHighwater = [Convert]::ToByte($Matches[1], 16)
$finalStackPointer = [Convert]::ToByte($Matches[2], 16)
if ($stackHighwater -lt 0x93 -or $stackHighwater -gt 0xEF -or
    $finalStackPointer -ne 0x92) {
    throw ('Unexpected INT6 service hardware-stack watermark: high=0x{0:X2}, ' +
        'SP=0x{1:X2}.') -f $stackHighwater, $finalStackPointer
}

Write-Output 'C509 INT6 runtime-context and knock route passed in uCsim.'
Write-Output (('SDCC external-auto-stack service high-water: IDATA 0x{0:X2}; ' +
    'SP after service: 0x{1:X2}.') -f $stackHighwater, $finalStackPointer)
Write-Output "Diagnostic Intel HEX: $imagePath"
