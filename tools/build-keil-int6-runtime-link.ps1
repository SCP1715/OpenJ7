param(
    [string]$C51Path = 'C:\Keil_v5\C51\BIN\C51.exe',
    [string]$A51Path = 'C:\Keil_v5\C51\BIN\A51.EXE',
    [string]$BL51Path = 'C:\Keil_v5\C51\BIN\BL51.exe',
    [string]$IncludeDirectory = 'C:\Keil_v5\C51\INC',
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build-keil-int6-runtime-link')
)

$ErrorActionPreference = 'Stop'
foreach ($tool in @($C51Path, $A51Path, $BL51Path)) {
    if (-not (Test-Path -LiteralPath $tool -PathType Leaf)) {
        throw "Keil tool not found: $tool"
    }
}

$sourceRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$projectIncludeDirectory = Join-Path $sourceRoot 'include'
$configurationIncludeDirectory = Join-Path $sourceRoot 'cfg'
$outputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null

$sources = @(
    'tests\keil_c509_int6_runtime_link_smoke.c',
    'src\c509_runtime_startup.c',
    'src\calibration_ram.c',
    'src\calibration_ram_c509.c',
    'src\int6_vector_c509.c',
    'src\knock_window.c',
    'src\knock_window_c509.c',
    'src\c509_code_read.c',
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
    'src\int6_phase_decision.c',
    'src\int6_phase_entry.c',
    'src\int6_phase_interval.c',
    'src\int6_phase_machine.c',
    'src\int6_phase_recovery.c',
    'src\int6_phase_recovery_c509.c',
    'src\int6_runtime_context.c',
    'src\int6_runtime_context_c509.c',
    'src\int6_knock_sample.c',
    'src\int6_knock_sample_c509.c',
    'src\timer0_event.c',
    'src\timer0_event_c509.c',
    'src\c509_idata_symbols.c'
)

$objects = [System.Collections.Generic.List[string]]::new()
foreach ($relativeSource in $sources) {
    $source = Join-Path $sourceRoot $relativeSource
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "Runtime-chain source not found: $source"
    }
    $name = [System.IO.Path]::GetFileNameWithoutExtension($relativeSource)
    $object = Join-Path $outputDirectory "$name.obj"
    $listing = Join-Path $outputDirectory "$name.lst"
    & $C51Path $source 'LARGE' `
        "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
        "OBJECT($object)" "PRINT($listing)"
    if ($LASTEXITCODE -ne 0 -or
        -not (Test-Path -LiteralPath $object -PathType Leaf)) {
        throw "Keil C51 failed to compile the runtime-chain module: $relativeSource"
    }
    $objects.Add([System.IO.Path]::GetFileName($object))
}

$vectorAssembly = Join-Path $sourceRoot 'src\int6_vector_c509_keil.a51'
$vectorObject = Join-Path $outputDirectory 'int6_vector_c509_keil.obj'
& $A51Path $vectorAssembly "OBJECT($vectorObject)"
if ($LASTEXITCODE -ne 0 -or
    -not (Test-Path -LiteralPath $vectorObject -PathType Leaf)) {
    throw 'Keil A51 failed to assemble the C509 INT6 vector bridge.'
}
$objects.Add([System.IO.Path]::GetFileName($vectorObject))

$startupAssembly = Join-Path $sourceRoot 'src\c509_startup_keil.a51'
$startupObject = Join-Path $outputDirectory 'c509_startup_keil.obj'
& $A51Path $startupAssembly "OBJECT($startupObject)"
if ($LASTEXITCODE -ne 0 -or
    -not (Test-Path -LiteralPath $startupObject -PathType Leaf)) {
    throw 'Keil A51 failed to assemble the C509 reset startup.'
}
$objects.Add([System.IO.Path]::GetFileName($startupObject))

$mapName = 'keil_int6_runtime_link.m51'
$absoluteName = 'keil_int6_runtime_link.abs'
$mapPath = Join-Path $outputDirectory $mapName
$absolutePath = Join-Path $outputDirectory $absoluteName
$objectList = $objects -join ','
$linkStartedUtc = [DateTime]::UtcNow
Push-Location -LiteralPath $outputDirectory
try {
    $linkOutput = (& $BL51Path $objectList "TO $absoluteName" `
        "PRINT($mapName)" 'RAMSIZE(256)' 'STACK(?STACK(0C4H))' `
        'XDATA(0F800H-0FFFFH)' 2>&1 | Out-String)
    $linkExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}

if (-not (Test-Path -LiteralPath $mapPath -PathType Leaf)) {
    throw "Keil BL51 did not produce the runtime-chain map: $mapPath"
}
$mapText = [System.IO.File]::ReadAllText($mapPath)
if ($mapText -match '(?im)\bL107\b|\bDATA GROUP\b.*\boverflow\b') {
    throw 'Keil map reports internal DATA overflow in the LARGE runtime chain.'
}
if ($mapText -match '(?im)\bL1:\s+UNRESOLVED EXTERNAL SYMBOL') {
    throw 'Keil map contains unresolved external symbols in the runtime chain.'
}
$mapChecks = @(
    @{ Pattern = '(?im)^\s*IDATA\s+0028H\s+0001H\s+ABSOLUTE\s*$';
        Failure = 'The shared live flag byte is not mapped at IDATA 0x28.' },
    @{ Pattern = '(?im)^\s*IDATA\s+00C4H\s+0001H\s+UNIT\s+\?STACK\s*$';
        Failure = 'The runtime stack segment is not placed at IDATA 0xC4.' },
    @{ Pattern = '(?im)^\s*XDATA\s+F400H\s+0400H\s+ABSOLUTE\s*$';
        Failure = 'The 1 KiB on-chip calibration pool is not reserved at 0xF400.' },
    @{ Pattern = '(?im)^\s*XDATA\s+FF00H\s+0033H\s+ABSOLUTE\s*$';
        Failure = 'The upper-IDATA shadow is not reserved at XDATA 0xFF00..0xFF32.' },
    @{ Pattern = '(?im)^\s*XDATA\s+F9DDH\s+000EH\s+ABSOLUTE\s*$';
        Failure = 'The CC1 XDATA ring is not mapped at 0xF9DD.' },
    @{ Pattern = '(?im)^\s*XDATA\s+F9EBH\s+0001H\s+ABSOLUTE\s*$';
        Failure = 'The CC1 XDATA ring pointer is not mapped at 0xF9EB.' },
    @{ Pattern = '(?im)^\s*CODE\s+006BH\s+[0-9A-F]+H\s+ABSOLUTE\s*$';
        Failure = 'The INT6 vector bridge is not linked at code address 0x006B.' },
    @{ Pattern = '(?im)^\s*CODE\s+[0-9A-F]+H\s+[0-9A-F]+H\s+UNIT\s+\?PR\?_OPENJ7_C509_RUNTIME_STARTUP\?C509_RUNTIME_STARTUP\s*$';
        Failure = 'The C509 startup orchestrator is absent from the linked image.' },
    @{ Pattern = '(?im)^\s*CODE\s+[0-9A-F]+H\s+[0-9A-F]+H\s+UNIT\s+\?C_C51STARTUP\s*$';
        Failure = 'The project-owned C509 reset startup is absent from the linked image.' }
)
foreach ($check in $mapChecks) {
    if ($mapText -notmatch $check.Pattern) {
        throw $check.Failure
    }
}
$sizeMatch = [regex]::Match($mapText,
    '(?im)^Program Size: data=(\d+(?:\.\d+)?) xdata=(\d+) code=(\d+)')
if (-not $sizeMatch.Success -or [double]$sizeMatch.Groups[1].Value -gt 128 -or
    [int]$sizeMatch.Groups[2].Value -gt 2048) {
    throw 'Runtime-chain DATA/XDATA use exceeds the configured C509 RAM windows.'
}
if ($linkOutput -match '(?im)FATAL ERROR L250') {
    Write-Output 'Keil Evaluation limit L250 prevents ABS/HEX emission; map is available.'
}
elseif ($linkExitCode -ne 0) {
    $warningCodes = [regex]::Matches($mapText,
        '(?im)^\*\*\* WARNING (L\d+):') |
        ForEach-Object { $_.Groups[1].Value }
    $onlyUnusedOverlayWarnings = $warningCodes.Count -gt 0 -and
        @($warningCodes | Where-Object { $_ -ne 'L16' }).Count -eq 0 -and
        $mapText -match '(?im)^LINK/LOCATE RUN COMPLETE\.\s+\d+\s+WARNING\(S\),\s+0 ERROR\(S\)'
    if (-not $onlyUnusedOverlayWarnings) {
        throw "Keil BL51 failed to link the runtime chain ($linkExitCode)."
    }
    Write-Output "BL51 completed the map with $($warningCodes.Count) expected L16 uncalled-segment warnings."
}
elseif (-not (Test-Path -LiteralPath $absolutePath -PathType Leaf) -or
    (Get-Item -LiteralPath $absolutePath).LastWriteTimeUtc -lt $linkStartedUtc) {
    throw "Keil BL51 succeeded without producing the ABS image: $absolutePath"
}

Write-Output "C509 INT6 runtime-chain map: $mapPath"
if (Test-Path -LiteralPath $absolutePath -PathType Leaf) {
    Write-Output "C509 INT6 runtime-chain ABS: $absolutePath"
}
