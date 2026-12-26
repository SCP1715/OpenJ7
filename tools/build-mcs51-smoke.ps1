param(
    [string]$SdccPath = 'C:\Program Files\SDCC\bin\sdcc.exe',
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build-mcs51-sdcc')
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $SdccPath -PathType Leaf)) {
    throw "SDCC compiler not found: $SdccPath"
}

$sdccBin = Split-Path -Parent $SdccPath
$sourceRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$includeDirectory = Join-Path $sourceRoot 'include'
$configurationIncludeDirectory = Join-Path $sourceRoot 'cfg'
$smokeSource = Join-Path $sourceRoot 'tests\mcs51_smoke.c'
$c509RamSmokeSource = Join-Path $sourceRoot 'tests\c509_ram_smoke.c'
$int6IgnitionSlotC509SmokeSource = Join-Path $sourceRoot 'tests\int6_ignition_slot_c509_smoke.c'
$knockWindowC509SmokeSource = Join-Path $sourceRoot 'tests\knock_window_c509_smoke.c'
$c509StartupSource = Join-Path $sourceRoot 'src\c509_startup_sdcc.c'
$c509CrtStartSource = Join-Path $sourceRoot 'src\c509_crtstart_sdcc.asm'
$coreSource = Join-Path $sourceRoot 'src\calibration_grid.c'
$ramSource = Join-Path $sourceRoot 'src\calibration_ram.c'
$ramGridSource = Join-Path $sourceRoot 'src\calibration_ram_grid.c'
$ramC509Source = Join-Path $sourceRoot 'src\calibration_ram_c509.c'
$codeReadSource = Join-Path $sourceRoot 'src\c509_code_read.c'
$map16Source = Join-Path $sourceRoot 'src\table_lookup.c'
$byteInterpolationSource = Join-Path $sourceRoot 'src\byte_interpolation.c'
$mathPrimitivesSource = Join-Path $sourceRoot 'src\math_primitives.c'
$eventPeriodSource = Join-Path $sourceRoot 'src\event_period.c'
$timer0EventSource = Join-Path $sourceRoot 'src\timer0_event.c'
$int6PhaseRecoverySource = Join-Path $sourceRoot 'src\int6_phase_recovery.c'
$int6PhaseEntrySource = Join-Path $sourceRoot 'src\int6_phase_entry.c'
$int6PhaseIntervalSource = Join-Path $sourceRoot 'src\int6_phase_interval.c'
$int6PhaseDecisionSource = Join-Path $sourceRoot 'src\int6_phase_decision.c'
$int6PhaseMachineSource = Join-Path $sourceRoot 'src\int6_phase_machine.c'
$int6EventCounterSource = Join-Path $sourceRoot 'src\int6_event_counter.c'
$int6EventRuntimeSource = Join-Path $sourceRoot 'src\int6_event_runtime.c'
$int6EventRuntimeC509Source = Join-Path $sourceRoot 'src\int6_event_runtime_c509.c'
$int6RuntimeContextSource = Join-Path $sourceRoot 'src\int6_runtime_context.c'
$int6RuntimeContextC509Source = Join-Path $sourceRoot 'src\int6_runtime_context_c509.c'
$int6CommonStateSource = Join-Path $sourceRoot 'src\int6_common_state.c'
$int6CommonStateC509Source = Join-Path $sourceRoot 'src\int6_common_state_c509.c'
$int6CaptureWindowSource = Join-Path $sourceRoot 'src\int6_capture_window.c'
$int6Cc1CaptureSource = Join-Path $sourceRoot 'src\int6_cc1_capture.c'
$int6Cc1CaptureC509Source = Join-Path $sourceRoot 'src\int6_cc1_capture_c509.c'
$int6IgnitionSlotSource = Join-Path $sourceRoot 'src\int6_ignition_slot.c'
$int6IgnitionSlotC509Source = Join-Path $sourceRoot 'src\int6_ignition_slot_c509.c'
$int6KnockSampleSource = Join-Path $sourceRoot 'src\int6_knock_sample.c'
$int6KnockSampleC509Source = Join-Path $sourceRoot 'src\int6_knock_sample_c509.c'
$int6EventCounterC509Source = Join-Path $sourceRoot 'src\int6_event_counter_c509.c'
$int6PhaseRecoveryC509Source = Join-Path $sourceRoot 'src\int6_phase_recovery_c509.c'
$timer0EventC509Source = Join-Path $sourceRoot 'src\timer0_event_c509.c'
$ccuCompareC509Source = Join-Path $sourceRoot 'src\ccu_compare_c509.c'
$int6PhaseCompareC509Source = Join-Path $sourceRoot 'src\int6_phase_compare_c509.c'
$int6CmuEventC509Source = Join-Path $sourceRoot 'src\int6_cmu_event_c509.c'
$ccuEventValueSource = Join-Path $sourceRoot 'src\ccu_event_value.c'
$ccuEventScheduleSource = Join-Path $sourceRoot 'src\ccu_event_schedule.c'
$idleIgnitionSource = Join-Path $sourceRoot 'src\idle_spark_correction.c'
$mapSensorDiagnosticSource = Join-Path $sourceRoot 'src\map_sensor_diagnostic.c'
$pressureAxisCoordinateSource = Join-Path $sourceRoot 'src\pressure_axis_coordinate.c'
$afrMapSelectionSource = Join-Path $sourceRoot 'src\afr_map_selection.c'
$specialXdataSource = Join-Path $sourceRoot 'src\map16_window.c'
$ignitionMapSelectionSource = Join-Path $sourceRoot 'src\ignition_map_selection.c'
$sparkTrimSource = Join-Path $sourceRoot 'src\spark_trim.c'
$byteStepSource = Join-Path $sourceRoot 'src\byte_step.c'
$cycleFillMapSumSource = Join-Path $sourceRoot 'src\cycle_fill.c'
$q8SetpointBlendSource = Join-Path $sourceRoot 'src\q8_setpoint_blend.c'
$addFuelStateSource = Join-Path $sourceRoot 'src\add_fuel_state.c'
$crankSource = Join-Path $sourceRoot 'src\crank_trigger.c'
$nPlusOneSource = Join-Path $sourceRoot 'src\crank_n_plus_one.c'
$knockWindowSource = Join-Path $sourceRoot 'src\knock_window.c'
$knockWindowC509Source = Join-Path $sourceRoot 'src\knock_window_c509.c'
$extendedDiagSource = Join-Path $sourceRoot 'src\service_commands.c'
$transportSource = Join-Path $sourceRoot 'src\diag_link.c'
$uartSource = Join-Path $sourceRoot 'src\serial_clock.c'
$outputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)

New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$env:Path = "$sdccBin;$env:Path"

$imagePath = Join-Path $outputDirectory 'mcs51_smoke.ihx'
$c509RamSmokeObjectPath = Join-Path $outputDirectory 'c509_ram_smoke.rel'
$c509StartupObjectPath = Join-Path $outputDirectory 'c509_startup_sdcc.rel'
$c509CrtStartObjectPath = Join-Path $outputDirectory 'c509_crtstart_sdcc.rel'
$c509RamSmokeImagePath = Join-Path $outputDirectory 'c509_ram_smoke.ihx'
$c509RamSmokeMapPath = Join-Path $outputDirectory 'c509_ram_smoke.map'
$c509RamSmokeListingPath = Join-Path $outputDirectory 'c509_ram_smoke.rst'
$int6IgnitionSlotC509SmokeObjectPath = Join-Path $outputDirectory 'int6_ignition_slot_c509_smoke.rel'
$int6IgnitionSlotC509SmokeImagePath = Join-Path $outputDirectory 'int6_ignition_slot_c509_smoke.ihx'
$int6IgnitionSlotC509SmokeListingPath = Join-Path $outputDirectory 'int6_ignition_slot_c509_smoke.rst'
$simulatorPath = Join-Path $sdccBin 's51.exe'
$coreObjectPath = Join-Path $outputDirectory 'calibration_grid.rel'
$ramObjectPath = Join-Path $outputDirectory 'calibration_ram.rel'
$ramGridObjectPath = Join-Path $outputDirectory 'calibration_ram_grid.rel'
$ramC509ObjectPath = Join-Path $outputDirectory 'calibration_ram_c509.rel'
$codeReadObjectPath = Join-Path $outputDirectory 'c509_code_read.rel'
$map16ObjectPath = Join-Path $outputDirectory 'table_lookup.rel'
$byteInterpolationObjectPath = Join-Path $outputDirectory 'byte_interpolation.rel'
$mathPrimitivesObjectPath = Join-Path $outputDirectory 'math_primitives.rel'
$eventPeriodObjectPath = Join-Path $outputDirectory 'event_period.rel'
$timer0EventObjectPath = Join-Path $outputDirectory 'timer0_event.rel'
$int6PhaseRecoveryObjectPath = Join-Path $outputDirectory 'int6_phase_recovery.rel'
$int6PhaseEntryObjectPath = Join-Path $outputDirectory 'int6_phase_entry.rel'
$int6PhaseIntervalObjectPath = Join-Path $outputDirectory 'int6_phase_interval.rel'
$int6PhaseDecisionObjectPath = Join-Path $outputDirectory 'int6_phase_decision.rel'
$int6PhaseMachineObjectPath = Join-Path $outputDirectory 'int6_phase_machine.rel'
$int6EventCounterObjectPath = Join-Path $outputDirectory 'int6_event_counter.rel'
$int6EventRuntimeObjectPath = Join-Path $outputDirectory 'int6_event_runtime.rel'
$int6EventRuntimeC509ObjectPath = Join-Path $outputDirectory 'int6_event_runtime_c509.rel'
$int6RuntimeContextObjectPath = Join-Path $outputDirectory 'int6_runtime_context.rel'
$int6RuntimeContextC509ObjectPath = Join-Path $outputDirectory 'int6_runtime_context_c509.rel'
$int6CommonStateObjectPath = Join-Path $outputDirectory 'int6_common_state.rel'
$int6CommonStateC509ObjectPath = Join-Path $outputDirectory 'int6_common_state_c509.rel'
$int6CaptureWindowObjectPath = Join-Path $outputDirectory 'int6_capture_window.rel'
$int6Cc1CaptureObjectPath = Join-Path $outputDirectory 'int6_cc1_capture.rel'
$int6Cc1CaptureC509ObjectPath = Join-Path $outputDirectory 'int6_cc1_capture_c509.rel'
$int6IgnitionSlotObjectPath = Join-Path $outputDirectory 'int6_ignition_slot.rel'
$int6IgnitionSlotC509ObjectPath = Join-Path $outputDirectory 'int6_ignition_slot_c509.rel'
$int6KnockSampleObjectPath = Join-Path $outputDirectory 'int6_knock_sample.rel'
$int6KnockSampleC509ObjectPath = Join-Path $outputDirectory 'int6_knock_sample_c509.rel'
$int6EventCounterC509ObjectPath = Join-Path $outputDirectory 'int6_event_counter_c509.rel'
$int6PhaseRecoveryC509ObjectPath = Join-Path $outputDirectory 'int6_phase_recovery_c509.rel'
$timer0EventC509ObjectPath = Join-Path $outputDirectory 'timer0_event_c509.rel'
$ccuCompareC509ObjectPath = Join-Path $outputDirectory 'ccu_compare_c509.rel'
$int6PhaseCompareC509ObjectPath = Join-Path $outputDirectory 'int6_phase_compare_c509.rel'
$int6CmuEventC509ObjectPath = Join-Path $outputDirectory 'int6_cmu_event_c509.rel'
$ccuEventValueObjectPath = Join-Path $outputDirectory 'ccu_event_value.rel'
$ccuEventScheduleObjectPath = Join-Path $outputDirectory 'ccu_event_schedule.rel'
$idleIgnitionObjectPath = Join-Path $outputDirectory 'idle_ignition_correction.rel'
$mapSensorDiagnosticObjectPath = Join-Path $outputDirectory 'map_sensor_diagnostic.rel'
$pressureAxisCoordinateObjectPath = Join-Path $outputDirectory 'pressure_axis_coordinate.rel'
$afrMapSelectionObjectPath = Join-Path $outputDirectory 'afr_map_selection.rel'
$specialXdataObjectPath = Join-Path $outputDirectory 'map16_special_xdata.rel'
$ignitionMapSelectionObjectPath = Join-Path $outputDirectory 'ignition_map_selection.rel'
$sparkTrimObjectPath = Join-Path $outputDirectory 'spark_trim.rel'
$byteStepObjectPath = Join-Path $outputDirectory 'byte_step.rel'
$cycleFillMapSumObjectPath = Join-Path $outputDirectory 'cycle_fill_map_sum.rel'
$q8SetpointBlendObjectPath = Join-Path $outputDirectory 'q8_setpoint_blend.rel'
$addFuelStateObjectPath = Join-Path $outputDirectory 'add_fuel_state.rel'
$crankObjectPath = Join-Path $outputDirectory 'crank_trigger.rel'
$nPlusOneObjectPath = Join-Path $outputDirectory 'crank_n_plus_one.rel'
$knockWindowObjectPath = Join-Path $outputDirectory 'knock_window.rel'
$knockWindowC509ObjectPath = Join-Path $outputDirectory 'knock_window_c509.rel'
$knockWindowC509SmokeObjectPath = Join-Path $outputDirectory 'knock_window_c509_smoke.rel'
$knockWindowC509SmokeImagePath = Join-Path $outputDirectory 'knock_window_c509_smoke.ihx'
$knockWindowC509SmokeMapPath = Join-Path $outputDirectory 'knock_window_c509_smoke.map'
$knockWindowC509SmokeListingPath = Join-Path $outputDirectory 'knock_window_c509_smoke.rst'
$extendedDiagObjectPath = Join-Path $outputDirectory 'service_commands.rel'
$transportObjectPath = Join-Path $outputDirectory 'diag_link.rel'
$uartObjectPath = Join-Path $outputDirectory 'serial_clock.rel'

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $coreObjectPath $coreSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the calibration core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $extendedDiagObjectPath $extendedDiagSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 extended-diagnostics core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ramObjectPath $ramSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the RAM calibration core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ramGridObjectPath $ramGridSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the RAM-backed grid sampler ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ramC509ObjectPath $ramC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 internal-XRAM calibration adapter ($LASTEXITCODE)."
}
$ramC509SymbolPath = [System.IO.Path]::ChangeExtension($ramC509ObjectPath, '.sym')
if (-not (Test-Path -LiteralPath $ramC509SymbolPath -PathType Leaf)) {
    throw "SDCC did not create the C509 calibration XRAM symbol file: $ramC509SymbolPath"
}
$ramC509Symbols = Get-Content -LiteralPath $ramC509SymbolPath -Raw
if ($ramC509Symbols -notmatch '(?im)^\s*_openj7_calibration_c509_pool\s*=\s+00F400\s+G\s*$') {
    throw 'SDCC did not place the C509 calibration pool at XRAM address 0xF400.'
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $codeReadObjectPath $codeReadSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 code-space reader ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $map16ObjectPath $map16Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 map lookup core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $byteInterpolationObjectPath $byteInterpolationSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 byte interpolation core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $mathPrimitivesObjectPath $mathPrimitivesSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 math primitive core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $eventPeriodObjectPath $eventPeriodSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the event-period path ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $timer0EventObjectPath $timer0EventSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the Timer0 event planner ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseRecoveryObjectPath $int6PhaseRecoverySource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 phase recovery model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseRecoveryC509ObjectPath $int6PhaseRecoveryC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 INT6 phase-reset adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseEntryObjectPath $int6PhaseEntrySource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 phase-entry model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseIntervalObjectPath $int6PhaseIntervalSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 interval classifier ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseDecisionObjectPath $int6PhaseDecisionSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the composed INT6 phase decision ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseMachineObjectPath $int6PhaseMachineSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 phase-state machine ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6EventCounterObjectPath $int6EventCounterSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 event-counter model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6EventRuntimeObjectPath $int6EventRuntimeSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the composed INT6 event runtime ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6EventRuntimeC509ObjectPath $int6EventRuntimeC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 INT6 event runtime adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6RuntimeContextObjectPath $int6RuntimeContextSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the persistent INT6 runtime context ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6RuntimeContextC509ObjectPath $int6RuntimeContextC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the live C509 INT6 runtime ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6CommonStateObjectPath $int6CommonStateSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 common-state model ($LASTEXITCODE)."
}
& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6CommonStateC509ObjectPath `
    (Join-Path $sourceRoot 'src\int6_common_state_c509.c')
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 INT6 common-state adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6CaptureWindowObjectPath $int6CaptureWindowSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 capture-window model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6Cc1CaptureObjectPath $int6Cc1CaptureSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 CC1 capture model ($LASTEXITCODE)."
}
& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6Cc1CaptureC509ObjectPath $int6Cc1CaptureC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 CC1 capture adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6IgnitionSlotObjectPath $int6IgnitionSlotSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 ignition-slot model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6IgnitionSlotC509ObjectPath $int6IgnitionSlotC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 ignition-slot adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6KnockSampleObjectPath $int6KnockSampleSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 knock-sample model ($LASTEXITCODE)."
}
& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6KnockSampleC509ObjectPath $int6KnockSampleC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 INT6 knock-sample adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6EventCounterC509ObjectPath $int6EventCounterC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 INT6 event-counter adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $timer0EventC509ObjectPath $timer0EventC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 Timer0 adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ccuCompareC509ObjectPath $ccuCompareC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 compare adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6PhaseCompareC509ObjectPath $int6PhaseCompareC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 phase compare adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $int6CmuEventC509ObjectPath $int6CmuEventC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the INT6 CMU event adapter ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ccuEventValueObjectPath $ccuEventValueSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the event compare calculation ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ccuEventScheduleObjectPath $ccuEventScheduleSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the compare event scheduler ($LASTEXITCODE)."
}
$timer0EventC509SymbolPath = [System.IO.Path]::ChangeExtension(
    $timer0EventC509ObjectPath, '.sym')
if (-not (Test-Path -LiteralPath $timer0EventC509SymbolPath -PathType Leaf)) {
    throw "SDCC did not emit the Timer0 adapter symbol file: $timer0EventC509SymbolPath"
}
$timer0EventC509Symbols = Get-Content -LiteralPath $timer0EventC509SymbolPath -Raw
foreach ($entry in @(
    @{ Name = '_OPENJ7_INT6_TIMER0_CAPTURE_LOW'; Address = '000074' },
    @{ Name = '_OPENJ7_INT6_TIMER0_CAPTURE_HIGH'; Address = '000075' }
)) {
    if ($timer0EventC509Symbols -notmatch (
        [regex]::Escape($entry.Name) + '\s*=\s*' + $entry.Address + '\s+G')) {
        throw "SDCC does not place $($entry.Name) at IDATA $($entry.Address)."
    }
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $idleIgnitionObjectPath $idleIgnitionSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 idle-ignition model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $mapSensorDiagnosticObjectPath $mapSensorDiagnosticSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 MAP diagnostic model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $pressureAxisCoordinateObjectPath $pressureAxisCoordinateSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 pressure-axis model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $afrMapSelectionObjectPath $afrMapSelectionSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 AFR map selector ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $specialXdataObjectPath $specialXdataSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 special-map XDATA reader ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $ignitionMapSelectionObjectPath $ignitionMapSelectionSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 ignition map selector ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $sparkTrimObjectPath $sparkTrimSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the spark-trim stage ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $byteStepObjectPath $byteStepSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the byte-state module ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $cycleFillMapSumObjectPath $cycleFillMapSumSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 cycle-fill map stage ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $q8SetpointBlendObjectPath $q8SetpointBlendSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 Q8 blend model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $addFuelStateObjectPath $addFuelStateSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 additive-fuel reset model ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $crankObjectPath $crankSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the crank trigger core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $nPlusOneObjectPath $nPlusOneSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the N+1 crank trigger core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $knockWindowObjectPath $knockWindowSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the knock-window index producer ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $knockWindowC509ObjectPath $knockWindowC509Source
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 knock-window initializer ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $transportObjectPath $transportSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 serial-frame core ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -c -o $uartObjectPath $uartSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the OpenJ7 UART baud calculator ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 -I $includeDirectory -I $configurationIncludeDirectory `
    -o $imagePath $smokeSource $coreObjectPath $ramObjectPath `
    $ramGridObjectPath $ramC509ObjectPath $codeReadObjectPath `
    $crankObjectPath $nPlusOneObjectPath `
    $map16ObjectPath $byteInterpolationObjectPath $mathPrimitivesObjectPath `
    $eventPeriodObjectPath $timer0EventObjectPath $int6PhaseRecoveryObjectPath `
    $int6KnockSampleObjectPath $int6KnockSampleC509ObjectPath `
    $timer0EventC509ObjectPath `
    $ccuCompareC509ObjectPath $int6PhaseCompareC509ObjectPath `
    $int6CmuEventC509ObjectPath `
    $ccuEventValueObjectPath `
    $ccuEventScheduleObjectPath `
    $idleIgnitionObjectPath $mapSensorDiagnosticObjectPath `
    $pressureAxisCoordinateObjectPath `
    $afrMapSelectionObjectPath `
    $specialXdataObjectPath `
    $ignitionMapSelectionObjectPath `
    $sparkTrimObjectPath `
    $byteStepObjectPath `
    $cycleFillMapSumObjectPath `
    $q8SetpointBlendObjectPath `
    $addFuelStateObjectPath $extendedDiagObjectPath `
    $transportObjectPath $uartObjectPath
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to link the MCS-51 core smoke image ($LASTEXITCODE)."
}

if (-not (Test-Path -LiteralPath $simulatorPath -PathType Leaf)) {
    throw "SDCC MCS-51 simulator not found: $simulatorPath"
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
    -I $includeDirectory -I $configurationIncludeDirectory -c -o $c509RamSmokeObjectPath $c509RamSmokeSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 RAM runtime test ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
    -c -o $c509StartupObjectPath $c509StartupSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 early-startup hook ($LASTEXITCODE)."
}

$assemblerPath = Join-Path $sdccBin 'sdas8051.exe'
if (-not (Test-Path -LiteralPath $assemblerPath -PathType Leaf)) {
    throw "SDCC MCS-51 assembler not found: $assemblerPath"
}
& $assemblerPath -plosgff $c509CrtStartObjectPath $c509CrtStartSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to assemble the C509 reset startup ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
    -I $includeDirectory -I $configurationIncludeDirectory -c -o $knockWindowC509SmokeObjectPath `
    $knockWindowC509SmokeSource
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to compile the C509 knock-window smoke ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
    --xram-loc 0xF800 --xram-size 0x0800 `
    -o $c509RamSmokeImagePath $c509StartupObjectPath `
    $c509RamSmokeObjectPath `
    $ramObjectPath $ramGridObjectPath $ramC509ObjectPath $codeReadObjectPath `
    $coreObjectPath `
    $map16ObjectPath $byteInterpolationObjectPath $mathPrimitivesObjectPath `
    $cycleFillMapSumObjectPath `
    $timer0EventObjectPath `
    $timer0EventC509ObjectPath $int6PhaseRecoveryObjectPath `
    $int6PhaseRecoveryC509ObjectPath $int6PhaseEntryObjectPath `
    $int6PhaseIntervalObjectPath $int6PhaseDecisionObjectPath `
    $int6PhaseMachineObjectPath $int6EventCounterObjectPath `
    $int6CommonStateObjectPath $int6CommonStateC509ObjectPath `
    $int6CaptureWindowObjectPath `
    $int6Cc1CaptureObjectPath `
    $int6Cc1CaptureC509ObjectPath `
    $int6IgnitionSlotObjectPath `
    $int6IgnitionSlotC509ObjectPath `
    $int6KnockSampleObjectPath $int6KnockSampleC509ObjectPath `
    $knockWindowObjectPath $knockWindowC509ObjectPath `
    $int6EventCounterC509ObjectPath `
    $ccuCompareC509ObjectPath $int6PhaseCompareC509ObjectPath `
    $int6CmuEventC509ObjectPath `
    $int6EventRuntimeObjectPath $int6EventRuntimeC509ObjectPath `
    $int6RuntimeContextObjectPath $int6RuntimeContextC509ObjectPath `
    $ccuEventValueObjectPath `
    $ccuEventScheduleObjectPath
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to link the C509 RAM runtime test ($LASTEXITCODE)."
}

& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
    --xram-loc 0xF800 --xram-size 0x0800 `
    -o $knockWindowC509SmokeImagePath $c509CrtStartObjectPath `
    $c509StartupObjectPath `
    $knockWindowC509SmokeObjectPath $timer0EventObjectPath `
    $timer0EventC509ObjectPath `
    $int6KnockSampleObjectPath $int6KnockSampleC509ObjectPath `
    $knockWindowObjectPath `
    $knockWindowC509ObjectPath $codeReadObjectPath
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to link the C509 knock-window smoke ($LASTEXITCODE)."
}

if (-not (Test-Path -LiteralPath $c509RamSmokeMapPath -PathType Leaf)) {
    throw "SDCC did not create the C509 RAM runtime map: $c509RamSmokeMapPath"
}
if (-not (Test-Path -LiteralPath $c509RamSmokeListingPath -PathType Leaf)) {
    throw "SDCC did not create the C509 RAM runtime listing: $c509RamSmokeListingPath"
}
$c509RamSmokeMap = Get-Content -LiteralPath $c509RamSmokeMapPath -Raw
if ($c509RamSmokeMap -notmatch '(?im)^XSEG\s+0000F800\s+') {
    throw 'The C509 runtime linker map does not start application XDATA at 0xF800.'
}
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_c509_ram_runtime_result\s+') {
    throw 'SDCC did not place the C509 RAM runtime result in XDATA.'
}
$c509RamSmokeResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_cycle_fill_ram_runtime_r\s+') {
    throw 'SDCC did not place the active-RAM cycle-fill result in XDATA.'
}
$cycleFillRamSmokeResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_timer_smoke_result\s+') {
    throw 'SDCC did not place the C509 Timer0 runtime result in XDATA.'
}
$c509TimerSmokeResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_phase_sfr_test\s+') {
    throw 'SDCC did not place the C509 phase-reset SFR result in XDATA.'
}
$c509PhaseRecoverySfrResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_compare_sfr_test\s+') {
    throw 'SDCC did not place the C509 compare SFR result in XDATA.'
}
$c509CompareSfrResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_idata_stack_guard_ok\s+') {
    throw 'SDCC did not place the C509 upper-IDATA stack guard result in XDATA.'
}
$c509IdataStackGuardResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_idata_stack_highwater\s+') {
    throw 'SDCC did not place the C509 IDATA stack high-water result in XDATA.'
}
$c509IdataStackHighwaterAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s+0000F9DA\s+_openj7_main_stack_mark\s+') {
    throw 'SDCC did not place the sensor-index IDATA stack watermark at 0xF9DA.'
}
if ($c509RamSmokeMap -notmatch '(?im)^\s+0000F9EC\s+_openj7_cycle_fill_sp_before\s+') {
    throw 'SDCC did not place the pre-cycle-fill SP probe at XDATA 0xF9EC.'
}
if ($c509RamSmokeMap -notmatch '(?im)^\s+0000F9ED\s+_openj7_cycle_fill_sp_after\s+') {
    throw 'SDCC did not place the post-cycle-fill SP probe at XDATA 0xF9ED.'
}
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_cc1_capture_sfr_test\s+') {
    throw 'SDCC did not place the C509 CC1 capture adapter result in XDATA.'
}
$c509Cc1CaptureSfrTestAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_int6_vector_smoke_result\s+') {
    throw 'SDCC did not place the C509 INT6 vector smoke result in XDATA.'
}
$c509Int6VectorSmokeResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s*(?:D:\s*)?([0-9A-F]{8})\s+_openj7_int6_runtime_test_ok\s+') {
    throw 'SDCC did not place the C509 INT6 event-runtime result in XDATA.'
}
$c509Int6EventRuntimeResultAddress = [Convert]::ToUInt32($Matches[1], 16)
if ($c509RamSmokeMap -notmatch '(?im)^\s+0000FA00\s+_int6_event_runtime_input\s+') {
    throw 'The C509 runtime-test input snapshot must start at XDATA 0xFA00.'
}
if ($c509RamSmokeMap -notmatch '(?im)^\s+0000FA22\s+_int6_event_runtime_result\s+') {
    throw 'The C509 runtime-test result must start at XDATA 0xFA22.'
}
if ($c509RamSmokeMap -notmatch '(?im)^\s+0000F400\s+_openj7_calibration_c509_pool\s+') {
    throw 'The C509 RAM runtime image does not reserve the pool at XDATA 0xF400.'
}
$c509RamSmokeListing = Get-Content -LiteralPath $c509RamSmokeListingPath -Raw
if ($c509RamSmokeListing -notmatch '(?im)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:') {
    throw 'SDCC did not expose the C509 runtime exit address in its listing.'
}
$c509RamSmokeExitAddress = [Convert]::ToUInt32($Matches[1], 16)

$imageBytes = @{}
$addressBase = 0
foreach ($record in Get-Content -LiteralPath $c509RamSmokeImagePath) {
    if ($record -notmatch '^:([0-9A-Fa-f]{2})([0-9A-Fa-f]{4})([0-9A-Fa-f]{2})([0-9A-Fa-f]*)([0-9A-Fa-f]{2})$') {
        throw "Malformed C509 runtime Intel HEX record: $record"
    }
    $count = [Convert]::ToInt32($Matches[1], 16)
    $recordAddress = [Convert]::ToInt32($Matches[2], 16)
    $recordType = [Convert]::ToInt32($Matches[3], 16)
    $payload = $Matches[4]
    $checksum = 0
    for ($offset = 1; $offset -lt $Matches.Count; ++$offset) {
        for ($byteOffset = 0; $byteOffset -lt $Matches[$offset].Length; $byteOffset += 2) {
            $checksum += [Convert]::ToInt32(
                $Matches[$offset].Substring($byteOffset, 2), 16)
        }
    }
    if (($checksum -band 0xFF) -ne 0 -or $payload.Length -ne 2 * $count) {
        throw "Invalid C509 runtime Intel HEX checksum or length: $record"
    }
    if ($recordType -eq 0) {
        for ($index = 0; $index -lt $count; ++$index) {
            $imageBytes[$addressBase + $recordAddress + $index] =
                [Convert]::ToInt32($payload.Substring(2 * $index, 2), 16)
        }
    }
    elseif ($recordType -eq 1) {
        break
    }
    elseif ($recordType -eq 2) {
        $addressBase = [Convert]::ToInt32($payload, 16) * 16
    }
    elseif ($recordType -eq 4) {
        $addressBase = [Convert]::ToInt32($payload, 16) * 65536
    }
    elseif ($recordType -ne 3 -and $recordType -ne 5) {
        throw "Unsupported C509 runtime Intel HEX record type $recordType."
    }
}
if (-not $imageBytes.ContainsKey(0x006B) -or $imageBytes[0x006B] -ne 0x02) {
    throw 'C509 runtime image is missing the INT6 LJMP vector at 0x006B.'
}

$simulatorCommands = @(
    'set mem sfr 0xB1 0xA5'
    'set bit 0xAF 1'
    ('break 0x{0:X4}' -f $c509RamSmokeExitAddress)
    'run'
    'dump sfr 0xB1 0xB1'
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509RamSmokeResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $cycleFillRamSmokeResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509TimerSmokeResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509PhaseRecoverySfrResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509CompareSfrResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509IdataStackGuardResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509IdataStackHighwaterAddress)
    'dump xram 0xF9DA 0xF9DA'
    'dump xram 0xF9DB 0xF9DB'
    'dump xram 0xF9DC 0xF9DC'
    'dump xram 0xF9EC 0xF9EC'
    'dump xram 0xF9ED 0xF9ED'
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509Cc1CaptureSfrTestAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509Int6VectorSmokeResultAddress)
    ('dump xram 0x{0:X4} 0x{0:X4}' -f $c509Int6EventRuntimeResultAddress)
    'dump xram 0xF9EE 0xF9EE'
    'dump xram 0xF400 0xF403'
    'quit'
) -join "`n"
$simulatorImagePath = Split-Path -Leaf $c509RamSmokeImagePath
Push-Location $outputDirectory
try {
    $simulatorOutput = $simulatorCommands | & $simulatorPath -c - -q `
        $simulatorImagePath 2>&1 | Out-String
    $simulatorExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($simulatorExitCode -ne 0) {
    throw "The C509 RAM runtime simulation failed ($simulatorExitCode):`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509RamSmokeResultAddress)) {
    throw "C509 RAM runtime assertions failed; simulator output:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $cycleFillRamSmokeResultAddress)) {
    throw "C509 active-RAM cycle-fill calculation failed; simulator output:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509TimerSmokeResultAddress)) {
    throw "C509 Timer0 adapter runtime assertions failed; simulator output:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509PhaseRecoverySfrResultAddress)) {
    throw "C509 phase-reset SFR state checks failed:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509CompareSfrResultAddress)) {
    throw "C509 compare SFR state checks failed:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509Cc1CaptureSfrTestAddress)) {
    throw "C509 CC1 capture adapter failed its IDATA/XRAM test:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509Int6VectorSmokeResultAddress)) {
    throw "C509 INT6 vector did not dispatch and return through the probe ISR:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509Int6EventRuntimeResultAddress)) {
    throw "C509 composed INT6 phase-to-compare runtime failed:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+01\s+\.' -f $c509IdataStackGuardResultAddress)) {
    throw "C509 smoke entered the reserved upper-IDATA stack guard:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch ('(?im)^0x{0:x4}\s+([0-9a-f]{{2}})\s+\.' -f $c509IdataStackHighwaterAddress)) {
    throw "C509 simulator did not report the IDATA stack high-water mark:`n$simulatorOutput"
}
$c509IdataStackHighwater = [Convert]::ToByte($Matches[1], 16)
if ($simulatorOutput -notmatch '(?im)^0xf9da\s+([0-9a-f]{2})\s+\.') {
    throw "C509 simulator did not report the sensor-index IDATA stack watermark:`n$simulatorOutput"
}
$c509SensorIndexStackHighwater = [Convert]::ToByte($Matches[1], 16)

$slotScheduleSmokeImagePath = Join-Path $outputDirectory `
    'int6_ignition_slot_schedule_c509_smoke.ihx'
$slotScheduleSmokeObjects = @(
    @{ Source = $c509StartupSource; Name = 'slot_schedule_startup' }
    @{ Source = $int6IgnitionSlotC509SmokeSource; Name = 'slot_schedule_smoke' }
    @{ Source = $int6IgnitionSlotSource; Name = 'slot_schedule_model' }
    @{ Source = $int6IgnitionSlotC509Source; Name = 'slot_schedule_adapter' }
    @{ Source = $ccuEventScheduleSource; Name = 'slot_schedule_plan' }
    @{ Source = $ccuEventValueSource; Name = 'slot_schedule_value' }
)
$slotScheduleObjectPaths = @()
foreach ($slotScheduleObject in $slotScheduleSmokeObjects) {
    $slotScheduleObjectPath = Join-Path $outputDirectory `
        ($slotScheduleObject.Name + '.rel')
    & $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
        -I $includeDirectory -I $configurationIncludeDirectory `
        -c -o $slotScheduleObjectPath $slotScheduleObject.Source
    if ($LASTEXITCODE -ne 0) {
        throw "SDCC failed to compile $($slotScheduleObject.Name) ($LASTEXITCODE)."
    }
    $slotScheduleObjectPaths += $slotScheduleObjectPath
}
& $SdccPath -mmcs51 --model-large --stack-auto --std-c11 `
    --xram-loc 0xF800 --xram-size 0x0800 `
    -o $slotScheduleSmokeImagePath $c509CrtStartObjectPath `
    $slotScheduleObjectPaths[0] $slotScheduleObjectPaths[1] `
    $slotScheduleObjectPaths[2] $slotScheduleObjectPaths[3] `
    $slotScheduleObjectPaths[4] $slotScheduleObjectPaths[5]
if ($LASTEXITCODE -ne 0) {
    throw "SDCC failed to link the INT6 slot-to-scheduler smoke ($LASTEXITCODE)."
}
$ignitionSlotSmokeListing = Get-Content -LiteralPath `
    (Join-Path $outputDirectory 'slot_schedule_smoke.rst') -Raw
if ($ignitionSlotSmokeListing -notmatch '(?im)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:') {
    throw 'SDCC did not expose the ignition-slot smoke exit address.'
}
$ignitionSlotSmokeExitAddress = [Convert]::ToUInt32($Matches[1], 16)
$ignitionSlotSmokeCommands = @(
    ('break 0x{0:X4}' -f $ignitionSlotSmokeExitAddress)
    'run'
    'dump xram 0xF9F0 0xF9F5'
    'dump sfr 0x81 0x81'
    'quit'
) -join "`n"
Push-Location $outputDirectory
try {
    $ignitionSlotSmokeOutput = $ignitionSlotSmokeCommands |
        & $simulatorPath -c - -q `
            (Split-Path -Leaf $slotScheduleSmokeImagePath) 2>&1 |
        Out-String
    $ignitionSlotSmokeExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if (($ignitionSlotSmokeExitCode -ne 0) -or ($ignitionSlotSmokeOutput -notmatch '(?im)^0xf9f0\s+01\s+01\s+01\s+01\s+01\s+01\s+') -or ($ignitionSlotSmokeOutput -notmatch '(?im)^0x81 SP:.*0x90\b')) {
    throw "C509 slot-to-scheduler runtime test failed:`n$ignitionSlotSmokeOutput"
}
Write-Output 'C509 INT6 slot-to-scheduler chain passed in uCsim (non-reentrant large model).'

if ($simulatorOutput -notmatch '(?im)^0xf9db\s+([0-9a-f]{2})\s+\.') {
    throw "C509 simulator did not report the coordinate-conversion IDATA stack watermark:`n$simulatorOutput"
}
$c509CoordinateStackHighwater = [Convert]::ToByte($Matches[1], 16)
if ($simulatorOutput -notmatch '(?im)^0xf9dc\s+([0-9a-f]{2})\s+\.') {
    throw "C509 simulator did not report the active-RAM cycle-fill stack watermark:`n$simulatorOutput"
}
$c509CycleFillRamStackHighwater = [Convert]::ToByte($Matches[1], 16)
if ($simulatorOutput -notmatch '(?im)^0xf9ec\s+22(?:\s|$)') {
    throw "C509 runtime smoke did not begin the cycle-fill calls at SP=0x22:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0xf9ed\s+22(?:\s|$)') {
    throw "C509 runtime smoke did not restore SP=0x22 after the cycle-fill calls:`n$simulatorOutput"
}
if ($c509IdataStackHighwater -gt 0xEF -or $c509SensorIndexStackHighwater -gt 0xEF -or $c509CoordinateStackHighwater -gt 0xEF -or $c509CycleFillRamStackHighwater -gt 0xEF) {
    throw ('C509 smoke stack watermark entered the 16-byte wrap guard ' +
        'at the top of IDATA: sensor-index=0x{0:X2}, coordinates=0x{1:X2}, ' +
        'RAM-cycle-fill=0x{2:X2}, INT6=0x{3:X2}.' -f `
        $c509SensorIndexStackHighwater, $c509CoordinateStackHighwater,
        $c509CycleFillRamStackHighwater, $c509IdataStackHighwater)
}
if ($simulatorOutput -notmatch '(?im)^0xb1\s+00\s+\.') {
    throw "The C509 startup hook did not clear SYSCON:`n$simulatorOutput"
}
if ($simulatorOutput -notmatch '(?im)^0xf400\s+01 01 01 01\b') {
    throw "C509 active calibration map was not captured into RAM:`n$simulatorOutput"
}
$stackSummary = 'upper-IDATA high-water: sensor-index 0x{0:X2}, coordinates 0x{1:X2}, RAM cycle-fill 0x{2:X2}, INT6 vector 0x{3:X2}; 16-byte wrap guard remains intact.' -f $c509SensorIndexStackHighwater, $c509CoordinateStackHighwater, $c509CycleFillRamStackHighwater, $c509IdataStackHighwater
Write-Output "C509 startup, RAM, Timer0, compare, and INT6 smoke passed; $stackSummary"

if ((-not (Test-Path -LiteralPath $knockWindowC509SmokeMapPath -PathType Leaf)) -or (-not (Test-Path -LiteralPath $knockWindowC509SmokeListingPath -PathType Leaf))) {
    throw 'SDCC did not create the dedicated C509 knock-window smoke map/listing.'
}
$knockWindowC509SmokeMap = Get-Content -LiteralPath $knockWindowC509SmokeMapPath -Raw
if ($knockWindowC509SmokeMap -notmatch '(?im)^\s+0000F8FC\s+_openj7_knock_window_smoke_resul\s+') {
    throw 'The C509 knock-window result must be at XDATA 0xF8FC.'
}
if ($knockWindowC509SmokeMap -notmatch '(?im)^\s+0000F8FD\s+_openj7_knock_window_initial_sp\s+') {
    throw 'The C509 knock-window initial-SP probe must be at XDATA 0xF8FD.'
}
if ($knockWindowC509SmokeMap -notmatch '(?im)^C:\s+00000000\s+s_HOME\s+') {
    throw 'The C509 reset vector is not linked at code address 0x0000.'
}
$knockWindowC509SmokeImage = Get-Content -LiteralPath $knockWindowC509SmokeImagePath -Raw
if ($knockWindowC509SmokeImage -notmatch '(?im)^:0300000002[0-9A-F]{4}[0-9A-F]{2}\s*$') {
    throw 'The C509 reset vector at 0x0000 does not jump to the startup routine.'
}
$knockWindowC509SmokeListing = Get-Content -LiteralPath $knockWindowC509SmokeListingPath -Raw
if ($knockWindowC509SmokeListing -notmatch '(?im)^\s*([0-9A-F]{6})\s+\d+\s+__sdcc_program_exit:') {
    throw 'SDCC did not expose the knock-window smoke exit address.'
}
$knockWindowC509SmokeExitAddress = [Convert]::ToUInt32($Matches[1], 16)
$knockWindowSimulatorCommands = @(
    'set mem sfr 0xB1 0xA5'
    'set bit 0xAF 1'
    ('break 0x{0:X4}' -f $knockWindowC509SmokeExitAddress)
    'run'
    'dump xram 0xF8FC 0xF8FD'
    'dump sfr 0x81 0x81'
    'dump sfr 0xB1 0xB1'
    'quit'
) -join "`n"
Push-Location $outputDirectory
try {
    $knockWindowSimulatorOutput = $knockWindowSimulatorCommands |
        & $simulatorPath -c - -q (Split-Path -Leaf $knockWindowC509SmokeImagePath) 2>&1 |
        Out-String
    $knockWindowSimulatorExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($knockWindowSimulatorExitCode -ne 0) {
    throw "C509 knock-window simulation failed ($knockWindowSimulatorExitCode):`n$knockWindowSimulatorOutput"
}
if ($knockWindowSimulatorOutput -notmatch '(?im)^0xf8fc\s+1f\s+92\s+\.\.') {
    throw "C509 knock-window value transform or Timer0 publication checks failed:`n$knockWindowSimulatorOutput"
}
if ($knockWindowSimulatorOutput -notmatch '(?im)^0x81 SP:.*0x90\b') {
    throw "C509 reset startup did not initialize SP to 0x90 before main:`n$knockWindowSimulatorOutput"
}
if ($knockWindowSimulatorOutput -notmatch '(?im)^0xb1\s+00\s+\.') {
    throw "C509 knock-window startup hook did not clear SYSCON:`n$knockWindowSimulatorOutput"
}
Write-Output 'C509 reset vector, IDATA shadow, SP=0x90 startup, knock-window transform, Timer0 publication, and RAM_72 protection passed.'

Get-Item -LiteralPath $imagePath, $c509RamSmokeImagePath, $knockWindowC509SmokeImagePath, $coreObjectPath, $ramObjectPath, $ramGridObjectPath, $codeReadObjectPath, $map16ObjectPath, $byteInterpolationObjectPath, $mathPrimitivesObjectPath, $eventPeriodObjectPath, $timer0EventObjectPath, $int6PhaseRecoveryObjectPath, $int6PhaseRecoveryC509ObjectPath, $int6PhaseEntryObjectPath, $int6PhaseIntervalObjectPath, $int6PhaseDecisionObjectPath, $int6PhaseMachineObjectPath, $int6EventCounterObjectPath, $int6CommonStateObjectPath, $int6CaptureWindowObjectPath, $int6Cc1CaptureObjectPath, $int6Cc1CaptureC509ObjectPath, $int6IgnitionSlotObjectPath, $int6IgnitionSlotC509ObjectPath, $int6KnockSampleObjectPath, $int6EventCounterC509ObjectPath, $timer0EventC509ObjectPath, $ccuCompareC509ObjectPath, $int6PhaseCompareC509ObjectPath, $int6CmuEventC509ObjectPath, $ccuEventValueObjectPath, $ccuEventScheduleObjectPath, $idleIgnitionObjectPath, $mapSensorDiagnosticObjectPath, $pressureAxisCoordinateObjectPath, $afrMapSelectionObjectPath, $specialXdataObjectPath, $ignitionMapSelectionObjectPath, $sparkTrimObjectPath, $byteStepObjectPath, $cycleFillMapSumObjectPath, $q8SetpointBlendObjectPath, $addFuelStateObjectPath, $crankObjectPath, $nPlusOneObjectPath, $extendedDiagObjectPath, $transportObjectPath, $uartObjectPath |
    Select-Object FullName, Length
