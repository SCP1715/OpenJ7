#include "heater.h"

#include "calibration.h"
#include "calibration_data.h"
#include "hal.h"

OPENJ7_BIT g_heater_output_request;

static OPENJ7_BIT heater_enabled;
static OPENJ7_BIT heater_diagnostic_inhibit;
static OPENJ7_XDATA uint8_t heater_voltage_code;
static OPENJ7_XDATA uint8_t heater_coolant_code;
#define HEATER_EGT_GUARD_MASK 0x01u
#define HEATER_CYCLIC_MODE_MASK 0x02u
#define HEATER_DA10_OUT13_MASK 0x10u
/* Два редко меняемых бита вынесены в байт: у SDCC остаётся место
 * для временного битового регистра в адресуемой битовой области. */
static OPENJ7_XDATA uint8_t heater_mode_flags;
static OPENJ7_XDATA uint8_t heater_egt_code;
static OPENJ7_XDATA uint8_t heater_voltage_coordinate_q4;
static OPENJ7_XDATA uint16_t heater_on_counter;
static OPENJ7_XDATA uint16_t heater_pause_counter;

void Heater_Init(void)
{
#ifndef OPENJ7_COLD_START
    g_heater_output_request = 0u;
    heater_enabled = 0u;
#endif
    heater_diagnostic_inhibit = 1u;
#ifndef OPENJ7_COLD_START
    heater_voltage_code = 0u;
    heater_coolant_code = 0u;
    heater_mode_flags = 0u;
    heater_egt_code = 0u;
    heater_voltage_coordinate_q4 = 0u;
    heater_on_counter = 0u;
    heater_pause_counter = 0u;
#endif
    HAL_DA10_Set_HighBank_Mask(HEATER_DA10_OUT13_MASK, 0u);
}

void Heater_Set_Inputs(uint8_t enabled, uint8_t diagnostic_inhibit,
    uint8_t voltage_code, uint8_t coolant_code, uint8_t egt_guard_enabled,
    uint8_t egt_code, uint8_t cyclic_mode, uint8_t voltage_coordinate_q4)
{
    heater_enabled = enabled != 0u ? 1u : 0u;
    heater_diagnostic_inhibit = diagnostic_inhibit != 0u ? 1u : 0u;
    heater_voltage_code = voltage_code;
    heater_coolant_code = coolant_code;
    heater_mode_flags = (uint8_t)
        ((egt_guard_enabled != 0u ? HEATER_EGT_GUARD_MASK : 0u)
        | (cyclic_mode != 0u ? HEATER_CYCLIC_MODE_MASK : 0u));
    heater_egt_code = egt_code;
    heater_voltage_coordinate_q4 = voltage_coordinate_q4;
}

void Heater_Process(void)
{
    uint8_t pause_seconds;
    uint16_t pause_ticks;
    uint16_t on_ticks;
    uint8_t pause_index;

    if (heater_enabled == 0u || heater_diagnostic_inhibit != 0u
            || heater_voltage_code >=
                Calibration_Scalar_J7_431_napryazhenie_otklyucheniya_nagruzok_pri_otkaze_rr[0]
            || heater_coolant_code >=
                Calibration_Scalar_J7_383_temperatura_ozh_dlya_razresheniya_otklyucheniya_nagrevatelya[0]
            || ((heater_mode_flags & HEATER_EGT_GUARD_MASK) != 0u
                && heater_egt_code >=
                    Calibration_Scalar_J7_382_temperatura_og_dlya_otklyucheniya_nagrevatelya[0])) {
        g_heater_output_request = 0u;
        heater_on_counter = 0u;
    } else if ((heater_mode_flags & HEATER_CYCLIC_MODE_MASK) == 0u) {
        g_heater_output_request = 1u;
    } else {
        pause_index = (uint8_t)(heater_voltage_coordinate_q4 >> 4);
        if (pause_index >= Map_J7_385_vremya_pauzy_nagrevatelya_COUNT - 1u) {
            pause_seconds = Map_J7_385_vremya_pauzy_nagrevatelya[
                Map_J7_385_vremya_pauzy_nagrevatelya_COUNT - 1u];
        } else if (Calibration_Linear_Sample(
                Map_J7_385_vremya_pauzy_nagrevatelya,
                Map_J7_385_vremya_pauzy_nagrevatelya_COUNT, pause_index,
                (uint8_t)((heater_voltage_coordinate_q4 & 0x0Fu) << 4),
                &pause_seconds) == 0u) {
            pause_seconds = 0u;
        }
        pause_ticks = (uint16_t)pause_seconds * 50u;
        on_ticks = (uint16_t)
            Calibration_Scalar_J7_384_vremya_vklyucheniya_nagrevatelya[0]
            * 50u;
        if (g_heater_output_request != 0u) {
            if (heater_on_counter < on_ticks) {
                ++heater_on_counter;
            }
            if (heater_on_counter >= on_ticks) {
                g_heater_output_request = 0u;
                heater_on_counter = 0u;
                heater_pause_counter = 0u;
            }
        } else {
            if (heater_pause_counter < pause_ticks) {
                ++heater_pause_counter;
            }
            if (heater_pause_counter >= pause_ticks) {
                g_heater_output_request = 1u;
                heater_on_counter = 0u;
            }
        }
    }
    HAL_DA10_Set_HighBank_Mask(HEATER_DA10_OUT13_MASK,
        g_heater_output_request);
}
