#include "diagnostics.h"
#include "knock.h"
#include "dtc_flag_fixture.h"

int main(void)
{
    Diagnostics_Clear_All_DTCs();
    g_knock_sensor_error = 1u;
    Diagnostics_Test_Set_DTC_Mask(3u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[49u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 1u);
    Diagnostics_Process();
    if (g_dtc_list[49u].code != OPENJ7_DTC_KNOCK_SENSOR
            || g_dtc_list[49u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 2;
    }
    g_knock_sensor_error = 0u;
    Diagnostics_Process();
    if (g_dtc_list[49u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 3;
    }
    return 0;
}
