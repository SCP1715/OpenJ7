#include "diagnostics.h"
#include "hal.h"
#include "sensors.h"
#include "dtc_flag_fixture.h"

/* До CRT: проверка действительно обнаруживает потерю XSEG-маркера,
 * а не только повторный HAL_Init после уже завершённого startup. */
unsigned char __sdcc_external_startup(void) __nonbanked
{
    HAL_Test_Set_Reset_State(0x40u, 0x55u);
    return 0u;
}

int main(void)
{
    uint8_t marker;
    uint8_t cause;
    uint8_t second;
    uint8_t tick;

    HAL_Init();
    if (g_hal_processor_reset != 0u) {
        return 1;
    }
    /* Первый HAL_Init погасил прежние 55h: повторный WDT уже аварийный. */
    HAL_Init();
    if (g_hal_processor_reset != 60u) {
        return 2;
    }
    for (cause = 0u; cause < 4u; ++cause) {
        marker = 0u;
        do {
            HAL_Test_Set_Reset_State((uint8_t)(cause << 6), marker);
            HAL_Init();
            if (g_hal_processor_reset != (
                    (cause & 1u) != 0u && marker != 0x55u ? 60u : 0u)) {
                return 3;
            }
        } while (++marker != 0u);
    }
    Diagnostics_Init();
    Diagnostics_Clear_All_DTCs();
    HAL_Test_Set_Reset_State(0x40u, 0u);
    HAL_Init();
    Diagnostics_Test_Set_DTC_Mask(0u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[51u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 4;
    }
    Diagnostics_Test_Set_DTC_Mask(0u, 0x20u);
    Diagnostics_Process();
    if (g_dtc_list[51u].code != OPENJ7_DTC_PROCESSOR_RESET
            || g_dtc_list[51u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 5;
    }
    /* Пустой вызов без тика не расходует выдержку. */
    for (tick = 0u; tick < 100u; ++tick) {
        Diagnostics_Update_Actuator_Monitors(128u, 0u, 0u);
    }
    for (second = 0u; second < 59u; ++second) {
        for (tick = 0u; tick < 50u; ++tick) {
            Diagnostics_Update_Actuator_Monitors(128u, 0u, 1u);
        }
    }
    for (tick = 0u; tick < 49u; ++tick) {
        Diagnostics_Update_Actuator_Monitors(128u, 0u, 1u);
    }
    if (g_hal_processor_reset != 1u) {
        return 6;
    }
    Diagnostics_Update_Actuator_Monitors(128u, 0u, 1u);
    Diagnostics_Process();
    if (g_hal_processor_reset != 0u
            || g_dtc_list[51u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 7;
    }
    /* EEPROM-индекс нового монитора не сдвигает прежние 0..50. */
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Load_EEPROM_DTC(51u, OPENJ7_DTC_STATUS_STORED, 0xFEu);
    if (g_dtc_list[51u].code != OPENJ7_DTC_PROCESSOR_RESET) {
        return 8;
    }
    return 0;
}
