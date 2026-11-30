#include "diagnostics.h"
#include "knock.h"
#include "sensors.h"
#include "dtc_flag_fixture.h"

int main(void)
{
    uint8_t tick;

    Diagnostics_Clear_All_DTCs();
    Knock_Init();
    g_sensor_coolant_raw = 64u;
    /* Перенесено из общего smoke без ослабления граничных проверок. */
    for (tick = 0u; tick < 4u; ++tick) {
        Knock_Test_Set_Diagnostic_Noise(tick, 8u);
    }
    for (tick = 0u; tick < 255u; ++tick) {
        Knock_Update_Sensor_Diagnostic(0u);
    }
    if (g_knock_sensor_error != 0u) {
        return 1;
    }
    Knock_Update_Sensor_Diagnostic(1u);
    if (g_knock_sensor_error != 0u) {
        return 2;
    }
    Knock_Update_Sensor_Diagnostic(0u);
    if (g_knock_sensor_error == 0u) {
        return 3;
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[49u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 4;
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 1u);
    Diagnostics_Process();
    if (g_dtc_list[49u].code != OPENJ7_DTC_KNOCK_SENSOR
            || g_dtc_list[49u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 5;
    }
    for (tick = 0u; tick < 4u; ++tick) {
        Knock_Test_Set_Diagnostic_Noise(tick, 9u);
    }
    for (tick = 0u; tick < 255u; ++tick) {
        Knock_Update_Sensor_Diagnostic(0u);
    }
    if (g_knock_sensor_error == 0u) {
        return 6;
    }
    Knock_Update_Sensor_Diagnostic(0u);
    Diagnostics_Process();
    if (g_knock_sensor_error != 0u
            || g_dtc_list[49u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 7;
    }
    return 0;
}
