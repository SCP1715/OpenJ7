#include "diagnostics.h"
#include "gtc.h"
#include "sensors.h"
#include "dtc_flag_fixture.h"

int main(void)
{
    uint8_t second;
    uint8_t tick;

    Diagnostics_Init();
    Diagnostics_Clear_All_DTCs();
    g_sensor_vehicle_moving = 0u;
    g_sensor_rpm_raw = 6000u;
    g_gtc_gbc_coordinate = 0xF0u;
    for (second = 0u; second < 9u; ++second) {
        for (tick = 0u; tick < 50u; ++tick) {
            Diagnostics_Update_Actuator_Monitors(128u, 1u, 1u);
        }
    }
    for (tick = 0u; tick < 49u; ++tick) {
        Diagnostics_Update_Actuator_Monitors(128u, 1u, 1u);
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 0x40u);
    Diagnostics_Process();
    if (g_dtc_list[50u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    Diagnostics_Update_Actuator_Monitors(128u, 1u, 1u);
    Diagnostics_Test_Set_DTC_Mask(3u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[50u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 2;
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 0x40u);
    Diagnostics_Process();
    if (g_dtc_list[50u].code != OPENJ7_DTC_VEHICLE_SPEED
            || g_dtc_list[50u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 3;
    }
    /* Защёлка сохраняется ниже порогов и снимается только движением. */
    g_gtc_gbc_coordinate = 0u;
    Diagnostics_Update_Actuator_Monitors(128u, 1u, 1u);
    Diagnostics_Process();
    if (g_dtc_list[50u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 4;
    }
    g_sensor_vehicle_moving = 1u;
    Diagnostics_Update_Actuator_Monitors(128u, 1u, 1u);
    Diagnostics_Process();
    if (g_dtc_list[50u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 5;
    }
    return 0;
}
