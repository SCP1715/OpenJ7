#include "cutoff.h"
#include "diagnostics.h"
#include "gtc.h"
#include "hal.h"
#include "idle.h"
#include "ignition.h"
#include "knock.h"
#include "sensors.h"
#include "start.h"

OPENJ7_XDATA volatile uint16_t g_sensor_rpm_raw;
OPENJ7_XDATA volatile uint8_t g_sensor_vss_rpm_index;
OPENJ7_XDATA volatile uint8_t g_sensor_vss_speed_raw;
OPENJ7_BIT volatile g_sensor_vss_valid;
OPENJ7_BIT volatile g_sensor_vehicle_moving;
OPENJ7_XDATA uint8_t g_sensor_coolant_raw;
OPENJ7_XDATA uint8_t g_sensor_air_temp_code;
OPENJ7_XDATA volatile uint8_t g_idle_target_rpm_raw;
OPENJ7_BIT volatile g_idle_mode_active;
OPENJ7_BIT volatile g_overheat_cut_active;
OPENJ7_BIT volatile g_launch_active;
OPENJ7_XDATA volatile uint8_t g_launch_rpm_limit;
OPENJ7_XDATA volatile uint8_t g_knock_retard[OPENJ7_KNOCK_CHANNEL_COUNT];
OPENJ7_XDATA uint8_t g_gtc_acceleration_ignition_retard;
uint8_t g_gtc_gbc_coordinate;
OPENJ7_XDATA volatile uint8_t g_state_2a3;

OPENJ7_BIT Diagnostics_Is_DTC_Active(uint16_t code)
{
    (void)code;
    return 0u;
}

uint8_t Cutoff_Get_Decel_Ignition_Advance(uint16_t rpm,
    uint8_t OPENJ7_IDATA *raw_advance)
{
    (void)rpm;
    (void)raw_advance;
    return 0u;
}

uint8_t Gtc_Update_Dynamic_Ignition_Correction(uint8_t rpm_runtime32,
    uint8_t coolant_code)
{
    (void)rpm_runtime32;
    (void)coolant_code;
    return 0u;
}

int16_t Idle_Get_Integral_Error(void)
{
    return 0;
}

uint8_t Knock_Update_Ignition_State(void)
{
    return 0u;
}

uint16_t Sensors_Get_DPKV_Interval(void)
{
    return 0u;
}

uint8_t Sensor_Get_Coolant_Temperature_Code(void)
{
    return g_sensor_coolant_raw;
}

void HAL_Clear_Engine_Compare_Deadlines(void)
{
}

void HAL_Ignition_Arm_Compare(uint8_t channel_mask, uint16_t compare,
    uint8_t output_level)
{
    (void)channel_mask;
    (void)compare;
    (void)output_level;
}

void HAL_Ignition_Set_Compare_Interrupt(uint8_t enabled)
{
    (void)enabled;
}
