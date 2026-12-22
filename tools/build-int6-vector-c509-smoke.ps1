param(
    [string]$SdccPath = 'C:\Program Files\SDCC\bin\sdcc.exe',
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build-int6-vector-smoke'),
    [switch]$NoStackAuto
)

$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $SdccPath -PathType Leaf)) {
    throw "SDCC compiler not found: $SdccPath"
}

$sdccBin = Split-Path -Parent $SdccPath
$sdccLibraryDirectory = 'C:\PROGRA~1\SDCC\lib\large-stack-auto'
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

$sources = @(
    'tests\int6_vector_c509_smoke.c',
    'src\c509_startup_sdcc.c',
    'src\int6_vector_c509.c',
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
    'src\knock_window.c',
    'src\knock_window_c509.c',
    'src\c509_code_read.c',
    'src\timer0_event.c',
    'src\timer0_event_c509.c',
    'src\c509_idata_symbols.c'
)
$compileOptions = @('-mmcs51', '--model-large', '--std-c11')
if (-not $NoStackAuto) {
    $compileOptions += @('--stack-auto', '--xstack')
}

$objects = [System.Collections.Generic.List[string]]::new()
foreach ($relativeSource in $sources) {
    $source = Join-Path $sourceRoot $relativeSource
    $object = Join-Path $outputDirectory `
        (([System.IO.Path]::GetFileNameWithoutExtension($relativeSource)) + '.rel')
    & $SdccPath @compileOptions `
        -I $includeDirectory -I $configurationIncludeDirectory -c -o $object $source
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $object -PathType Leaf)) {
        throw "SDCC failed to compile the INT6 vector module: $relativeSource"
    }
    $objects.Add($object)
}

$crtObject = Join-Path $outputDirectory 'c509_crtstart_sdcc.rel'
$crtSource = Join-Path $sourceRoot 'src\c509_crtstart_sdcc.asm'
$vectorObject = Join-Path $outputDirectory 'int6_vector_c509_sdcc.rel'
$vectorSource = Join-Path $sourceRoot 'src\int6_vector_c509_sdcc.asm'
$memcpyObject = Join-Path $outputDirectory 'sdcc_xstack_memcpy.rel'
$memcpySource = Join-Path $sdccBin '..\lib\src\__memcpy.c'
if (-not $NoStackAuto) {
    & $SdccPath -mmcs51 --model-large --stack-auto --xstack `
        --xstack-loc 0xFC00 --std-c11 -c -o $memcpyObject $memcpySource
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $memcpyObject -PathType Leaf)) {
        throw 'SDCC failed to compile the xstack-compatible memory copy helper.'
    }
}
foreach ($assembly in @(@($crtSource, $crtObject),
        @($vectorSource, $vectorObject))) {
    & $assemblerPath -plosgff $assembly[1] $assembly[0]
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $assembly[1] -PathType Leaf)) {
        throw "SDCC failed to assemble C509 startup/vector source: $($assembly[0])"
    }
}

$imagePath = Join-Path $outputDirectory 'int6_vector_c509_smoke.ihx'
$linkOptions = @('-mmcs51', '--model-large')
if (-not $NoStackAuto) {
    $linkOptions += @('--stack-auto', '--xstack', '--xstack-loc', '0xFC00',
        '--nostdlib', '--lib-path', $sdccLibraryDirectory,
        '-l', 'mcs51', '-l', 'libsdcc', '-l', 'libint', '-l', 'liblong',
        '-l', 'libfloat')
}
$previousErrorPreference = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
& $SdccPath @linkOptions `
    --xram-loc 0xF800 --xram-size 0x0800 `
    -o $imagePath $crtObject $vectorObject $objects.ToArray() `
    $(if (-not $NoStackAuto) { $memcpyObject })
$linkExitCode = $LASTEXITCODE
$ErrorActionPreference = $previousErrorPreference
$mapPath = [System.IO.Path]::ChangeExtension($imagePath, '.map')
if (-not (Test-Path -LiteralPath $imagePath -PathType Leaf) -or
    -not (Test-Path -LiteralPath $mapPath -PathType Leaf) -or
    [System.IO.File]::ReadAllText($mapPath).Contains('UNRESOLVED')) {
    throw "SDCC failed to link the INT6 vector smoke image ($linkExitCode)."
}
$map = [System.IO.File]::ReadAllText($mapPath)
if ($map -notmatch '(?im)^C:\s+([0-9A-F]{8})\s+_main\s+') {
    throw 'SDCC did not expose the linked INT6 smoke main address.'
}
$mainAddress = [Convert]::ToUInt32($Matches[1], 16)

$listingPath = Join-Path $outputDirectory 'int6_vector_c509_smoke.rst'
$listing = [System.IO.File]::ReadAllText($listingPath)
if ($listing -notmatch '(?im)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:') {
    throw 'SDCC did not expose the INT6 vector smoke exit address.'
}
$exitAddress = [Convert]::ToUInt32($Matches[1], 16)
$commands = @(
    'set mem sfr 0xB1 0xA5'
    'set bit 0xAF 0'
    ('break 0x{0:X4}' -f $mainAddress)
    'run'
    'delete 1'
    ('break 0x{0:X4}' -f $exitAddress)
    'run'
    'dump xram 0xFA00 0xFA0F'
    'dump sfr 0x81 0x81'
    'dump sfr 0xB1 0xB1'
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
    throw "uCsim failed to execute the INT6 vector smoke:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^Stop at 0x[0-9a-f]+: \(104\) Breakpoint') {
    throw "INT6 vector smoke did not reach program exit within the instruction budget:`n$simulatorOutput"
}
$vectorOutputPattern = '(?im)^0xfa00\s+01\s+([0-9a-f]{2})\s+' +
    '92\s+06\s+06\s+04\s+01\s+01\b'
$vectorTailPattern = '(?im)^0xfa08\s+06\s+00\s+01\b'
$vectorMatch = [regex]::Match($simulatorOutput, $vectorOutputPattern)
$vectorTailMatch = [regex]::Match($simulatorOutput, $vectorTailPattern)
if (-not $vectorMatch.Success -or -not $vectorTailMatch.Success) {
    throw "Full INT6 vector/runtime assertions failed:`n$simulatorOutput"
}
$stackHighwater = [Convert]::ToByte($vectorMatch.Groups[1].Value, 16)
if ($stackHighwater -le 0x92 -or $stackHighwater -gt 0xEF) {
    throw ('Full INT6 vector/runtime stack high-water is unsafe: 0x{0:X2}.' -f
        $stackHighwater)
}
if ($simulatorOutput -notmatch '(?im)^0x81 SP:.*0x90\b') {
    throw "C509 smoke stack was not restored to 0x90:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0xb1\s+00\s+\.') {
    throw "C509 early-startup hook did not leave SYSCON clear:`n$simulatorOutput"
}

Write-Output 'C509 INT6 vector bridge and bank-3 event-state round trip passed.'
Write-Output "Diagnostic Intel HEX: $imagePath"
