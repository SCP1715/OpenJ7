#include "diagnostics.h"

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
    return 0;
}
