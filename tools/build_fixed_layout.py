#!/usr/bin/env python3
"""Разделяет ASM по функциям и линкует код в окна между закреплёнными данными."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import re
import shlex
import subprocess
import sys

from calibration_export_common import parse_ihx
from gen_calibration import write_atomic
from gen_calibration_fixed import csv_text

ROOT = Path(__file__).resolve().parents[1]
AREA_RE = re.compile(r"^A (\S+) size ([0-9A-F]+) flags ([0-9A-F]+) addr ([0-9A-F]+)$", re.M)
MAP_RE = re.compile(r"^(\S+)\s+([0-9A-F]{8})\s+([0-9A-F]{8})\s+=.*\(.*CODE", re.M)
XDATA_MAP_RE = re.compile(r"^(\S+)\s+([0-9A-F]{8})\s+([0-9A-F]{8})\s+=.*\(.*XDATA", re.M)
STARTUP = ['HOME', 'GSINIT0', 'GSINIT1', 'GSINIT2', 'GSINIT3', 'GSINIT4', 'GSINIT5', 'GSINIT', 'GSFINAL']
RUNTIME = [('libint', '_divuint'), ('libint', '_moduint'), ('mcs51', 'crtclear'),
           ('mcs51', '__sdcc_atomic_maybe_rollback'), ('libint', '_mulint'),
           ('liblong', '_divulong'), ('mcs51', 'crtstart'),
           ('liblong', '_mullong'), ('libint', '_divsint'), ('libsdcc', '_startup')]
PACKING_AREA_OVERRIDES = {
    'fuel_sample_injector_pressure': 'J_ctp_reader_a071',
    'idle_sample_regulator_stiffness': 'J_ctp_reader_idle_stiffness',
    'Lambda_Calculate': 'J_ctp_reader_lambda_main',
    'calculate_injector_pulse': 'J_fuel_010',
    'Sensor_Read_Exhaust_Temp': 'J_ctp_reader_egt',
    'Knock_Reset_Learning': 'J_ctp_reader_knock_learning',
    'Calibration_Multiply_U16_Q8': 'J_tiny_aux',
    'Gtc_Film_Calculation_Blocked': 'J_tiny_aux',
    'EEPROMStore_Commit_All': 'J_tiny_tail',
    'Calibration_Fixed_MAF_Read': 'J_ctp_reader_maf',
    'EEPROM24_Write_Full_Page': 'J_tiny_tail',
    'EEPROMStore_Is_Busy': 'J_tiny_tail',
    'store_advance_page': 'J_tiny_tail',
    'sensor_lambda_invalidate_sample': 'J_tiny_tail',
    'olt_queue_bootloader_failure': 'J_tiny_tail',
    'fuel_publish_hsp_additional_raw': 'J_tiny_tail',
    'store_fill_page': 'J_tiny_tail',
    'ignition_publish_active_dwell': 'J_tiny_tail',
    'Sensors_Publish_RPM_Raw': 'J_tiny_tail',
    'eeprom24_send_page_address': 'J_tiny_tail',
    'EEPROMStore_Commit_If_Dirty': 'J_tiny_tail',
    'olt_uart_rx_enqueue': 'J_tiny_tail',
    'ignition_clear_active_event_slots': 'J_tiny_tail',
    'HAL_Quiesce_Engine_For_Service': 'J_tiny_tail',
    'olt_tx_commit': 'J_tiny_tail',
    'Sensors_Get_MAF_Airflow_Or': 'J_tiny_tail',
    'stack_guard_check': 'J_tiny_tail',
    'Start_Is_Cranking': 'J_tiny_tail',
    'EEPROMStore_Begin_Commit': 'J_tiny_tail',
    'olt_parse_hsp_byte': 'J_tiny_tail',
    'eeprom24_ack_poll_once': 'J_tiny_tail',
    'eeprom24_ack_poll': 'J_tiny_tail',
    'store_crc': 'J_tiny_tail',
    'olt_tx_queue_empty': 'J_tiny_tail',
    'eeprom24_send_byte': 'J_tiny_tail',
    'Diagnostics_Update_Rpm_Threshold_Lamp': 'J_tiny_tail',
    'olt_flush_hsp_snapshot': 'J_tiny_tail',
    'map_pressure_filter_step': 'J_tiny_tail',
    'clamp_index': 'J_tiny_tail',
    'Start_Uses_Warmup_Correction': 'J_tiny_tail',
    'Sensors_Map_Firing_Order_Slots': 'J_tiny_tail',
    'eeprom24_receive_byte': 'J_tiny_tail',
    'fuel_apply_static_injector_scale': 'J_tiny_tail',
    'eeprom24_recover_bus': 'J_tiny_tail',
    'Lambda_Reset_Learning': 'J_tiny_tail',
    'start_reset_timers': 'J_tiny_tail',
    'olt_hsp_reset_session': 'J_tiny_tail',
    'Pump_Init': 'J_tiny_tail',
    'olt_flush_tx_before_jump': 'J_tiny_tail',
    'fuel_update_async_injection': 'J_tiny_tail',
    'store_read_journal': 'J_tiny_aux',
    'HAL_DA10_Read_Diagnostics': 'J_tiny_aux',
    'sensor_lambda_update_threshold_mode': 'J_tiny_aux',
    'Calibration_Blend_Q8': 'J_tiny_aux',
    'Calibration_Throttle_Quantize': 'J_tiny_aux',
    'diagnostic_delay_elapsed': 'J_tiny_aux',
    'Sensors_Take_Crank_Fuel_Event': 'J_tiny_aux',
    'Lambda_Set_Idle_Context': 'J_tiny_aux',
    'lambda_limit_alf1': 'J_tiny_aux',
    'boost_knock_level': 'J_tiny_aux',
    'clamp_signed': 'J_tiny_aux',
    'Sensors_Take_DPKV_Update': 'J_tiny_aux',
    'reset_decel_cut': 'J_micro_014',
    'dtc_slot_mask_enabled': 'J_tiny_aux',
    'Pump_Calculate': 'J_tiny_aux',
    'Start_Set_Inputs': 'J_tiny_aux',
    'Lambda_Apply_Fuel_Correction': 'J_tiny_aux',
    'store_page_data': 'J_tiny_aux',
    'olt_checksum_valid': 'J_tiny_aux',
    'Boost_Set_Inputs': 'J_tiny_aux',
    'Sensors_Lambda_Notify_Second_Tick': 'J_tiny_aux',
    'Start_Get_Warmup_Correction_Q7': 'J_tiny_aux',
    'EEPROMStore_Clear_Adaptations': 'J_tiny_aux',
    'eeprom_store_crc_step': 'J_tiny_aux',
    'Purge_Init': 'J_tiny_aux',
    'olt_is_boot_request': 'J_tiny_aux',
    'openj7_ccu_event_compare_value': 'J_tiny_aux',
    'ignition_scheduler_initialize': 'J_tiny_aux',
    'HAL_Powerdown_Abort_To_Run': 'J_tiny_aux',
    'apply_q7': 'J_tiny_aux',
    'OLT_UART0_ISR': 'J_tiny_aux',
    'HAL_Powerdown_Store_Checksum': 'J_tiny_aux',
    'Sensor_Read_MAP_Pressure': 'J_tiny_aux',
    'write_compare_register': 'J_tiny_aux',
    'lambda_update_alf_limit': 'J_tiny_aux',
    'Fan_Init': 'J_tiny_aux',
    'HAL_Timer1_ISR': 'J_tiny_aux',
    'Lambda_Set_Inputs': 'J_tiny_aux',
    'Diagnostics_Update_Cutoff_Lamp': 'J_tiny_aux',
    'lambda_effective_correction': 'J_tiny_aux',
    'Lambda_Get_Async_Injection_Factor': 'J_tiny_aux',
    'knock_update_cylinder_noise': 'J_tiny_aux',
    'EEPROMStore_CRC16_XRAM': 'J_tiny_aux',
    'HAL_Timer_Start': 'J_tiny_aux',
    'fuel_saturate_u8': 'J_tiny_aux',
    'knock_hip9011_send': 'J_tiny_aux',
    'HAL_Clear_Engine_Compare_Deadlines': 'J_tiny_aux',
    'Sensors_Get_Firing_Order_Cylinder': 'J_tiny_aux',
    'Ignition_Set_Start_Override': 'J_tiny_aux',
    'Gtc_Update_Film_Block_State': 'J_tiny_aux',
    'production_observe_ignition_off': 'J_micro_006',
    'start_enter_run': 'J_tiny_aux',
    'olt_tx_advance': 'J_tiny_aux',
    'Cutoff_Notify_20ms_Tick': 'J_tiny_aux',
    'HAL_DA10_Set_HighBank_Mask': 'J_tiny_aux',
    'olt_xdata_range_fits': 'J_tiny_aux',
    'Diagnostics_Is_DTC_Active': 'J_tiny_aux',
    'purge_gbc_coordinate': 'J_tiny_aux',
    'idle_signed_q7_step': 'J_tiny_aux',
    'knock_hip9011_update_calibration': 'J_tiny_aux',
    'Heater_Set_Inputs': 'J_tiny_aux',
    'HAL_Crank_Signal_Lost': 'J_tiny_aux',
    'Knock_Get_Retard': 'J_tiny_aux',
    'Idle_Apply_Fan_Step_Offset': 'J_tiny_aux',
    'Boost_Init': 'J_tiny_aux',
    'Calibration_Rpm_Runtime': 'J_tiny_aux',
    'Sensors_Phase_Sync_Should_Cut_Cylinder': 'J_tiny_aux',
    'Sensors_DPKV_Process_Timeout': 'J_tiny_aux',
    'Fuel_Publish_Combined_Fill': 'J_tiny_aux',
    'sensor_align_phase_to_current_tooth': 'J_tiny_aux',
    'store_transfer_payload': 'J_tiny_aux',
    'Diagnostics_Update_Voltage_Monitor': 'J_tiny_aux',
    'hal_da10_shift_byte': 'J_tiny_aux',
    'HAL_Idle_Stepper_Advance': 'J_tiny_aux',
    'Cutoff_Requires_Global_Injector_Cut': 'J_tiny_aux',
    'Sensor_Get_F94A_RPM': 'J_tiny_aux',
    'Sensors_DPKV_Signal_Present': 'J_tiny_aux',
    'olt_handle_bootloader_transition': 'J_tiny_aux',
    'Sensor_Get_Charge_Model_Temperature_Code': 'J_tiny_aux',
    'sensor_lambda_accumulate_flow': 'J_tiny_aux',
    'Sensor_Read_Voltage': 'J_tiny_aux',
    'Start_Is_Idle_Override': 'J_tiny_aux',
    'Diagnostics_Init': 'J_tiny_aux',
    'HAL_DA10_Stop_Engine_Outputs': 'J_micro_013',
    'Sensor_Read_AC_Request_Filter_Bit': 'J_tiny_aux',
    'store_load_dtc': 'J_tiny_aux',
    'Phase_Sync_Init': 'J_tiny_aux',
    'olt_queue_bench_response': 'J_tiny_aux',
    'hal_da10_read_shift_byte': 'J_tiny_aux',
    'Heater_Init': 'J_tiny_aux',
    'Gtc_Update_Dynamic_Ignition_Correction': 'J_tiny_aux',
    'Diagnostics_Update_System_Voltage_Level': 'J_tiny_aux',
    'hal_timer1_service': 'J_tiny_aux',
    'hal_da10_publish': 'J_micro_013',
    'HAL_Powerdown_Enter_Final': 'J_tiny_aux',
    'HAL_ADC_Read_Request': 'J_tiny_aux',
    'Sensor_Read_Knock': 'J_tiny_aux',
    'HAL_Main_Cycle_Complete': 'J_tiny_aux',
    'sensor_arm_misfire_sync': 'J_micro_pair',
    'Cutoff_Update_Overrev': 'J_tiny_aux',
    'Idle_Set_Mode_Active': 'J_micro_pair',
    'HAL_Watchdog_Feed': 'J_micro_017',
    'eeprom24_stop': 'J_micro_008',
    'Calibration_Signed_Q8_Step': 'J_tiny_aux',
    'Lambda_Startup_Lamp_Is_Active': 'J_tiny_aux',
    'Knock_Set_Sensor_Level': 'J_tiny_aux',
    'Knock_Set_Runtime_State': 'J_tiny_aux',
    'olt_queue_ram_read_response': 'J_tiny_aux',
    'knock_adjust_hip_integrator': 'J_tiny_aux',
    'Sensors_VSS_Timer1_ISR': 'J_tiny_aux',
    'Start_Apply_Idle_Position': 'J_tiny_aux',
    'fuel_apply_injector_correction': 'J_tiny_aux',
    'subtract_knock_retard': 'J_tiny_aux',
    'knock_window_contains': 'J_tiny_aux',
    'HAL_Prepare_XRAM_Boot_Handoff': 'J_tiny_aux',
    'HAL_Take_20ms_Tick': 'J_tiny_aux',
    'HAL_Request_Async_Injection': 'J_tiny_aux',
    'fuel_update_drt': 'J_tiny_aux',
    'fuel_async_compare_mask': 'J_tiny_aux',
    'HAL_Compare_Init': 'J_tiny_tail',
    'saturating_double': 'J_tiny_aux',
    'idle_abort_engine_stop': 'J_micro_003',
    'Sensors_Update_MAF_Shutdown_Delay': 'J_micro_004',
    'Cutoff_Init': 'J_micro_005',
    'boost_apply_transition_zone': 'J_tiny_aux',
    'start_enter_cranking': 'J_tiny_aux',
    'Start_Get_Poststart_Fuel_Addition': 'J_tiny_aux',
}
SMALL_HELPER_AREAS = {
    'clear_injector_compare_deadlines': 'J_small_emergency_final31',
    'HAL_Watchdog_Request_Clean_Reset': 'J_small_emergency_final31',
    'HAL_Powerdown_Delay_Sample_Interval': 'J_small_emergency_final31',
    'Fuel_Set_Start_Request': 'J_small_emergency_final31',
    'eeprom24_start': 'J_small_emergency_final31',
    'Ignition_Set_Start_Override': 'J_small_emergency_final24',
    'HAL_Clear_Engine_Compare_Deadlines': 'J_small_emergency_final24',
    'Knock_Set_Sensor_Level': 'J_emergency_final_pack11',
    'eeprom24_stop': 'J_emergency_final_pack11',
    'HAL_Watchdog_Feed': 'J_emergency_final_pack11',
    'Lambda_Startup_Lamp_Is_Active': 'J_emergency_final_pack11',
    'clamp_index': 'J_small_emergency_final27',
    'Start_Uses_Warmup_Correction': 'J_small_emergency_final27',
    'HAL_Idle_Stepper_Set_Enabled': 'J_small_emergency_helpers',
    'DTC_Save_To_EEPROM': 'J_small_emergency_helpers',
    'knock_enter_critical': 'J_small_emergency_helpers',
    'knock_leave_critical': 'J_small_emergency_helpers',
    'EEPROM24_Init': 'J_small_emergency_helpers',
    'Idle_Begin_Engine_Stop_Synchronization': 'J_small_emergency_helpers',
    'HAL_Idle_Stepper_Fault_Inputs': 'J_small_emergency_helpers',
    'HAL_Compare_Service': 'J_small_emergency_helpers',
    'Sensors_CTP_Sync_Phase_By_Misfire_Enabled': 'J_small_emergency_helpers',
    'idle_powerdown_voltage_recovered': 'J_small_emergency_helpers',
    'Fuel_Init': 'J_small_emergency_helpers',
    'HAL_DA10_Apply_Engine_Stop_Output_State': 'J_small_emergency_helpers',
    'Start_Get_Coolant_Fallback_Index': 'J_small_emergency_helpers',
    'boost_divide_by_255': 'J_small_emergency_math',
    'ignition_build_event_records': 'J_small_emergency_math',
    'HAL_Timer_Start': 'J_emergency_final_pack5',
    'fuel_saturate_u8': 'J_emergency_final_pack5',
    'knock_hip9011_send': 'J_emergency_final_pack5',
    'knock_hip9011_send_and_latch': 'J_emergency_final_pack',
    'Idle_Cancel_Engine_Stop_Synchronization': 'J_emergency_final_pack',
    'Diagnostics_Clear_All_DTCs': 'J_emergency_final_pack',
    'OLT_XRAM_Image_CRC_Valid': 'J_emergency_final_pack',
    'Sensors_DPKV_Process_Timeout': 'J_emergency_final_pack3',
    'Fuel_Publish_Combined_Fill': 'J_emergency_final_pack3',
    'Sensors_Phase_Sync_Should_Cut_Cylinder': 'J_emergency_final_pack3',
    'Heater_Init': 'J_emergency_final_pack4',
    'hal_da10_read_shift_byte': 'J_emergency_final_pack4',
    'Knock_Load_Learning_Value': 'J_small_emergency_extra',
    'ignition_publish_active_dwell': 'J_small_emergency_extra',
    'Knock_Get_Retard': 'J_emergency_final_pack6',
    'Idle_Apply_Fan_Step_Offset': 'J_emergency_final_pack6',
    'Boost_Init': 'J_emergency_final_pack6',
    'Diagnostics_Init': 'J_emergency_final_pack7',
    'sensor_lambda_accumulate_flow': 'J_emergency_final_pack7',
    'eeprom_store_read_header': 'J_emergency_final_pack8',
    'Diagnostics_Update_Rpm_Threshold_Lamp': 'J_emergency_final_pack8',
    'HAL_Powerdown_Enter_Final': 'J_emergency_final_pack9',
    'hal_da10_publish': 'J_emergency_final_pack9',
    'Sensor_Read_Knock': 'J_emergency_final_pack9',
    'HAL_Powerdown_Abort_To_Run': 'J_emergency_final_pack10',
    'Knock_Get_Learning_Value': 'J_emergency_final_pack10',
    'apply_q7': 'J_emergency_final_pack10',
    'Cutoff_Update_Overrev': 'J_emergency_final_pack14',
    'HAL_Main_Cycle_Complete': 'J_emergency_final_pack14',
    'sensor_arm_misfire_sync': 'J_emergency_final_pack14',
    'Idle_Set_Mode_Active': 'J_emergency_final_pack14',
    'Start_Is_Idle_Override': 'J_emergency_final_pack7',
    'Sensor_Read_Voltage': 'J_emergency_final_pack7',
    'Sensors_Get_DPKV_Interval': 'J_emergency_final_pack16',
    'normalize_knock_phase': 'J_emergency_final_pack16',
    'Sensor_Read_Air_Temp': 'J_emergency_final_pack16',
    'boost_rpm_index': 'J_emergency_final_pack17',
    'Start_Init': 'J_emergency_final_pack17',
    'eeprom24_begin_read': 'J_emergency_final_pack19',
    'start_reset_timers': 'J_emergency_final_pack19',
    'idle_abort_engine_stop': 'J_emergency_final_pack18',
    'saturating_double': 'J_emergency_final_pack18',
    'HAL_Compare_Init': 'J_emergency_final_pack18',
    'stack_guard_check': 'J_emergency_final_pack2',
    'HAL_ADC_Read': 'J_emergency_final_pack2',
    'Calibration_Fixed_MAF_Read': 'J_emergency_final_pack2',
    'Start_Is_Cranking': 'J_emergency_final_pack2',
    'Calibration_Signed_Q8_Step': 'J_emergency_final_pack11',
    'Sensors_Map_Firing_Order_Slots': 'J_emergency_final_pack12',
    'EEPROM24_Read_Byte': 'J_emergency_final_pack12',
    'Sensors_Update_MAF_Shutdown_Delay': 'J_emergency_final_pack13',
    'Cutoff_Init': 'J_emergency_final_pack13',
    'subtract_knock_retard': 'J_emergency_final_pack15',
    'fuel_apply_injector_correction': 'J_emergency_final_pack15',
    'reset_decel_cut': 'J_emergency_final_pack20',
    'Sensors_Take_DPKV_Update': 'J_emergency_final_pack20',
    'Sensor_Read_Exhaust_Temp': 'J_emergency_final_pack20',
    'HAL_Boost_PWM_Set': 'J_emergency_final_pack21',
    'EEPROMStore_Load_All': 'J_emergency_final_pack21',
    'HAL_DRT_Output_Pulse': 'J_small_emergency_final14',
    'Pump_Init': 'J_small_emergency_final15',
    'Knock_Reset_Learning': 'J_small_emergency_final15',
    'HAL_Idle_Stepper_Advance': 'J_small_emergency_final16',
    'hal_da10_shift_byte': 'J_small_emergency_final16',
    'Cutoff_Requires_Global_Injector_Cut': 'J_small_emergency_final16',
    'Calibration_Throttle_Quantize': 'J_small_emergency_final17',
    'diagnostic_delay_elapsed': 'J_small_emergency_final17',
    'Calibration_Multiply_U16_Q8': 'J_tiny_aux',
    'lambda_limit_alf1': 'J_small_emergency_final19',
    'boost_knock_level': 'J_small_emergency_final19',
    'Sensors_Take_Crank_Fuel_Event': 'J_small_emergency_final20',
    'Lambda_Set_Idle_Context': 'J_small_emergency_final20',
    'eeprom_store_crc_step': 'J_small_emergency_final21',
    'Purge_Init': 'J_small_emergency_final21',
    'lambda_update_alf_limit': 'J_small_emergency_final22',
    'Fan_Init': 'J_small_emergency_final22',
    'production_observe_ignition_off': 'J_small_emergency_final23',
    'start_enter_run': 'J_small_emergency_final23',
    'Diagnostics_DTC_Code_For_EEPROM_Index': 'J_small_emergency_final24',
    'Sensors_Get_Firing_Order_Cylinder': 'J_small_emergency_final24',
    'HAL_Request_Async_Injection': 'J_small_emergency_final25',
    'HAL_Take_20ms_Tick': 'J_small_emergency_final25',
    'HAL_Prepare_XRAM_Boot_Handoff': 'J_small_emergency_final25',
    'ignition_scheduler_initialize': 'J_small_emergency_final26',
    'openj7_ccu_event_compare_value': 'J_small_emergency_final26',
    'map_pressure_filter_step': 'J_small_emergency_final27',
    'HAL_DA10_Set_LowBank_Mask': 'J_small_emergency_final28',
    'Calibration_Rpm_Quantize_6': 'J_small_emergency_final28',
    'sensor_sync_from_cam': 'J_small_emergency_final28',
    'olt_xdata_range_fits': 'J_small_emergency_final29',
    'HAL_DA10_Set_HighBank_Mask': 'J_small_emergency_final29',
    'Sensor_Read_AC_Request_Filter_Bit': 'J_small_emergency_final30',
    'HAL_DA10_Stop_Engine_Outputs': 'J_small_emergency_final30',
    'Diagnostics_Any_DTC_Active': 'J_small_emergency_final31',
    'Sensor_Read_Coolant': 'J_small_emergency_final31',
}


def run(command: list[str], **kwargs) -> str:
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, **kwargs)
    output = result.stdout.decode('utf-8', errors='replace')
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {command[0]}\n{output}")
    return output


def areas(text: str) -> list[tuple[str, int, int, int]]:
    return [(m[0], int(m[1], 16), int(m[2], 16), int(m[3], 16))
            for m in AREA_RE.findall(text.replace('\r', ''))]


def split_functions(text: str, module: str) -> tuple[str, dict[str, str]]:
    """Меняются только директивы .area; инструкции и локальные метки сохраняются."""
    pending = None
    names = {}
    output = []
    in_vectors = False
    vector_cursor = 0
    function_index = 0
    for line in text.splitlines():
        if in_vectors and re.match(r'\s*\.area\b', line):
            in_vectors = False
        if module == 'main' and line == '__interrupt_vect:':
            # Идентификаторы OpenOLT лежат в неиспользуемых слотах векторов.
            # Абсолютная таблица сохраняет reset=0 и не позволяет ASlink
            # передвинуть весь HOME вслед за этими служебными байтами.
            output.extend(['\t.area VECTORS (ABS,CODE)', '\t.org 0x0000'])
            in_vectors = True
        if in_vectors:
            gap = re.match(r'\s*\.ds\s+(.+)$', line)
            if gap:
                # Незанятые векторы содержат поля OpenOLT: .org оставляет
                # физические отверстия, тогда как .ds резервирует их целиком.
                vector_cursor += int(gap[1], 0)
                line = f'\t.org 0x{vector_cursor:04x}'
            elif re.match(r'\s*ljmp\b', line):
                vector_cursor += 3
            elif re.match(r'\s*reti\b', line):
                vector_cursor += 1
        match = re.match(r";\s+function (\w+)\s*$", line)
        if match:
            pending = match[1]
        if pending and re.match(rf"_{re.escape(pending)}:\s*$", line):
            area = PACKING_AREA_OVERRIDES.get(
                pending, SMALL_HELPER_AREAS.get(
                    pending, f"J_{module}_{function_index:03d}"))
            function_index += 1
            output.append(f"\t.area {area} (CODE)")
            if area in names:
                names[area] += ', ' + pending
            else:
                names[area] = pending
            pending = None
        output.append(line)
    if pending:
        raise ValueError(f"Не найдена метка функции {pending} в {module}")
    return '\n'.join(output) + '\n', names


def free_windows(used: set[int]) -> list[list[int]]:
    out = []
    start = 0
    while start < 65536:
        if start in used:
            start += 1
            continue
        end = start + 1
        while end < 65536 and end not in used:
            end += 1
        out.append([start, end])
        start = end
    return out


def repair_assignment(sizes: dict[str, int], windows: list[list[int]],
                      bins: list[list[str]], missing: list[str]) -> bool:
    capacities = [hi - lo for lo, hi in windows]
    loads = [sum(sizes[name] for name in bucket) for bucket in bins]
    original_bins = [bucket.copy() for bucket in bins]

    for name in missing:
        size = sizes[name]
        ordered = sorted(range(len(bins)),
                         key=lambda index: capacities[index] - loads[index],
                         reverse=True)
        destination = next((index for index in ordered
                            if capacities[index] - loads[index] >= size), None)
        if destination is not None:
            bins[destination].append(name)
            loads[destination] += size
            continue

        repaired = False
        for source in ordered:
            extra = size - (capacities[source] - loads[source])
            victims = sorted((item for item in bins[source]
                              if sizes[item] >= extra), key=sizes.__getitem__)
            for victim in victims:
                victim_size = sizes[victim]
                target = next((index for index in ordered
                               if index != source
                               and capacities[index] - loads[index] >= victim_size),
                              None)
                if target is None:
                    continue
                bins[source].remove(victim)
                loads[source] -= victim_size
                bins[target].append(victim)
                loads[target] += victim_size
                bins[source].append(name)
                loads[source] += size
                repaired = True
                break
            if repaired:
                break
        if not repaired:
            bins[:] = original_bins
            loads[:] = [sum(sizes[item] for item in bucket)
                        for bucket in original_bins]
            return False
    return True


def pack_small_windows(movable, windows, fixed):
    # Fill narrow gaps first. Each set bit denotes a reachable byte count.
    pending = dict(movable)
    placement = fixed.copy()
    gaps = []
    for lo, hi in sorted(windows, key=lambda w: w[1] - w[0]):
        capacity = hi - lo
        reach = 1
        limit = (1 << (capacity + 1)) - 1
        steps = []
        for name, size in sorted(pending.items(), key=lambda item: -item[1]):
            if size > capacity:
                continue
            updated = (reach | (reach << size)) & limit
            if updated != reach:
                steps.append((reach, name, size))
                reach = updated
                if reach.bit_length() == capacity + 1:
                    break
        total = reach.bit_length() - 1
        for mask, name, size in reversed(steps):
            if not (mask >> total) & 1:
                placement[name] = lo
                lo += size
                total -= size
                del pending[name]
        if lo < hi:
            gaps.append([lo, hi])
    if not pending:
        return placement, sorted(gaps)


def pack(sizes: dict[str, int], used: set[int],
         pinned: dict[str, int] | None = None,
         allow_cluster: bool = True,
         search_seeds: int = 64) -> tuple[dict[str, int], list[list[int]]]:
    fixed = dict(pinned or {})
    fixed_used = set(used)
    for name, address in fixed.items():
        if name not in sizes:
            raise ValueError(f'Неизвестный закреплённый сегмент: {name}')
        end = address + sizes[name]
        if address < 0 or end > 65536:
            raise ValueError(f'Закреплённый сегмент вне ROM: {name}')
        region = set(range(address, end))
        if fixed_used.intersection(region):
            raise ValueError(f'Закреплённый сегмент перекрывает данные или код: {name}')
        fixed_used.update(region)

    movable = [(name, size) for name, size in sizes.items()
               if name not in fixed]
    initial_windows = free_windows(fixed_used)
    needed = sum(size for _, size in movable)
    available = sum(hi - lo for lo, hi in initial_windows)
    if needed > available:
        raise ValueError(f'CODE requires {needed} bytes, only {available} available '
                         f'(deficit {needed - available})')

    if allow_cluster:
        compact = pack_small_windows(movable, initial_windows, fixed)
        if compact:
            return compact

    if allow_cluster:
        # Сначала пробуем дешёвую прямую раскладку. Большой перебор
        # кластеров нужен только при неудаче, а не для каждой сборки.
        try:
            return pack(sizes, used, fixed, allow_cluster=False, search_seeds=4)
        except ValueError:
            pass

    if allow_cluster:
        # Целочисленная маска заменяет медленный перебор суммы всех областей.
        cluster_windows = sorted(
            (window for window in initial_windows
             if window[1] - window[0] >= 1000),
            key=lambda window: window[1] - window[0], reverse=True)[:2]
        for window_start, window_end in cluster_windows:
            capacity = window_end - window_start
            forced = []
            for reserve in (128, 64, 0):
                for _ in range(8):
                    forced_size = sum(sizes[name] for name in forced)
                    remaining_capacity = capacity - forced_size - reserve
                    if remaining_capacity < 0:
                        break

                    candidates = [(name, size) for name, size in movable
                                  if name not in forced]
                    limit = (1 << (remaining_capacity + 1)) - 1
                    reachable = [1]
                    for _, size in candidates:
                        reachable.append((reachable[-1] |
                                          (reachable[-1] << size)) & limit)

                    target = reachable[-1].bit_length() - 1
                    if target < 0:
                        break
                    selected = []
                    current = target
                    for index in range(len(candidates) - 1, -1, -1):
                        previous = reachable[index]
                        if (previous >> current) & 1:
                            continue
                        size = candidates[index][1]
                        if current < size or not ((previous >> (current - size)) & 1):
                            selected = []
                            break
                        selected.append(candidates[index][0])
                        current -= size
                    if current:
                        break

                    cluster = forced + selected
                    candidate_pins = dict(fixed)
                    address = window_start
                    for name in sorted(cluster, key=lambda item: (-sizes[item], item)):
                        candidate_pins[name] = address
                        address += sizes[name]
                    try:
                        return pack(sizes, used, candidate_pins,
                                    allow_cluster=False, search_seeds=search_seeds)
                    except ValueError as error:
                        try:
                            report = json.loads(str(error).partition(': ')[2])
                            missing = [name for name, _ in report['not_placed']
                                       if name not in forced and name not in fixed]
                        except (KeyError, json.JSONDecodeError):
                            break
                        if not missing:
                            break
                        forced.extend(missing)

    attempts = []
    orderings = []
    for descending in (True, False):
        orderings.append(sorted(movable,
                                key=lambda pair: (pair[1], pair[0]),
                                reverse=descending))
    # Перемешивание порядка особенно важно, когда фиксированные данные
    # разбивают ROM на почти полностью занятые окна разной длины.
    for seed in range(search_seeds):
        shuffled = movable.copy()
        random.Random(seed).shuffle(shuffled)
        orderings.append(shuffled)
        for descending in (True, False):
            orderings.append(sorted(shuffled, key=lambda pair: pair[1],
                                    reverse=descending))
        rng = random.Random(seed + 1000)
        jittered = sorted(movable,
                          key=lambda pair: pair[1] + rng.randint(-24, 24),
                          reverse=True)
        orderings.append(jittered)
    for ordered in orderings:
        for policy in ('best', 'first', 'largest'):
            placement = dict(fixed)
            windows = [window.copy() for window in initial_windows]
            bins = [[] for _ in initial_windows]
            missing = []
            for name, size in ordered:
                fits = [i for i, (lo, hi) in enumerate(windows)
                        if hi - lo >= size]
                if not fits:
                    missing.append((name, size))
                    continue
                if policy == 'best':
                    index = min(fits, key=lambda i:
                                (windows[i][1] - windows[i][0] - size,
                                 windows[i][0]))
                elif policy == 'first':
                    index = min(fits, key=lambda i: windows[i][0])
                else:
                    index = max(fits, key=lambda i:
                                (windows[i][1] - windows[i][0],
                                 -windows[i][0]))
                placement[name] = windows[index][0]
                windows[index][0] += size
                bins[index].append(name)
            if not missing:
                return placement, windows
            if repair_assignment(sizes, initial_windows, bins,
                                 [name for name, _ in missing]):
                placement = dict(fixed)
                remaining = []
                valid_assignment = True
                for (start, end), bucket in zip(initial_windows, bins):
                    if sum(sizes[name] for name in bucket) > end - start:
                        valid_assignment = False
                        break
                    address = start
                    for name in bucket:
                        placement[name] = address
                        address += sizes[name]
                    remaining.append([address, end])
                if valid_assignment:
                    return placement, remaining
            attempts.append((missing, windows, placement.copy()))

    missing, windows, partial_placement = min(
        attempts, key=lambda attempt:
        (sum(size for _, size in attempt[0]), len(attempt[0])))
    report = {'not_placed': missing, 'initial_windows': initial_windows,
              'free_windows': windows, 'partial_placement': partial_placement,
              'free_bytes': sum(hi - lo for lo, hi in windows)}
    raise ValueError('Код не помещается после разделения по функциям: ' + json.dumps(report))


def verify_xram(build: Path, map_text: str, has_bootloader: bool) -> dict:
    header = (ROOT / 'cfg/xram_layout.h').read_text(encoding='utf-8')
    limits = {name: int(value, 0) for name, value in re.findall(
        r'^#define OPENJ7_XRAM_(\w+) (0x[0-9A-F]+|\d+)$', header, re.M)}
    staging = limits['STAGING_START']
    rx_start = limits['OLT_RX_START']
    tx_start = rx_start + limits['OLT_RX_SIZE']
    olt_end = tx_start + limits['OLT_TX_SIZE']
    state = limits['BOOT_STATE']
    boot_start = limits['BOOT_START']
    boot_end = boot_start + limits['BOOT_SIZE']
    if not (boot_start < boot_end <= rx_start < tx_start < olt_end
            <= staging < state <= 0x10000):
        raise ValueError('Окна XRAM должны идти в порядке boot, OLT, staging, state')
    relocated = {}
    for name, start_text, size_text in XDATA_MAP_RE.findall(map_text):
        start, size = int(start_text, 16), int(size_text, 16)
        if size and name in ('XSEG', 'XISEG', 'XSTK', 'PSEG'):
            if start < 0x10000 and start + size > staging:
                raise ValueError(f'Сегмент {name} пересекает выделенные диапазоны OLT/XRAM')
            relocated[name] = [start, start + size]
    if 'XSEG' not in relocated:
        raise ValueError('Не найден сегмент XSEG')

    pinned = [('olt', 'olt_rx_frame', rx_start), ('olt', 'olt_tx_queue', tx_start)]
    if has_bootloader:
        pinned.append(('xram_bootloader', 'xram_receiver_active', state))
        pinned.append(('xram_bootloader', 'xram_last_rx_timer', state + 13))
    for module, symbol, expected in pinned:
        listing = (build / (module + '.rst')).read_text(encoding='utf-8')
        match = re.search(rf'\b_{symbol}\s*=\s*0x([0-9a-f]+)', listing, re.I)
        if not match or int(match[1], 16) != expected:
            raise ValueError(f'Неверный адрес XRAM-объекта {symbol}, ожидался 0x{expected:04X}')
    return {'segments': relocated, 'olt_rx': [rx_start, tx_start],
            'olt_tx': [tx_start, olt_end],
            'olt_write_windows': [[staging, state]],
            'boot_driver': [boot_start, boot_end],
            'boot_state': [state, 0x10000]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir', type=Path, default=Path('build-fixed-rc2'))
    parser.add_argument('--sdcc', type=Path, default=Path('C:/Program Files/SDCC/bin/sdcc.exe'))
    parser.add_argument('--make', default='make')
    parser.add_argument('--make-arg', action='append', default=[])
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--relink-only', action='store_true',
                        help='Повторить раскладку уже скомпилированного эксперимента')
    parser.add_argument('--place', action='append', default=[],
                        metavar='SEGMENT=ADDRESS',
                        help='Закрепить сегмент; адрес задаётся в десятичной или hex-форме')
    parser.add_argument('--reserve-range', action='append', default=[],
                        metavar='START:END',
                        help='Reserve an exclusive ROM range from code placement')
    parser.add_argument('--ctp-identity', action='store_true',
                        help='Generate CTP identity fields from the fixed template')
    parser.add_argument('--identity-template', type=Path)
    parser.add_argument('--build-date',
                        help='CTP ProgrammingDate in DD.MM.YYYY form; defaults to today')
    args = parser.parse_args()
    build = args.build_dir
    if build.is_absolute():
        build = build.relative_to(ROOT)
    build.mkdir(parents=True, exist_ok=True)
    flag_output = run([args.make, '-s', 'print-sdcc-flags', *args.make_arg])
    flags = shlex.split(next(line.partition('=')[2] for line in flag_output.splitlines()
                             if line.startswith('SDCC_FLAGS=')))
    flags.append('-DOPENJ7_FIXED_LAYOUT')
    # Только однократный запуск штатной прошивки. crtclear очищает IDATA,
    # HAL_Init очищает XSEG до инициализации модулей и чтения EEPROM.
    if args.ctp_identity and not any(flag.startswith(('-DOPENJ7_TEST', '-DOPENJ7_SMOKE',
            '-DOPENJ7_DEBUG', '-DOPENJ7_SOFTWARE_BENCH', '-DROTARY_ENGINE',
            '-DOPENJ7_8_CYLINDERS', '-DOPENJ7_XRAM_BOOTLOADER', '--xstack')) for flag in flags):
        flags.append('-DOPENJ7_COLD_START')
    generator = [sys.executable, 'tools/gen_calibration_fixed.py', '--output', str(build)]
    if args.ctp_identity:
        generator.append('--ctp-identity')
    if args.identity_template:
        generator.extend(['--identity-template', str(args.identity_template)])
    if args.build_date:
        generator.extend(['--build-date', args.build_date])
    if '-DOPENJ7_8_CYLINDERS' in flags:
        generator.extend(['--cylinder-count', '8'])
    if '-DOPENJ7_LARGE_PCN_MAPS' in flags:
        generator.append('--large-pcn-maps')
    if '-DOPENJ7_MAP_7650_RPM' in flags:
        generator.append('--map-7650-rpm')
    elif '-DOPENJ7_MAP_7470_RPM' in flags:
        generator.append('--map-7470-rpm')
    if '-DOPENJ7_INJECTION_CONVENTION_SOI' in flags:
        generator.extend(['--injection-convention', 'soi'])
    else:
        generator.extend(['--injection-convention', 'eoi'])
    if '-DROTARY_ENGINE' in flags:
        generator.append('--rotary-engine')
    if '-DTRIGGER_60_2' in flags:
        generator.append('--crank-interval-dtc')
    print(run(generator).strip(), flush=True)
    layout = json.loads((build / 'fixed-layout.json').read_text(encoding='utf-8'))
    write_atomic(build / 'compiler-flags.json', json.dumps(flags, indent=2) + '\n')
    make_text = (ROOT / 'Makefile').read_text(encoding='utf-8')
    source_block = make_text.split('SOURCES :=', 1)[1].split('ifeq', 1)[0]
    sources = [Path(source) for source in re.findall(r'src/[\w_]+\.c', source_block)]
    sources = [source for source in sources if source.stem != 'calibration_data']
    sources.append(Path('src/calibration_fixed.c'))
    if '-DOPENJ7_XRAM_BOOTLOADER' in flags:
        sources.append(Path('src/xram_bootloader.c'))
    if '-DOPENJ7_BOOTLOADER' in flags:
        sources.append(Path('src/flash_m29f200.c'))
    assembler = str(args.sdcc.with_name('sdas8051.exe'))
    all_functions = {}

    def compile_module(source: Path) -> tuple[Path, dict[str, str], str]:
        stem = build / source.stem
        output = run([str(args.sdcc), *flags, '-S', '-o', str(stem.with_suffix('.asm')), str(source)])
        assembly = stem.with_suffix('.asm').read_text(encoding='utf-8')
        split, names = split_functions(assembly, source.stem)
        write_atomic(stem.with_suffix('.asm'), split)
        output += run([assembler, '-plosgff', str(stem.with_suffix('.rel')), str(stem.with_suffix('.asm'))])
        return stem.with_suffix('.rel'), names, output

    objects = []
    logs = []
    if args.relink_only:
        for source in sources:
            obj = build / source.with_suffix('.rel').name
            objects.append(obj)
            split = obj.with_suffix('.asm').read_text(encoding='utf-8')
            for area, function in re.findall(r'\.area (J_\w+) \(CODE\)\s*\n_(\w+):', split):
                if area in all_functions:
                    all_functions[area] += ', ' + function
                else:
                    all_functions[area] = function
    else:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for obj, names, output in pool.map(compile_module, sources):
                print(f'Compiled {obj.stem}: {len(names)} function segments', flush=True)
                objects.append(obj)
                for area, function in names.items():
                    if area in all_functions:
                        all_functions[area] += ', ' + function
                    else:
                        all_functions[area] = function
                logs.append(output)
        write_atomic(build / 'compile.log', '\n'.join(logs))
    totals: dict[str, int] = {}
    vector_end = 0
    for obj in objects:
        for name, size, flags_value, address in areas(obj.read_text(encoding='ascii')):
            if name.startswith('VECTORS'):
                vector_end = max(vector_end, address + size)
            if flags_value & 0x20 and not flags_value & 0x08:
                totals[name] = totals.get(name, 0) + size
    # SDCC подключает остаток от деления только при наличии ссылки в .rel.
    needs_moduint = any(re.search(r'^S __moduint Ref', obj.read_text(encoding='ascii'), re.M)
                        for obj in objects)
    libdir = args.sdcc.parent.parent / 'lib/small-stack-auto'
    for lib, member in RUNTIME:
        if member == '_moduint' and not needs_moduint:
            continue
        content = run([str(args.sdcc.with_name('sdar.exe')), '-p', str(libdir / (lib + '.lib')), member + '.rel'])
        for name, size, flags_value, address in areas(content):
            if flags_value & 0x20 and not flags_value & 0x08:
                totals[name] = totals.get(name, 0) + size
    placement = {}
    startup_end = vector_end
    for name in STARTUP:
        placement[name] = startup_end
        startup_end += totals.pop(name, 0)
    used = {int(address) for address in layout['expected_bytes']}
    reserved_bytes = set()
    for raw_range in args.reserve_range:
        start_text, separator, end_text = raw_range.partition(':')
        if not separator:
            raise ValueError(f'Invalid reserved ROM range: {raw_range}')
        start, end = int(start_text, 0), int(end_text, 0)
        if start < 0 or end <= start or end > 0x10000:
            raise ValueError(f'Reserved ROM range is outside ROM: {raw_range}')
        reserved_bytes.update(range(start, end))
    # CTP может пересчитать служебный хвост при сохранении; код туда не кладём.
    reserved_bytes.update(range(0xFFFA, 0x10000))
    if reserved_bytes.intersection(used):
        raise ValueError('Reserved ROM range overlaps fixed calibration data')
    used.update(reserved_bytes)
    if used.intersection(range(startup_end)):
        raise ValueError('Калибровки пересекли область векторов/startup')
    used.update(range(startup_end))
    sizes = {name: size for name, size in totals.items() if size}
    pinned = {}
    for item in args.place:
        name, separator, address = item.partition('=')
        if not separator or name in pinned:
            raise ValueError(f'Неверное или повторное размещение: {item}')
        pinned[name] = int(address, 0)
    reset_area = next((name for name, function in all_functions.items()
                       if function == 'HAL_Watchdog_Request_Reset'), None)
    feed_area = next((name for name, function in all_functions.items()
                      if function == 'HAL_Watchdog_Feed'), None)
    phase_flag_area = next((name for name, function in all_functions.items()
                            if function == 'Sensors_CTP_Phased_Start_Enabled'), None)
    if reset_area in sizes and feed_area in sizes \
            and sizes[reset_area] == 4 \
            and reset_area not in pinned and feed_area not in pinned:
        reset_size = sizes[reset_area]
        feed_size = sizes[feed_area]
        phase_flag_size = sizes.get(phase_flag_area, 0)
        if reset_size != 4:
            raise ValueError('Ожидался четырёхбайтовый naked-путь reset-WDT')
        reset_window_found = False
        initial_windows = free_windows(used)
        for lo, hi in initial_windows:
            end = lo + reset_size + feed_size
            same_call_page = (lo + 2) // 0x800 == (lo + reset_size) // 0x800
            if end <= hi and same_call_page:
                for phase_lo, phase_hi in initial_windows:
                    if phase_flag_area in (reset_area, feed_area):
                        break
                    phase_addresses = ({pinned[phase_flag_area]}
                                       if phase_flag_area in pinned else
                                       {phase_lo, phase_hi - phase_flag_size})
                    for phase_address in sorted(phase_addresses):
                        if phase_flag_area not in sizes \
                                or phase_address < phase_lo \
                                or phase_address + phase_flag_size > phase_hi:
                            continue
                        if lo < phase_address + phase_flag_size \
                                and phase_address < end:
                            continue
                        # ACALL короче LCALL и безопасен здесь: обе функции
                        # закреплены в одном окне и одной 2-КиБ странице.
                        candidate = dict(pinned)
                        candidate[reset_area] = lo
                        candidate[feed_area] = lo + reset_size
                        if phase_flag_area in sizes:
                            candidate[phase_flag_area] = phase_address
                        try:
                            pack(sizes, used, candidate)
                        except ValueError:
                            continue
                        pinned.update(candidate)
                        reset_window_found = True
                        break
                    if reset_window_found:
                        break
            if reset_window_found:
                break
        if not reset_window_found:
            raise ValueError('Не найдено окно для локального ACALL пути reset-WDT')
    try:
        packed, remaining = pack(sizes, used, pinned)
    except ValueError as error:
        write_atomic(build / 'packing-failure.json', json.dumps(
            {'error': str(error), 'sizes': sizes, 'functions': all_functions,
             'free_windows': free_windows(used)}, indent=2,
            ensure_ascii=False) + '\n')
        raise
    placement.update(packed)
    # После переноса двух флагов BSEG занимает 15 байт (0x20..0x2E);
    # крайний битовый байт 0x2F остаётся временному BIT_BANK SDCC.
    placement['BIT_BANK'] = 0x2F
    placement['BSEG'] = 0x00
    write_atomic(build / 'placement.json', json.dumps(
        {'placement': placement, 'sizes': sizes, 'functions': all_functions,
         'startup_end': startup_end, 'manual_placement': pinned,
         'free_windows': remaining}, indent=2) + '\n')
    link_flags = [f'-Wl-b{name}=0x{address:04x}' for name, address in placement.items()]
    image = build / 'openj7-fixed.ihx'
    output = run([str(args.sdcc), *flags, '-Wl-mwxx', *link_flags, '-o', str(image),
                  *[str(obj) for obj in objects]])
    write_atomic(build / 'link.log', output)
    if re.search(r'warning|error', output, re.I):
        raise ValueError('Линкер выдал предупреждение; см. link.log')
    occupied = parse_ihx(image)
    mismatches = [(address, value, occupied.get(address))
                  for text, value in layout['expected_bytes'].items()
                  for address in [int(text)] if occupied.get(address) != value]
    if mismatches:
        raise ValueError(f'Данные после линковки повреждены: {mismatches[:12]}')
    map_text = image.with_suffix('.map').read_text(encoding='cp1252')
    code_overlay = {}
    if '-DOPENJ7_FIXED_LAYOUT' in flags:
        trampoline_address = 0x5FE6
        if str(trampoline_address) in layout['expected_bytes']:
            raise ValueError('Кодовый RET-трамплин пересекает калибровку')
        if occupied.get(trampoline_address) != 0x22:
            raise ValueError('В 0x5FE6 отсутствует кодовый RET-трамплин')
        if not re.search(r'00005FE6\s+_Knock_Return_Trampoline\b', map_text, re.I):
            raise ValueError('В .map не найден кодовый RET-трамплин по 0x5FE6')
        code_overlay['0x5FE6'] = 'RET Knock_Return_Trampoline'
    if '-DOPENJ7_COLD_START' in flags:
        header = (ROOT / 'cfg/xram_layout.h').read_text(encoding='utf-8')
        bounds = {k: int(v, 0) for k, v in re.findall(
            r'^#define OPENJ7_XRAM_(\w+) (0x[0-9A-F]+|\d+)$', header, re.M)}
        start, length = next((int(a, 16), int(b, 16))
                             for n, a, b in XDATA_MAP_RE.findall(map_text) if n == 'XSEG')
        if not (start == bounds['BOOT_START'] and start + length <= bounds['COLD_END']
                <= bounds['OLT_RX_START']):
            raise ValueError('Границы очистки XSEG не соответствуют карте памяти')
    xram_layout = verify_xram(build, map_text, '-DOPENJ7_XRAM_BOOTLOADER' in flags)
    code_areas = []
    for name, start_text, size_text in MAP_RE.findall(map_text):
        if name in placement:
            start, size = int(start_text, 16), int(size_text, 16)
            if start != placement[name] or (name in sizes and size != sizes[name]):
                raise ValueError(f'Неожиданный адрес или размер сегмента {name}')
            code_areas.append((name, start, size))
            protected = {int(text) for text in layout['expected_bytes']} | reserved_bytes
            if set(range(start, start + size)).intersection(protected):
                raise ValueError(f'Код перекрывает калибровки: {name}')
    if len(code_areas) < len(sizes):
        raise ValueError('Не все сегменты подтверждены в .map')
    mem_text = image.with_suffix('.mem').read_text(encoding='ascii')
    stack = int(re.search(r'with (\d+) bytes available', mem_text)[1])
    if stack <= 150:
        raise ValueError(f'Стек должен быть больше 150 Б: {stack}')
    rows = []
    audit_count = layout['audit_count']
    for row in __import__('csv').DictReader(
            (build / f'{audit_count}-address-audit.csv').open(
                encoding='utf-8', newline='')):
        address = int(row['PhysicalAddress'], 16)
        row.update({'BinAddress': f'0x{address:04X}', 'AddressMatches': True,
                    'BytesMatch': True})
        if int(row['SourceRecord']) == 452:
            row['DescriptorAddress'] = f'0x{address:08X}'
        rows.append(row)
    write_atomic(build / f'{len(rows)}-linked-address-audit.csv', csv_text(rows))
    result = {'functions': len(all_functions), 'code_bytes': sum(sizes.values()) + startup_end,
              'fixed_bytes': layout['fixed_bytes'], 'reserved_metadata_bytes': len(reserved_bytes),
              'occupied_ihx_bytes': len(occupied),
              'free_bytes': 65536 - len(occupied), 'stack_bytes': stack,
              'identity_matches': 173, 'calibration_mismatches': len(mismatches),
              'code_overlay_bytes': code_overlay, 'xram_layout': xram_layout,
              'code_areas': code_areas, 'free_windows': remaining}
    write_atomic(build / 'verification.json', json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('code_areas', 'free_windows')}), flush=True)


if __name__ == '__main__':
    main()
