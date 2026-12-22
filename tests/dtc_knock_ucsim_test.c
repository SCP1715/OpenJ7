#include "diagnostics.h"
#include "knock.h"
#include "sensors.h"
#include "dtc_flag_fixture.h"

static uint8_t test_tick;

int main(void)
{
    Diagnostics_Clear_All_DTCs();
    Knock_Init();
    g_sensor_coolant_raw = 64u;
    /* Перенесено из общего smoke без ослабления граничных проверок. */
    for (test_tick = 0u; test_tick < 4u; ++test_tick) {
        Knock_Test_Set_Diagnostic_Noise(test_tick, 8u);
    }
    for (test_tick = 0u; test_tick < 255u; ++test_tick) {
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
    for (test_tick = 0u; test_tick < 4u; ++test_tick) {
        Knock_Test_Set_Diagnostic_Noise(test_tick, 9u);
    }
    for (test_tick = 0u; test_tick < 255u; ++test_tick) {
        Knock_Update_Sensor_Diagnostic(0u);
    }
    if (g_knock_sensor_error == 0u) {
        return 4;
    }
    Knock_Update_Sensor_Diagnostic(0u);
    if (g_knock_sensor_error != 0u) {
        return 5;
    }
    return 0;
}
