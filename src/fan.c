#include "fan.h"

#include "calibration.h"
#include "calibration_data.h"
#include "diagnostics.h"
#include "hal.h"
#include "idle.h"
#include "sensors.h"

OPENJ7_BIT g_fan_request;

#define FAN_MAIN_OUTPUT_MASK 0x80u
#define FAN_AUX_OUTPUT_MASK 0x80u /* F9A8.7: DA10 OUT16, XP1.29 */
#define FAN_AC_OUTPUT_MASK 0x20u

static OPENJ7_XDATA uint8_t fan_delay_elapsed;
static OPENJ7_XDATA uint8_t fan_delay_subticks;
static OPENJ7_XDATA uint8_t fan_aux_request;
static OPENJ7_XDATA uint8_t fan_ac_request;
static OPENJ7_XDATA uint8_t fan_ac_delay_elapsed;

void Fan_Init(void)
{
#ifndef OPENJ7_COLD_START
    fan_delay_elapsed = 0u;
    fan_delay_subticks = 0u;
    fan_aux_request = 0u;
    fan_ac_request = 0u;
    fan_ac_delay_elapsed = 0u;
    g_fan_request = 0u;
#endif
    HAL_DA10_Set_LowBank_Mask(
        FAN_MAIN_OUTPUT_MASK | FAN_AC_OUTPUT_MASK, 0u);
    HAL_DA10_Set_HighBank_Mask(FAN_AUX_OUTPUT_MASK, 0u);
}

void Fan_Calculate(uint8_t coolant_temperature_code)
{
    uint8_t on_threshold =
        Calibration_Scalar_J7_370_temperatura_vklyucheniya_ventilyatora[0];
    uint8_t off_threshold =
        Calibration_Scalar_J7_371_temperatura_vyklyucheniya_ventilyatora[0];
    uint8_t output_flags = ((Calibration_Map_Ptr)0x5EF9u)[0];
    uint8_t ac_requests_main_fan = (uint8_t)(
        ((((Calibration_Map_Ptr)OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS)[0]
            & OPENJ7_CTP_AC_MAIN_FAN_MASK) != 0u)
        && g_idle_ac_active != 0u);

    if ((output_flags & 0x01u) == 0u) {
        fan_aux_request = 0u;
    } else {
        uint8_t source = ((Calibration_Map_Ptr)0x6090u)[0];
        uint8_t temperature;
        uint8_t sensor_fault;

        if ((source & 0x02u) != 0u) {
            temperature = g_sensor_air_temp_code;
            sensor_fault = g_sensor_air_temp_valid == 0u ? 1u : 0u;
        } else {
            temperature = coolant_temperature_code;
            sensor_fault = (uint8_t)(g_sensor_coolant_valid == 0u
                || Diagnostics_Is_DTC_Active(OPENJ7_DTC_COOLANT_SENSOR));
        }
        if (sensor_fault != 0u || temperature
                >= Calibration_Scalar_J7_309_temperatura_vklyucheniya[0]) {
            fan_aux_request = 1u;
        } else if (temperature
                <= Calibration_Scalar_J7_310_temperatura_vyklyucheniya[0]) {
            fan_aux_request = 0u;
        }
    }

    if ((output_flags & 0x10u) == 0u || g_idle_ac_active == 0u) {
        fan_ac_request = 0u;
        fan_ac_delay_elapsed = 0u;
    } else if (fan_ac_request != 0u) {
        if (coolant_temperature_code
                < Calibration_Scalar_J7_319_temperatura_vyklyucheniya_ventilyatora[0]) {
            fan_ac_request = 0u;
            fan_ac_delay_elapsed = 0u;
        }
    } else if (coolant_temperature_code
            >= Calibration_Scalar_J7_318_temperatura_vklyucheniya_ventilyatora[0]) {
            if (fan_ac_delay_elapsed == 0u && g_idle_mode_active != 0u) {
                Idle_Apply_Fan_Step_Offset(
                    Calibration_Scalar_J7_321_smeschenie_rkhkh_pri_vklyucheniya_ventilyatora[0]);
            }
            ++fan_ac_delay_elapsed;
            if (fan_ac_delay_elapsed
                    >= Calibration_Scalar_J7_320_zaderzhka_vklyucheniya_ventilyatora[0]) {
                fan_ac_request = 1u;
                fan_ac_delay_elapsed = 0u;
            }
    } else {
        fan_ac_delay_elapsed = 0u;
    }

    if (g_fan_request != 0u) {
        if (coolant_temperature_code < off_threshold) {
            g_fan_request = 0u;
            fan_delay_elapsed = 0u;
            fan_delay_subticks = 0u;
        }
    } else if (coolant_temperature_code > on_threshold) {
        uint8_t delay_seconds =
            Calibration_Scalar_J7_372_zaderzhka_vklyucheniya_ventilyatora[0];

        if (delay_seconds == 0u) {
            g_fan_request = 1u;
            fan_delay_elapsed = 0u;
            fan_delay_subticks = 0u;
        } else if (++fan_delay_subticks >= 50u) {
            fan_delay_subticks = 0u;
            if (++fan_delay_elapsed >= delay_seconds) {
                g_fan_request = 1u;
                fan_delay_elapsed = 0u;
            }
        }
    } else {
        fan_delay_elapsed = 0u;
        fan_delay_subticks = 0u;
    }

    /* Таймер вызова — 20 мс; карта задержки трактуется в секундах. */
    HAL_DA10_Set_LowBank_Mask(FAN_MAIN_OUTPUT_MASK,
        (uint8_t)(g_fan_request != 0u || ac_requests_main_fan != 0u));
    HAL_DA10_Set_HighBank_Mask(FAN_AUX_OUTPUT_MASK, fan_aux_request);
    HAL_DA10_Set_LowBank_Mask(FAN_AC_OUTPUT_MASK, fan_ac_request);
}
