#include "purge.h"

#include "calibration.h"
#include "calibration_data.h"
#include "hal.h"
#include "sensors.h"
#include "fuel.h"
#include "cutoff.h"
#include "diagnostics.h"

OPENJ7_XDATA uint8_t g_purge_request;
OPENJ7_XDATA uint8_t g_purge_duty;
static OPENJ7_BIT purge_schedule_ready;
static OPENJ7_BIT purge_active;
static OPENJ7_XDATA uint8_t purge_time_remaining;
static OPENJ7_XDATA uint8_t purge_second_divider;
static OPENJ7_BIT purge_hardware_enabled;

static uint8_t purge_gbc_coordinate(uint16_t gbc)
{
    uint16_t minimum =
        Calibration_Scalar_J7_144_minimum_dlya_kvantovaniya_gbc[0];
    uint8_t step =
        Calibration_Scalar_J7_145_shag_kvantovaniya_gbc[0];
    uint16_t delta;
    uint16_t coordinate;

    if (gbc <= minimum || step == 0u) {
        return 0u;
    }

    delta = (uint16_t)((gbc - minimum) >> 3);
    /* delta <= 8191: Q8-частное не превышает 8159 и помещается в word.
     * Насыщение после точного умножения убирает проверочное деление. */
    coordinate = Calibration_Multiply_U16_Q8(delta, step);
    return coordinate > 0xF0u ? 0xF0u : (uint8_t)coordinate;
}

void Purge_Init(void)
{
    g_purge_request = 0u;
    g_purge_duty = 0u;
    purge_schedule_ready = 0u;
    purge_active = 0u;
    purge_time_remaining = 0u;
    purge_second_divider = 0u;
    purge_hardware_enabled = 0u;
    HAL_DA10_Set_LowBank_Mask(0x20u, 0u);
}

void Purge_Calculate(uint8_t tick_20ms)
{
    uint16_t rpm = g_sensor_rpm_raw;
    uint8_t coolant = Sensor_Get_Coolant_Temperature_Code();
    uint8_t duty = 0u;
    uint8_t rpm_coordinate;
    uint8_t gbc_coordinate;
    uint8_t cold_threshold =
        Calibration_Scalar_J7_400_temperatura_kholodnoy_produvki[0];

    if (purge_schedule_ready == 0u) {
        purge_schedule_ready = 1u;
        purge_hardware_enabled = (uint8_t)(
            (Sensors_Get_Hardware_6051() & 0x02u) != 0u);
        if (purge_hardware_enabled != 0u) {
            purge_active = 1u;
            purge_time_remaining = coolant <= cold_threshold
                ? Calibration_Scalar_J7_397_vremya_kholodnoy_produvki[0]
                : Calibration_Scalar_J7_398_vremya_goryachey_produvki[0];
        }
    }

    if (purge_hardware_enabled != 0u
            && tick_20ms != 0u && coolant > cold_threshold
            && g_fuel_cut_active == 0u) {
        ++purge_second_divider;
        if (purge_second_divider >= 50u) {
            purge_second_divider = 0u;
            if (purge_time_remaining != 0u) {
                --purge_time_remaining;
            }
        }
        if (purge_time_remaining == 0u) {
            if (purge_active != 0u) {
                purge_active = 0u;
                purge_time_remaining =
                    Calibration_Scalar_J7_399_vremya_mezhdu_produvkami[0];
            } else {
                purge_active = 1u;
                purge_time_remaining =
                    Calibration_Scalar_J7_398_vremya_goryachey_produvki[0];
            }
        }
    }

    if (purge_hardware_enabled != 0u
            && purge_active != 0u && coolant > cold_threshold
            && rpm > 1000u && g_fuel_cut_active == 0u) {
        rpm_coordinate = Calibration_Rpm_Runtime(rpm);
        gbc_coordinate = purge_gbc_coordinate(g_fuel_derived_fill);
        if (Calibration_Map16_Sample(Map_J7_401_stepen_produvki,
                rpm_coordinate, gbc_coordinate, &duty) == 0u) {
            duty = 0u;
        }
    }

    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_MAP_SENSOR) != 0u
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_THROTTLE_SENSOR) != 0u) {
        duty = 0u;
    }

    g_purge_duty = duty;
    /* 8-bit Timer-2 phase provides a software PWM request; cadence is provisional. */
    g_purge_request = (uint8_t)((HAL_Timer2_Get() & 0x00FFu) < duty);
    HAL_DA10_Set_LowBank_Mask(0x20u, g_purge_request);
}
