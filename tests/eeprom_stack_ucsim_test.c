#include "diagnostics.h"
#include "lambda.h"
#include "knock.h"

/* Модель шины не должна сдвигать production-базу IDATA-стека. */
#define EEPROM24_TEST_STORAGE OPENJ7_XDATA
#define OPENJ7_TEST_EEPROM_DRIVER_NO_MAIN 1
#include "eeprom_driver_ucsim_test.c"
#include "../src/eeprom_store.c"

#if defined(OPENJ7_TEST_EEPROM_OLT_PATH)
/* В обычном smoke OLT намеренно не пишет EEPROM. Здесь нужен production-путь
 * вплоть до таймаута физической передачи, без перехода в загрузчик. */
#undef OPENJ7_TEST_ALL
#undef OPENJ7_TEST_OLT
#undef OPENJ7_TEST_BENCH
#undef OPENJ7_SMOKE_TEST
#undef OPENJ7_DEBUG
#include "../src/olt.c"
#endif

int main(void)
{
    uint16_t index;

    position = 0u;
    calls = 0u;
    nack_call = 0u;
    state = 0u;
    wrote = 0u;
    timeout = 0u;
    corruption = 0u;
    expected_length = 16u;
    received = 0u;
    ack_error = 0u;
    for (index = 0u; index < 512u; ++index) {
        memory[index] = 0xFFu;
    }
    Diagnostics_Init();
    Diagnostics_Clear_All_DTCs();
    Lambda_Init();
    Knock_Init();
    if (EEPROMStore_Load_All() != 0u || EEPROMStore_Commit_All() != 1u
            || EEPROMStore_Load_All() != 1u) {
        return 1;
    }
    g_dtc_eeprom_dirty = 1u;
    if (DTC_Save_To_EEPROM() != 1u || g_dtc_eeprom_dirty != 0u) {
        return 2;
    }
    g_lambda_learning_dirty = 1u;
    if (Lambda_Save_Learning() != 1u || g_lambda_learning_dirty != 0u) {
        return 3;
    }
    if (EEPROMStore_Clear_Adaptations() != 1u || EEPROMStore_Load_All() != 0u
            || g_eeprom_store_error != 0u) {
        return 4;
    }
    g_dtc_eeprom_dirty = 1u;
    timeout = 1u;
    wrote = 1u;
    if (DTC_Save_To_EEPROM() != 0u || g_eeprom_store_error != 1u
            || g_dtc_eeprom_dirty != 1u) {
        return 5;
    }
    timeout = 0u;
#if defined(OPENJ7_TEST_EEPROM_OLT_PATH)
    OLT_Init();
    g_olt_ram_mode = 1u;
    olt_hsp_enabled = 1u;
    g_lambda_learning_dirty = 1u;
    olt_rx_count = 7u;
    olt_rx_frame[0] = 0x83u;
    olt_rx_frame[1] = 0x10u;
    olt_rx_frame[2] = 0xF1u;
    olt_rx_frame[3] = 0x30u;
    olt_rx_frame[4] = 0x71u;
    olt_rx_frame[5] = 0xFFu;
    olt_rx_frame[6] = 0x24u;
    olt_rx_ready = 1u;
    Process_OLT();
    if (g_lambda_learning_dirty != 0u || !EEPROMStore_Load_All()
            || olt_last_status != OLT_STATUS_BOOTLOADER_TX_TIMEOUT) {
        return 6;
    }
    OLT_Init();
    g_olt_ram_mode = 1u;
    olt_rx_count = 7u;
    olt_rx_frame[5] = 0xFEu;
    olt_rx_frame[6] = 0x23u;
    olt_rx_ready = 1u;
    Process_OLT();
    if (EEPROMStore_Load_All() || g_eeprom_store_error
            || olt_last_status != OLT_STATUS_BOOTLOADER_TX_TIMEOUT) {
        return 7;
    }
#endif
    return 0;
}
