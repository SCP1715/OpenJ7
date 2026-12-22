#include "diagnostics.h"
#include "sensors.h"

int main(void)
{
    uint8_t slot;

    Diagnostics_Clear_All_DTCs();
    /* Нулевой источник не должен оживать даже из EEPROM с active-битом.
     * Отдельный образ сохраняет проверку в пределах 64-КиБ адресного поля. */
    for (slot = 52u; slot < OPENJ7_DTC_CAPACITY; ++slot) {
        if (slot == 59u) {
            continue;
        }
#if defined(TRIGGER_60_2)
        if (slot == 56u) {
            Diagnostics_Load_EEPROM_DTC(slot, OPENJ7_DTC_STATUS_STORED, 0xFEu);
            if (g_dtc_list[slot].code != OPENJ7_DTC_SYNC_UNUSED
                    || g_dtc_list[slot].status != OPENJ7_DTC_STATUS_STORED) {
                return 2;
            }
            continue;
        }
#endif
        if (Diagnostics_DTC_Code_For_EEPROM_Index(slot) == 0u) {
            break;
        }
        Diagnostics_Load_EEPROM_DTC(slot, OPENJ7_DTC_STATUS_ACTIVE, 0xFFu);
        if (g_dtc_list[slot].code != 0u
                || g_dtc_list[slot].status != OPENJ7_DTC_STATUS_INACTIVE) {
            return 1;
        }
        Diagnostics_Load_EEPROM_DTC(slot, OPENJ7_DTC_STATUS_STORED, 0xFEu);
        if (g_dtc_list[slot].code != 0u) {
            return 1;
        }
    }
    if (Diagnostics_DTC_Code_For_EEPROM_Index(OPENJ7_DTC_CAPACITY) != 0u
            || Diagnostics_DTC_Code_For_EEPROM_Index(255u) != 0u) {
        return 1;
    }

    /* Старение age не меняет EEPROM-представление DTC и не должно
     * повторно записывать все страницы журнала каждую секунду. */
    Diagnostics_Clear_All_DTCs();
    g_dtc_eeprom_dirty = 0u;
    g_diagnostic_second_tick = 0u;
    g_sensor_map_raw = 0u;
    Diagnostics_Process();
    if (g_dtc_list[0].status != OPENJ7_DTC_STATUS_ACTIVE
            || g_dtc_eeprom_dirty == 0u) {
        return 3;
    }
    g_sensor_map_raw = 0x80u;
    g_sensor_map_valid = 1u;
    g_dtc_eeprom_dirty = 0u;
    Diagnostics_Process();
    if (g_dtc_list[0].status != OPENJ7_DTC_STATUS_STORED
            || g_dtc_list[0].age != 0xFFu || g_dtc_eeprom_dirty == 0u) {
        return 4;
    }
    g_dtc_eeprom_dirty = 0u;
    g_diagnostic_second_tick = 1u;
    Diagnostics_Process();
    if (g_dtc_list[0].age != 0xFEu || g_dtc_eeprom_dirty != 0u
            || g_diagnostic_second_tick != 2u) {
        return 5;
    }
    g_diagnostic_second_tick = 0u;

    /* В режиме ДМРВ CODE[0x5F02].0=0, поэтому нулевой вход ДАД
     * не должен создавать ложную ошибку 0105. */
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Test_Set_Map_Monitor_Enabled(0u);
    g_sensor_map_raw = 0u;
    Diagnostics_Process();
    if (g_dtc_list[0].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 6;
    }

    /* При выборе ДАД тот же выход за порог должен активировать 0105. */
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Test_Set_Map_Monitor_Enabled(1u);
    Diagnostics_Process();
    if (g_dtc_list[0].code != OPENJ7_DTC_MAP_SENSOR
            || g_dtc_list[0].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 7;
    }
    return 0;
}
