#include "diagnostics.h"
#include "eeprom_24lc04.h"
#include "lambda.h"
#include "knock.h"
#include "hal.h"

/* При обрыве модель портит остаток физической страницы.
 * Load_All заново строит состояние из содержимого микросхемы. */
static OPENJ7_XDATA uint8_t memory[EEPROM24_CAPACITY];
static OPENJ7_XDATA uint8_t baseline[EEPROM24_CAPACITY];
static OPENJ7_XDATA uint16_t writes;
static OPENJ7_XDATA uint16_t cut_at_write;
static OPENJ7_XDATA uint8_t surviving_prefix;
static OPENJ7_XDATA uint8_t cut_phase;
static OPENJ7_XDATA uint8_t journal_slot;

OPENJ7_XDATA uint8_t EEPROM24_Page[EEPROM24_PAGE_SIZE];
OPENJ7_XDATA OpenJ7_DTC_Entry g_dtc_list[OPENJ7_DTC_CAPACITY];
OPENJ7_XDATA int8_t g_lambda_learning_table[256];
OPENJ7_XDATA uint8_t g_knock_learning_table[48];
OPENJ7_BIT g_lambda_learning_dirty;
OPENJ7_BIT g_dtc_eeprom_dirty;
OPENJ7_BIT volatile g_knock_learning_dirty;

void HAL_Watchdog_Feed(void) {}
void HAL_Timer1_ISR(void) __interrupt (3) {}
void HAL_CCU_Compare_ISR(void) __interrupt (18) {}

void Diagnostics_Clear_All_DTCs(void)
{
    uint8_t slot;
    for (slot = 0u; slot < OPENJ7_DTC_CAPACITY; ++slot) {
        g_dtc_list[slot].status = OPENJ7_DTC_STATUS_INACTIVE;
    }
}

void Diagnostics_Restore_Saved_DTC(uint8_t slot, uint8_t status)
{
    g_dtc_list[slot].status = status;
}

void Lambda_Reset_Learning(void)
{
    uint8_t i = 0u;
    do {
        g_lambda_learning_table[i] = 0;
    } while (++i != 0u);
}

void Knock_Reset_Learning(void)
{
    uint8_t i;
    for (i = 0u; i < sizeof(g_knock_learning_table); ++i) {
        g_knock_learning_table[i] = 0u;
    }
}

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
void Knock_Clear_Learning_Dirty(void) { g_knock_learning_dirty = 0u; }
#endif

EEPROM24_Result EEPROM24_Read_Page(uint8_t page)
{
    uint8_t i;
    uint16_t address = (uint16_t)page * EEPROM24_PAGE_SIZE;

    for (i = 0u; i < EEPROM24_PAGE_SIZE; ++i) {
        EEPROM24_Page[i] = memory[address + i];
    }
    return EEPROM24_OK;
}

EEPROM24_Result EEPROM24_Write_Full_Page(uint8_t page)
{
    uint8_t i;
    uint16_t address = (uint16_t)page * EEPROM24_PAGE_SIZE;

    ++writes;
    if (writes == cut_at_write) {
        for (i = 0u; i < EEPROM24_PAGE_SIZE; ++i) {
            memory[address + i] = i < surviving_prefix
                ? EEPROM24_Page[i] : (uint8_t)(EEPROM24_Page[i] ^ 0x80u);
        }
        return EEPROM24_VERIFY_ERROR;
    }
    for (i = 0u; i < EEPROM24_PAGE_SIZE; ++i) {
        memory[address + i] = EEPROM24_Page[i];
    }
    return EEPROM24_OK;
}

#include "../src/eeprom_store.c"

static void legacy_image(void)
{
    uint8_t bit;
    uint16_t i, crc = 0xFFFFu;

    for (i = 0u; i < EEPROM24_CAPACITY; ++i) {
        memory[i] = 0u;
    }
    memory[0] = 0x4Fu;
    memory[1] = 0x4Au;
    memory[2] = 1u;
    memory[3] = 1u;
    memory[0x010u] = 1u;
    memory[0x030u] = 3u;
    memory[0x055u] = 63u;
    memory[0x0B0u] = (uint8_t)(int8_t)-37;
    memory[0x0C0u] = 120u;
    memory[0x0C1u] = (uint8_t)(int8_t)-120;
    memory[0x15Au] = 37u;
    memory[0x1FFu] = 0xA7u;
    for (i = 0u; i < EEPROM24_CAPACITY; ++i) {
        crc ^= (uint16_t)memory[i] << 8;
        for (bit = 0u; bit < 8u; ++bit) {
            crc = (crc & 0x8000u) != 0u
                ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
        }
    }
    memory[4] = (uint8_t)crc;
    memory[5] = (uint8_t)(crc >> 8);
}

static uint8_t service_all(void)
{
    uint8_t steps = 0u;
    while (EEPROMStore_Is_Busy()) {
        uint16_t before = writes;
        uint8_t ok = EEPROMStore_Service();

        if (writes - before > 1u || ++steps == 100u) {
            return 2u;
        }
        if (!ok) {
            return 0u;
        }
    }
    return 1u;
}

int main(void)
{
    uint16_t i;
    uint8_t expect_new;

    legacy_image();
    if (!EEPROMStore_Load_All() || g_lambda_learning_table[5] != 63
            || g_lambda_learning_table[0x60u] != -37
            || g_lambda_learning_table[0x70u] != 100
            || g_lambda_learning_table[0x71u] != -100
            || g_dtc_list[0].status != OPENJ7_DTC_STATUS_ACTIVE
            || g_dtc_list[1].status != OPENJ7_DTC_STATUS_STORED
            || g_knock_learning_table[10] != 37u) {
        return 1;
    }
    writes = 0u;
    cut_at_write = 1u;
    surviving_prefix = 7u;
    if (!EEPROMStore_Begin_Commit() || service_all() != 0u
            || !EEPROMStore_Load_All() || g_lambda_learning_table[5] != 63) {
        return 2;
    }
    cut_at_write = 0u;
    if (!EEPROMStore_Begin_Commit() || service_all() != 1u
            || !EEPROMStore_Load_All() || memory[0x1FFu] != 0xA7u) {
        return 3;
    }

    /* Обе пары журнала, все длины частичной страницы и три этапа записи. */
    for (journal_slot = 0u; journal_slot < 2u; ++journal_slot) {
        for (i = 0u; i < EEPROM24_CAPACITY; ++i) {
            baseline[i] = memory[i];
        }
        for (cut_phase = 1u; cut_phase <= 3u; ++cut_phase) {
            for (surviving_prefix = 0u; surviving_prefix <= EEPROM24_PAGE_SIZE;
                    ++surviving_prefix) {
                for (i = 0u; i < EEPROM24_CAPACITY; ++i) {
                    memory[i] = baseline[i];
                }
                if (!EEPROMStore_Load_All() || g_lambda_learning_table[5] != 63) {
                    return 4;
                }
                g_lambda_learning_table[5] = -71;
                writes = 0u;
                cut_at_write = cut_phase;
                if (!EEPROMStore_Begin_Commit() || service_all() != 0u
                        || g_eeprom_store_error == 0u) {
                    return 5;
                }
                cut_at_write = 0u;
                expect_new = cut_phase == 3u
                    || (cut_phase == 2u && surviving_prefix == EEPROM24_PAGE_SIZE);

                /* Второй обрыв уже в ходе восстановления. */
                if (cut_phase == 3u && surviving_prefix == 7u) {
                    cut_at_write = writes + 1u;
                    if (EEPROMStore_Load_All() || !g_eeprom_store_error) {
                        return 6;
                    }
                    cut_at_write = 0u;
                }
                if (!EEPROMStore_Load_All() || g_eeprom_store_error
                        || g_lambda_learning_table[5] != (expect_new ? -71 : 63)
                        || g_lambda_learning_table[0x60u] != -37
                        || g_knock_learning_table[10] != 37u
                        || g_dtc_list[0].status != OPENJ7_DTC_STATUS_ACTIVE) {
                    return 7;
                }
            }
        }
        for (i = 0u; i < EEPROM24_CAPACITY; ++i) {
            memory[i] = baseline[i];
        }
        if (!EEPROMStore_Load_All()) {
            return 8;
        }
        g_knock_learning_table[0] ^= 0x5Au;
        if (!EEPROMStore_Begin_Commit() || service_all() != 1u) {
            return 9;
        }
    }

    writes = 0u;
    memory[0x0B0u] ^= 1u;
    if (EEPROMStore_Load_All() || !g_eeprom_store_error || writes != 0u) {
        return 10;
    }
    memory[0x0B0u] ^= 1u;
    if (!EEPROMStore_Load_All() || !EEPROMStore_Clear_Adaptations()
            || EEPROMStore_Load_All() || g_eeprom_store_error) {
        return 11;
    }
    for (i = 0x50u; i < EEPROM24_CAPACITY; ++i) {
        if (memory[i] != 0xFFu) {
            return 12;
        }
    }
    g_lambda_learning_table[5] = 12;
    if (!EEPROMStore_Begin_Commit() || service_all() != 1u
            || !EEPROMStore_Load_All() || g_lambda_learning_table[5] != 12) {
        return 13;
    }
    return 0;
}
