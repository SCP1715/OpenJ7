param(
    [string]$C51Path = 'C:\Keil_v5\C51\BIN\C51.exe',
    [string]$A51Path = 'C:\Keil_v5\C51\BIN\A51.exe',
    [string]$BL51Path = 'C:\Keil_v5\C51\BIN\BL51.exe',
    [string]$OH51Path = 'C:\Keil_v5\C51\BIN\OH51.exe',
    [string]$IncludeDirectory = 'C:\Keil_v5\C51\INC',
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build-keil-c509')
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $C51Path -PathType Leaf)) {
    throw "Keil C51 compiler not found: $C51Path"
}
if (-not (Test-Path -LiteralPath $BL51Path -PathType Leaf)) {
    throw "Keil BL51 linker not found: $BL51Path"
}
if (-not (Test-Path -LiteralPath $A51Path -PathType Leaf)) {
    throw "Keil A51 assembler not found: $A51Path"
}
if (-not (Test-Path -LiteralPath $OH51Path -PathType Leaf)) {
    throw "Keil OH51 object-to-HEX converter not found: $OH51Path"
}
if (-not (Test-Path -LiteralPath (Join-Path $IncludeDirectory 'REG509.H') -PathType Leaf)) {
    throw "C509 device header REG509.H not found in: $IncludeDirectory"
}

$sourceRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$sourcePath = Join-Path $sourceRoot 'tests\keil_c509_smoke.c'
$startupSourcePath = Join-Path $sourceRoot 'src\c509_startup_keil.a51'
$idataSourcePath = Join-Path $sourceRoot 'src\c509_idata_symbols.c'
$gridSourcePath = Join-Path $sourceRoot 'src\calibration_grid.c'
$ramSourcePath = Join-Path $sourceRoot 'src\calibration_ram.c'
$ramGridSourcePath = Join-Path $sourceRoot 'src\calibration_ram_grid.c'
$ramC509SourcePath = Join-Path $sourceRoot 'src\calibration_ram_c509.c'
$codeReadSourcePath = Join-Path $sourceRoot 'src\c509_code_read.c'
$tableLookupSourcePath = Join-Path $sourceRoot 'src\table_lookup.c'
$byteInterpolationSourcePath = Join-Path $sourceRoot 'src\byte_interpolation.c'
$mathPrimitivesSourcePath = Join-Path $sourceRoot 'src\math_primitives.c'
$eventPeriodSourcePath = Join-Path $sourceRoot 'src\event_period.c'
$timer0EventSourcePath = Join-Path $sourceRoot 'src\timer0_event.c'
$int6PhaseRecoverySourcePath = Join-Path $sourceRoot 'src\int6_phase_recovery.c'
$int6PhaseEntrySourcePath = Join-Path $sourceRoot 'src\int6_phase_entry.c'
$int6PhaseIntervalSourcePath = Join-Path $sourceRoot 'src\int6_phase_interval.c'
$int6PhaseDecisionSourcePath = Join-Path $sourceRoot 'src\int6_phase_decision.c'
$int6PhaseMachineSourcePath = Join-Path $sourceRoot 'src\int6_phase_machine.c'
$int6EventCounterSourcePath = Join-Path $sourceRoot 'src\int6_event_counter.c'
$int6EventRuntimeSourcePath = Join-Path $sourceRoot 'src\int6_event_runtime.c'
$int6EventRuntimeC509SourcePath = Join-Path $sourceRoot 'src\int6_event_runtime_c509.c'
$int6RuntimeContextSourcePath = Join-Path $sourceRoot 'src\int6_runtime_context.c'
$int6RuntimeContextC509SourcePath = Join-Path $sourceRoot 'src\int6_runtime_context_c509.c'
$int6CommonStateSourcePath = Join-Path $sourceRoot 'src\int6_common_state.c'
$int6CommonStateC509SourcePath = Join-Path $sourceRoot 'src\int6_common_state_c509.c'
$int6CaptureWindowSourcePath = Join-Path $sourceRoot 'src\int6_capture_window.c'
$int6Cc1CaptureSourcePath = Join-Path $sourceRoot 'src\int6_cc1_capture.c'
$int6Cc1CaptureC509SourcePath = Join-Path $sourceRoot 'src\int6_cc1_capture_c509.c'
$int6IgnitionSlotSourcePath = Join-Path $sourceRoot 'src\int6_ignition_slot.c'
$int6IgnitionSlotC509SourcePath = Join-Path $sourceRoot 'src\int6_ignition_slot_c509.c'
$int6KnockSampleSourcePath = Join-Path $sourceRoot 'src\int6_knock_sample.c'
$int6KnockSampleC509SourcePath = Join-Path $sourceRoot 'src\int6_knock_sample_c509.c'
$int6EventCounterC509SourcePath = Join-Path $sourceRoot 'src\int6_event_counter_c509.c'
$int6PhaseRecoveryC509SourcePath = Join-Path $sourceRoot 'src\int6_phase_recovery_c509.c'
$timer0EventC509SourcePath = Join-Path $sourceRoot 'src\timer0_event_c509.c'
$ccuCompareC509SourcePath = Join-Path $sourceRoot 'src\ccu_compare_c509.c'
$int6PhaseCompareC509SourcePath = Join-Path $sourceRoot 'src\int6_phase_compare_c509.c'
$int6CmuEventC509SourcePath = Join-Path $sourceRoot 'src\int6_cmu_event_c509.c'
$ccuEventValueSourcePath = Join-Path $sourceRoot 'src\ccu_event_value.c'
$ccuEventScheduleSourcePath = Join-Path $sourceRoot 'src\ccu_event_schedule.c'
$idleIgnitionSourcePath = Join-Path $sourceRoot 'src\idle_spark_correction.c'
$mapSensorDiagnosticSourcePath = Join-Path $sourceRoot 'src\map_sensor_diagnostic.c'
$pressureAxisCoordinateSourcePath = Join-Path $sourceRoot 'src\pressure_axis_coordinate.c'
$afrMapSelectionSourcePath = Join-Path $sourceRoot 'src\afr_map_selection.c'
$specialXdataSourcePath = Join-Path $sourceRoot 'src\map16_window.c'
$ignitionMapSelectionSourcePath = Join-Path $sourceRoot 'src\ignition_map_selection.c'
$sparkTrimSourcePath = Join-Path $sourceRoot 'src\spark_trim.c'
$byteStepSourcePath = Join-Path $sourceRoot 'src\byte_step.c'
$cycleFillMapSumSourcePath = Join-Path $sourceRoot 'src\cycle_fill.c'
$q8SetpointBlendSourcePath = Join-Path $sourceRoot 'src\q8_setpoint_blend.c'
$addFuelStateSourcePath = Join-Path $sourceRoot 'src\add_fuel_state.c'
$crankSourcePath = Join-Path $sourceRoot 'src\crank_trigger.c'
$nPlusOneSourcePath = Join-Path $sourceRoot 'src\crank_n_plus_one.c'
$knockWindowSourcePath = Join-Path $sourceRoot 'src\knock_window.c'
$knockWindowC509SourcePath = Join-Path $sourceRoot 'src\knock_window_c509.c'
$extendedDiagSourcePath = Join-Path $sourceRoot 'src\service_commands.c'
$transportSourcePath = Join-Path $sourceRoot 'src\diag_link.c'
$uartSourcePath = Join-Path $sourceRoot 'src\serial_clock.c'
$uartC509SourcePath = Join-Path $sourceRoot 'src\c509_serial.c'
$projectIncludeDirectory = Join-Path $sourceRoot 'include'
$configurationIncludeDirectory = Join-Path $sourceRoot 'cfg'
$outputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$objectPath = Join-Path $outputDirectory 'keil_c509_smoke.obj'
$startupObjectPath = Join-Path $outputDirectory 'c509_startup_keil.obj'
$startupListingPath = Join-Path $outputDirectory 'c509_startup_keil.lst'
$idataObjectPath = Join-Path $outputDirectory 'c509_idata_symbols.obj'
$idataListingPath = Join-Path $outputDirectory 'c509_idata_symbols.lst'
$listingPath = Join-Path $outputDirectory 'keil_c509_smoke.lst'
$absolutePath = Join-Path $outputDirectory 'keil_c509_smoke.abs'
$mapPath = Join-Path $outputDirectory 'keil_c509_smoke.m51'
$hexPath = Join-Path $outputDirectory 'keil_c509_smoke.hex'
$gridObjectPath = Join-Path $outputDirectory 'calibration_grid.obj'
$gridListingPath = Join-Path $outputDirectory 'calibration_grid.lst'
$ramObjectPath = Join-Path $outputDirectory 'calibration_ram.obj'
$ramListingPath = Join-Path $outputDirectory 'calibration_ram.lst'
$ramGridObjectPath = Join-Path $outputDirectory 'calibration_ram_grid.obj'
$ramC509ObjectPath = Join-Path $outputDirectory 'calibration_ram_c509.obj'
$ramC509ListingPath = Join-Path $outputDirectory 'calibration_ram_c509.lst'
$ramGridListingPath = Join-Path $outputDirectory 'calibration_ram_grid.lst'
$codeReadObjectPath = Join-Path $outputDirectory 'c509_code_read.obj'
$codeReadListingPath = Join-Path $outputDirectory 'c509_code_read.lst'
$tableLookupObjectPath = Join-Path $outputDirectory 'table_lookup.obj'
$tableLookupListingPath = Join-Path $outputDirectory 'table_lookup.lst'
$byteInterpolationObjectPath = Join-Path $outputDirectory 'byte_interpolation.obj'
$byteInterpolationListingPath = Join-Path $outputDirectory 'byte_interpolation.lst'
$mathPrimitivesObjectPath = Join-Path $outputDirectory 'math_primitives.obj'
$mathPrimitivesListingPath = Join-Path $outputDirectory 'math_primitives.lst'
$eventPeriodObjectPath = Join-Path $outputDirectory 'event_period.obj'
$eventPeriodListingPath = Join-Path $outputDirectory 'event_period.lst'
$timer0EventObjectPath = Join-Path $outputDirectory 'timer0_event.obj'
$timer0EventListingPath = Join-Path $outputDirectory 'timer0_event.lst'
$int6PhaseRecoveryObjectPath = Join-Path $outputDirectory 'int6_phase_recovery.obj'
$int6PhaseRecoveryListingPath = Join-Path $outputDirectory 'int6_phase_recovery.lst'
$int6PhaseRecoveryC509ObjectPath = Join-Path $outputDirectory 'int6_phase_recovery_c509.obj'
$int6PhaseRecoveryC509ListingPath = Join-Path $outputDirectory 'int6_phase_recovery_c509.lst'
$int6PhaseEntryObjectPath = Join-Path $outputDirectory 'int6_phase_entry.obj'
$int6PhaseEntryListingPath = Join-Path $outputDirectory 'int6_phase_entry.lst'
$int6PhaseIntervalObjectPath = Join-Path $outputDirectory 'int6_phase_interval.obj'
$int6PhaseIntervalListingPath = Join-Path $outputDirectory 'int6_phase_interval.lst'
$int6PhaseDecisionObjectPath = Join-Path $outputDirectory 'int6_phase_decision.obj'
$int6PhaseDecisionListingPath = Join-Path $outputDirectory 'int6_phase_decision.lst'
$int6PhaseMachineObjectPath = Join-Path $outputDirectory 'int6_phase_machine.obj'
$int6PhaseMachineListingPath = Join-Path $outputDirectory 'int6_phase_machine.lst'
$int6EventCounterObjectPath = Join-Path $outputDirectory 'int6_event_counter.obj'
$int6EventRuntimeObjectPath = Join-Path $outputDirectory 'int6_event_runtime.obj'
$int6EventRuntimeListingPath = Join-Path $outputDirectory 'int6_event_runtime.lst'
$int6EventRuntimeC509ObjectPath = Join-Path $outputDirectory 'int6_event_runtime_c509.obj'
$int6EventRuntimeC509ListingPath = Join-Path $outputDirectory 'int6_event_runtime_c509.lst'
$int6RuntimeContextObjectPath = Join-Path $outputDirectory 'int6_runtime_context.obj'
$int6RuntimeContextListingPath = Join-Path $outputDirectory 'int6_runtime_context.lst'
$int6RuntimeContextC509ObjectPath = Join-Path $outputDirectory 'int6_runtime_context_c509.obj'
$int6RuntimeContextC509ListingPath = Join-Path $outputDirectory 'int6_runtime_context_c509.lst'
$int6CommonStateObjectPath = Join-Path $outputDirectory 'int6_common_state.obj'
$int6CommonStateListingPath = Join-Path $outputDirectory 'int6_common_state.lst'
$int6CommonStateC509ObjectPath = Join-Path $outputDirectory 'int6_common_state_c509.obj'
$int6CommonStateC509ListingPath = Join-Path $outputDirectory 'int6_common_state_c509.lst'
$int6CaptureWindowObjectPath = Join-Path $outputDirectory 'int6_capture_window.obj'
$int6CaptureWindowListingPath = Join-Path $outputDirectory 'int6_capture_window.lst'
$int6Cc1CaptureObjectPath = Join-Path $outputDirectory 'int6_cc1_capture.obj'
$int6Cc1CaptureListingPath = Join-Path $outputDirectory 'int6_cc1_capture.lst'
$int6Cc1CaptureC509ObjectPath = Join-Path $outputDirectory 'int6_cc1_capture_c509.obj'
$int6Cc1CaptureC509ListingPath = Join-Path $outputDirectory 'int6_cc1_capture_c509.lst'
$int6IgnitionSlotObjectPath = Join-Path $outputDirectory 'int6_ignition_slot.obj'
$int6IgnitionSlotListingPath = Join-Path $outputDirectory 'int6_ignition_slot.lst'
$int6IgnitionSlotC509ObjectPath = Join-Path $outputDirectory 'int6_ignition_slot_c509.obj'
$int6IgnitionSlotC509ListingPath = Join-Path $outputDirectory 'int6_ignition_slot_c509.lst'
$int6KnockSampleObjectPath = Join-Path $outputDirectory 'int6_knock_sample.obj'
$int6KnockSampleListingPath = Join-Path $outputDirectory 'int6_knock_sample.lst'
$int6KnockSampleC509ObjectPath = Join-Path $outputDirectory 'int6_knock_sample_c509.obj'
$int6KnockSampleC509ListingPath = Join-Path $outputDirectory 'int6_knock_sample_c509.lst'
$int6EventCounterC509ObjectPath = Join-Path $outputDirectory 'int6_event_counter_c509.obj'
$int6EventCounterC509ListingPath = Join-Path $outputDirectory 'int6_event_counter_c509.lst'
$int6EventCounterListingPath = Join-Path $outputDirectory 'int6_event_counter.lst'
$timer0EventC509ObjectPath = Join-Path $outputDirectory 'timer0_event_c509.obj'
$timer0EventC509ListingPath = Join-Path $outputDirectory 'timer0_event_c509.lst'
$ccuCompareC509ObjectPath = Join-Path $outputDirectory 'ccu_compare_c509.obj'
$ccuCompareC509ListingPath = Join-Path $outputDirectory 'ccu_compare_c509.lst'
$int6PhaseCompareC509ObjectPath = Join-Path $outputDirectory 'int6_phase_compare_c509.obj'
$int6PhaseCompareC509ListingPath = Join-Path $outputDirectory 'int6_phase_compare_c509.lst'
$int6CmuEventC509ObjectPath = Join-Path $outputDirectory 'int6_cmu_event_c509.obj'
$int6CmuEventC509ListingPath = Join-Path $outputDirectory 'int6_cmu_event_c509.lst'
$ccuEventValueObjectPath = Join-Path $outputDirectory 'ccu_event_value.obj'
$ccuEventValueListingPath = Join-Path $outputDirectory 'ccu_event_value.lst'
$ccuEventScheduleObjectPath = Join-Path $outputDirectory 'ccu_event_schedule.obj'
$ccuEventScheduleListingPath = Join-Path $outputDirectory 'ccu_event_schedule.lst'
$idleIgnitionObjectPath = Join-Path $outputDirectory 'idle_ignition_correction.obj'
$idleIgnitionListingPath = Join-Path $outputDirectory 'idle_ignition_correction.lst'
$mapSensorDiagnosticObjectPath = Join-Path $outputDirectory 'map_sensor_diagnostic.obj'
$mapSensorDiagnosticListingPath = Join-Path $outputDirectory 'map_sensor_diagnostic.lst'
$pressureAxisCoordinateObjectPath = Join-Path $outputDirectory 'pressure_axis_coordinate.obj'
$pressureAxisCoordinateListingPath = Join-Path $outputDirectory 'pressure_axis_coordinate.lst'
$afrMapSelectionObjectPath = Join-Path $outputDirectory 'afr_map_selection.obj'
$afrMapSelectionListingPath = Join-Path $outputDirectory 'afr_map_selection.lst'
$specialXdataObjectPath = Join-Path $outputDirectory 'map16_special_xdata.obj'
$specialXdataListingPath = Join-Path $outputDirectory 'map16_special_xdata.lst'
$ignitionMapSelectionObjectPath = Join-Path $outputDirectory 'ignition_map_selection.obj'
$ignitionMapSelectionListingPath = Join-Path $outputDirectory 'ignition_map_selection.lst'
$sparkTrimObjectPath = Join-Path $outputDirectory 'spark_trim.obj'
$sparkTrimListingPath = Join-Path $outputDirectory 'spark_trim.lst'
$byteStepObjectPath = Join-Path $outputDirectory 'byte_step.obj'
$byteStepListingPath = Join-Path $outputDirectory 'byte_step.lst'
$cycleFillMapSumObjectPath = Join-Path $outputDirectory 'cycle_fill_map_sum.obj'
$cycleFillMapSumListingPath = Join-Path $outputDirectory 'cycle_fill_map_sum.lst'
$q8SetpointBlendObjectPath = Join-Path $outputDirectory 'q8_setpoint_blend.obj'
$q8SetpointBlendListingPath = Join-Path $outputDirectory 'q8_setpoint_blend.lst'
$addFuelStateObjectPath = Join-Path $outputDirectory 'add_fuel_state.obj'
$addFuelStateListingPath = Join-Path $outputDirectory 'add_fuel_state.lst'
$crankObjectPath = Join-Path $outputDirectory 'crank_trigger.obj'
$crankListingPath = Join-Path $outputDirectory 'crank_trigger.lst'
$nPlusOneObjectPath = Join-Path $outputDirectory 'crank_n_plus_one.obj'
$nPlusOneListingPath = Join-Path $outputDirectory 'crank_n_plus_one.lst'
$knockWindowObjectPath = Join-Path $outputDirectory 'knock_window.obj'
$knockWindowListingPath = Join-Path $outputDirectory 'knock_window.lst'
$knockWindowC509ObjectPath = Join-Path $outputDirectory 'knock_window_c509.obj'
$knockWindowC509ListingPath = Join-Path $outputDirectory 'knock_window_c509.lst'
$extendedDiagObjectPath = Join-Path $outputDirectory 'service_commands.obj'
$extendedDiagListingPath = Join-Path $outputDirectory 'service_commands.lst'
$transportObjectPath = Join-Path $outputDirectory 'diag_link.obj'
$transportListingPath = Join-Path $outputDirectory 'diag_link.lst'
$uartObjectPath = Join-Path $outputDirectory 'serial_clock.obj'
$uartListingPath = Join-Path $outputDirectory 'serial_clock.lst'
$uartC509ObjectPath = Join-Path $outputDirectory 'c509_serial.obj'
$uartC509ListingPath = Join-Path $outputDirectory 'c509_serial.lst'

& $C51Path $sourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($objectPath)" "PRINT($listingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 SFR smoke test ($LASTEXITCODE)."
}

& $A51Path $startupSourcePath "OBJECT($startupObjectPath)" "PRINT($startupListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil A51 failed to assemble the C509 reset startup ($LASTEXITCODE)."
}

& $C51Path $idataSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($idataObjectPath)" "PRINT($idataListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 IDATA mirror ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $objectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $objectPath"
}

& $C51Path $crankSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($crankObjectPath)" "PRINT($crankListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the crank trigger core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $crankObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $crankObjectPath"
}

& $C51Path $nPlusOneSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($nPlusOneObjectPath)" "PRINT($nPlusOneListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the N+1 crank trigger core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $nPlusOneObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $nPlusOneObjectPath"
}

& $C51Path $knockWindowSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($knockWindowObjectPath)" "PRINT($knockWindowListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the knock-window index producer ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $knockWindowObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $knockWindowObjectPath"
}

& $C51Path $knockWindowC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($knockWindowC509ObjectPath)" "PRINT($knockWindowC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 knock-window initializer ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $knockWindowC509ObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $knockWindowC509ObjectPath"
}

& $C51Path $timer0EventSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($timer0EventObjectPath)" "PRINT($timer0EventListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the Timer0 event planner ($LASTEXITCODE)."
}
& $C51Path $int6PhaseRecoverySourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseRecoveryObjectPath)" "PRINT($int6PhaseRecoveryListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 phase recovery model ($LASTEXITCODE)."
}
& $C51Path $int6PhaseRecoveryC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseRecoveryC509ObjectPath)" "PRINT($int6PhaseRecoveryC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 INT6 phase-reset adapter ($LASTEXITCODE)."
}
& $C51Path $int6PhaseEntrySourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseEntryObjectPath)" "PRINT($int6PhaseEntryListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 phase-entry model ($LASTEXITCODE)."
}
& $C51Path $int6PhaseIntervalSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseIntervalObjectPath)" "PRINT($int6PhaseIntervalListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 interval classifier ($LASTEXITCODE)."
}
& $C51Path $int6PhaseDecisionSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseDecisionObjectPath)" "PRINT($int6PhaseDecisionListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the composed INT6 phase decision ($LASTEXITCODE)."
}
& $C51Path $int6PhaseMachineSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseMachineObjectPath)" "PRINT($int6PhaseMachineListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 phase-state machine ($LASTEXITCODE)."
}
& $C51Path $int6EventRuntimeSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6EventRuntimeObjectPath)" "PRINT($int6EventRuntimeListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the composed INT6 event runtime ($LASTEXITCODE)."
}
& $C51Path $int6RuntimeContextSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6RuntimeContextObjectPath)" "PRINT($int6RuntimeContextListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the persistent INT6 runtime context ($LASTEXITCODE)."
}
& $C51Path $int6EventCounterSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6EventCounterObjectPath)" "PRINT($int6EventCounterListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 event-counter model ($LASTEXITCODE)."
}
& $C51Path $int6CommonStateSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6CommonStateObjectPath)" "PRINT($int6CommonStateListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 common-state model ($LASTEXITCODE)."
}
& $C51Path $int6CommonStateC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6CommonStateC509ObjectPath)" `
    "PRINT($int6CommonStateC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 INT6 common-state adapter ($LASTEXITCODE)."
}
& $C51Path $int6CaptureWindowSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6CaptureWindowObjectPath)" `
    "PRINT($int6CaptureWindowListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 capture-window model ($LASTEXITCODE)."
}
& $C51Path $int6Cc1CaptureSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6Cc1CaptureObjectPath)" "PRINT($int6Cc1CaptureListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 CC1 capture model ($LASTEXITCODE)."
}
& $C51Path $int6Cc1CaptureC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6Cc1CaptureC509ObjectPath)" `
    "PRINT($int6Cc1CaptureC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 CC1 capture adapter ($LASTEXITCODE)."
}
& $C51Path $int6IgnitionSlotSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6IgnitionSlotObjectPath)" `
    "PRINT($int6IgnitionSlotListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 ignition-slot model ($LASTEXITCODE)."
}

& $C51Path $int6IgnitionSlotC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6IgnitionSlotC509ObjectPath)" `
    "PRINT($int6IgnitionSlotC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 ignition-slot adapter ($LASTEXITCODE)."
}

& $C51Path $int6KnockSampleSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6KnockSampleObjectPath)" `
    "PRINT($int6KnockSampleListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 knock-sample model ($LASTEXITCODE)."
}
& $C51Path $int6KnockSampleC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6KnockSampleC509ObjectPath)" `
    "PRINT($int6KnockSampleC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 INT6 knock-sample adapter ($LASTEXITCODE)."
}
& $C51Path $int6EventCounterC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6EventCounterC509ObjectPath)" `
    "PRINT($int6EventCounterC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 INT6 event-counter adapter ($LASTEXITCODE)."
}
& $C51Path $timer0EventC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($timer0EventC509ObjectPath)" "PRINT($timer0EventC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 Timer0 adapter ($LASTEXITCODE)."
}
& $C51Path $ccuCompareC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($ccuCompareC509ObjectPath)" "PRINT($ccuCompareC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 compare adapter ($LASTEXITCODE)."
}
& $C51Path $int6PhaseCompareC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6PhaseCompareC509ObjectPath)" `
    "PRINT($int6PhaseCompareC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 phase compare adapter ($LASTEXITCODE)."
}
& $C51Path $int6CmuEventC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6CmuEventC509ObjectPath)" `
    "PRINT($int6CmuEventC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the INT6 CMU event adapter ($LASTEXITCODE)."
}
& $C51Path $int6EventRuntimeC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6EventRuntimeC509ObjectPath)" `
    "PRINT($int6EventRuntimeC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 INT6 event runtime adapter ($LASTEXITCODE)."
}
& $C51Path $int6RuntimeContextC509SourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($int6RuntimeContextC509ObjectPath)" `
    "PRINT($int6RuntimeContextC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the live C509 INT6 runtime ($LASTEXITCODE)."
}
& $C51Path $ccuEventValueSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($ccuEventValueObjectPath)" "PRINT($ccuEventValueListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the event compare calculation ($LASTEXITCODE)."
}
& $C51Path $ccuEventScheduleSourcePath `
    "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" `
    "OBJECT($ccuEventScheduleObjectPath)" "PRINT($ccuEventScheduleListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the compare event scheduler ($LASTEXITCODE)."
}

Push-Location -LiteralPath $outputDirectory
try {
    & $BL51Path 'keil_c509_smoke.obj,c509_startup_keil.obj,c509_idata_symbols.obj,timer0_event.obj,int6_phase_recovery.obj,int6_phase_recovery_c509.obj,int6_phase_entry.obj,timer0_event_c509.obj,int6_knock_sample.obj,int6_knock_sample_c509.obj' `
        'TO keil_c509_smoke.abs' `
        'PRINT(keil_c509_smoke.m51)'
    if ($LASTEXITCODE -ne 0) {
        throw "Keil BL51 failed to link the C509 SFR smoke target ($LASTEXITCODE)."
    }
}
finally {
    Pop-Location
}
if ((-not (Test-Path -LiteralPath $absolutePath -PathType Leaf)) -or
    (-not (Test-Path -LiteralPath $mapPath -PathType Leaf))) {
    throw 'Keil BL51 returned success without an absolute image and map file.'
}
$mapText = Get-Content -LiteralPath $mapPath -Raw
foreach ($address in @('0074H', '0075H')) {
    if ($mapText -notmatch "(?im)^\s*IDATA\s+$address\s+0001H\s+ABSOLUTE\s*$") {
        throw "Keil map does not place the Timer0 capture byte at IDATA $address."
    }
}
if ($mapText -notmatch '(?im)^\s*XDATA\s+FF00H\s+0033H\s+ABSOLUTE\s*$') {
    throw 'Keil map does not reserve the upper-IDATA shadow at XDATA 0xFF00..0xFF32.'
}
if ($mapText -notmatch '(?im)^\s*IDATA\s+([0-9A-F]{4})H\s+0001H\s+UNIT\s+\?STACK\s*$') {
    throw 'Keil map does not identify the C51 return-stack segment.'
}
$stackBase = [Convert]::ToInt32($Matches[1], 16)
if ($stackBase -gt 0x8F) {
    throw "C51 return stack starts at IDATA 0x$($Matches[1]), overlapping the captured upper-IDATA range."
}

Push-Location -LiteralPath $outputDirectory
try {
    & $OH51Path 'keil_c509_smoke.abs' 'HEXFILE(keil_c509_smoke.hex)'
    if ($LASTEXITCODE -ne 0) {
        throw "Keil OH51 failed to create the smoke HEX image ($LASTEXITCODE)."
    }
}
finally {
    Pop-Location
}
if (-not (Test-Path -LiteralPath $hexPath -PathType Leaf)) {
    throw "Keil OH51 returned success but did not create: $hexPath"
}
$hexLines = Get-Content -LiteralPath $hexPath
if ($hexLines.Count -lt 2 -or $hexLines[-1] -ne ':00000001FF') {
    throw 'Keil OH51 output is missing Intel HEX records or the EOF record.'
}
foreach ($line in $hexLines) {
    if ($line -notmatch '^:([0-9A-Fa-f]{2})([0-9A-Fa-f]{4})([0-9A-Fa-f]{2})([0-9A-Fa-f]*)([0-9A-Fa-f]{2})$') {
        throw "Keil OH51 emitted a malformed Intel HEX record: $line"
    }
    $byteCount = [Convert]::ToInt32($Matches[1], 16)
    if ($Matches[4].Length -ne 2 * $byteCount) {
        throw "Intel HEX record has an inconsistent byte count: $line"
    }
    $sum = 0
    for ($index = 1; $index -lt $Matches.Count; ++$index) {
        for ($offset = 0; $offset -lt $Matches[$index].Length; $offset += 2) {
            $sum += [Convert]::ToInt32($Matches[$index].Substring($offset, 2), 16)
        }
    }
    if (($sum -band 0xFF) -ne 0) {
        throw "Intel HEX record checksum is invalid: $line"
    }
}
if (-not ($hexLines | Where-Object { $_ -match '^:0300000002[0-9A-Fa-f]{4}[0-9A-Fa-f]{2}$' })) {
    throw 'Keil smoke HEX does not contain an LJMP at the reset vector 0x0000.'
}
if (-not ($hexLines | Where-Object { $_ -match '^:03006B0002[0-9A-Fa-f]{4}[0-9A-Fa-f]{2}$' })) {
    throw 'Keil smoke HEX does not contain an LJMP at the C509 INT6 vector 0x006B.'
}

& $C51Path $gridSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($gridObjectPath)" "PRINT($gridListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the calibration grid core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $gridObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $gridObjectPath"
}

& $C51Path $ramSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($ramObjectPath)" "PRINT($ramListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the RAM calibration core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $ramObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $ramObjectPath"
}

& $C51Path $ramGridSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($ramGridObjectPath)" "PRINT($ramGridListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the RAM-backed grid sampler ($LASTEXITCODE)."
}

& $C51Path $ramC509SourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($ramC509ObjectPath)" "PRINT($ramC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 internal-XRAM calibration adapter ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $ramC509ObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $ramC509ObjectPath"
}
if (-not (Test-Path -LiteralPath $ramGridObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $ramGridObjectPath"
}

& $C51Path $codeReadSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($codeReadObjectPath)" "PRINT($codeReadListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 code-space reader ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $codeReadObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $codeReadObjectPath"
}

& $C51Path $tableLookupSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($tableLookupObjectPath)" "PRINT($tableLookupListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 map lookup core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $tableLookupObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $tableLookupObjectPath"
}

& $C51Path $byteInterpolationSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($byteInterpolationObjectPath)" "PRINT($byteInterpolationListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 byte interpolation core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $byteInterpolationObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $byteInterpolationObjectPath"
}

& $C51Path $mathPrimitivesSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($mathPrimitivesObjectPath)" "PRINT($mathPrimitivesListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 math primitive core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $mathPrimitivesObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $mathPrimitivesObjectPath"
}

& $C51Path $eventPeriodSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($eventPeriodObjectPath)" "PRINT($eventPeriodListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the event-period path ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $eventPeriodObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $eventPeriodObjectPath"
}

& $C51Path $idleIgnitionSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($idleIgnitionObjectPath)" "PRINT($idleIgnitionListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 idle-ignition model ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $idleIgnitionObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $idleIgnitionObjectPath"
}

& $C51Path $mapSensorDiagnosticSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($mapSensorDiagnosticObjectPath)" "PRINT($mapSensorDiagnosticListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 MAP diagnostic model ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $mapSensorDiagnosticObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $mapSensorDiagnosticObjectPath"
}

& $C51Path $pressureAxisCoordinateSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($pressureAxisCoordinateObjectPath)" "PRINT($pressureAxisCoordinateListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 pressure-axis model ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $pressureAxisCoordinateObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $pressureAxisCoordinateObjectPath"
}

& $C51Path $afrMapSelectionSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($afrMapSelectionObjectPath)" "PRINT($afrMapSelectionListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 AFR map selector ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $afrMapSelectionObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $afrMapSelectionObjectPath"
}

& $C51Path $specialXdataSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($specialXdataObjectPath)" "PRINT($specialXdataListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 special-map XDATA reader ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $specialXdataObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $specialXdataObjectPath"
}

& $C51Path $ignitionMapSelectionSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($ignitionMapSelectionObjectPath)" "PRINT($ignitionMapSelectionListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 ignition map selector ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $ignitionMapSelectionObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $ignitionMapSelectionObjectPath"
}

& $C51Path $sparkTrimSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($sparkTrimObjectPath)" "PRINT($sparkTrimListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the spark-trim stage ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $sparkTrimObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $sparkTrimObjectPath"
}

& $C51Path $byteStepSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($byteStepObjectPath)" "PRINT($byteStepListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the byte-state module ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $byteStepObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $byteStepObjectPath"
}

& $C51Path $cycleFillMapSumSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($cycleFillMapSumObjectPath)" "PRINT($cycleFillMapSumListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 cycle-fill map stage ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $cycleFillMapSumObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $cycleFillMapSumObjectPath"
}

& $C51Path $q8SetpointBlendSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($q8SetpointBlendObjectPath)" "PRINT($q8SetpointBlendListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 Q8 blend model ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $q8SetpointBlendObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $q8SetpointBlendObjectPath"
}

& $C51Path $addFuelStateSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($addFuelStateObjectPath)" "PRINT($addFuelStateListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 additive-fuel reset model ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $addFuelStateObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $addFuelStateObjectPath"
}

& $C51Path $extendedDiagSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($extendedDiagObjectPath)" "PRINT($extendedDiagListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 extended-diagnostics core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $extendedDiagObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $extendedDiagObjectPath"
}

& $C51Path $transportSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($transportObjectPath)" "PRINT($transportListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 serial-frame core ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $transportObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $transportObjectPath"
}

& $C51Path $uartSourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($uartObjectPath)" "PRINT($uartListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the OpenJ7 baud calculator ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $uartObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $uartObjectPath"
}

& $C51Path $uartC509SourcePath "INCDIR($IncludeDirectory;$projectIncludeDirectory;$configurationIncludeDirectory)" "OBJECT($uartC509ObjectPath)" "PRINT($uartC509ListingPath)"
if ($LASTEXITCODE -ne 0) {
    throw "Keil C51 failed to compile the C509 UART register driver ($LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $uartC509ObjectPath -PathType Leaf)) {
    throw "Keil C51 returned success but did not create: $uartC509ObjectPath"
}

Get-Item -LiteralPath $objectPath, $startupObjectPath, $idataObjectPath, $absolutePath, $mapPath, $hexPath, $gridObjectPath, $ramObjectPath, $ramGridObjectPath, $codeReadObjectPath, $tableLookupObjectPath, $byteInterpolationObjectPath, $mathPrimitivesObjectPath, $eventPeriodObjectPath, $int6PhaseRecoveryObjectPath, $int6PhaseRecoveryC509ObjectPath, $int6PhaseEntryObjectPath, $int6PhaseIntervalObjectPath, $int6PhaseDecisionObjectPath, $int6PhaseMachineObjectPath, $int6EventCounterObjectPath, $int6CommonStateObjectPath, $int6CaptureWindowObjectPath, $int6Cc1CaptureObjectPath, $int6Cc1CaptureC509ObjectPath, $int6IgnitionSlotObjectPath, $int6IgnitionSlotC509ObjectPath, $int6EventCounterC509ObjectPath, $idleIgnitionObjectPath, $mapSensorDiagnosticObjectPath, $pressureAxisCoordinateObjectPath, $afrMapSelectionObjectPath, $specialXdataObjectPath, $ignitionMapSelectionObjectPath, $sparkTrimObjectPath, $byteStepObjectPath, $cycleFillMapSumObjectPath, $q8SetpointBlendObjectPath, $addFuelStateObjectPath, $crankObjectPath, $nPlusOneObjectPath, $extendedDiagObjectPath, $transportObjectPath, $uartObjectPath, $uartC509ObjectPath, $ccuCompareC509ObjectPath, $ccuEventValueObjectPath, $ccuEventScheduleObjectPath |
    Select-Object FullName, Length
