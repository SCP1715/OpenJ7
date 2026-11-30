#include "eeprom_store.h"

#include "diagnostics.h"
#include "eeprom_24lc04.h"
#include "calibration_data.h"
#include "lambda.h"
#include "knock.h"

#define EEPROM_STORE_MAGIC_0 0x4Fu
#define EEPROM_STORE_MAGIC_1 0x4Au
#define EEPROM_STORE_VERSION 1u
#define EEPROM_STORE_FLAG_VALID 0x01u
#define EEPROM_STORE_FLAG_DIRTY 0x02u
#define EEPROM_STORE_CRC_LOW_OFFSET 4u
#define EEPROM_STORE_CRC_HIGH_OFFSET 5u
#define EEPROM_STORE_ACTIVE_BITMAP_OFFSET OPENJ7_EEPROM_DTC_OFFSET
#define EEPROM_STORE_CONFIRMED_BITMAP_OFFSET \
    (OPENJ7_EEPROM_DTC_OFFSET + 0x20u)
#define EEPROM_STORE_DTC_SLOT_COUNT OPENJ7_DTC_CAPACITY
/* Между плоскостями bitmap зарезервировано 0x20 байт; девятый байт
 * не меняет ни адреса старых 64 битов, ни существующий формат EEPROM. */
#if ((EEPROM_STORE_DTC_SLOT_COUNT + 7u) / 8u) > 0x20u
#error DTC_bitmap_exceeds_reserved_EEPROM_plane
#endif
#define EEPROM_STORE_DTC_AGE_MAX 0xFFu

#if OPENJ7_EEPROM_LAMBDA_SIZE != 256u \
    || Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT > 255u \
    || (Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT % EEPROM24_PAGE_SIZE) != 0u \
    || (OPENJ7_EEPROM_KNOCK_SIZE % EEPROM24_PAGE_SIZE) != 0u \
    || (OPENJ7_EEPROM_DTC_SIZE % EEPROM24_PAGE_SIZE) != 0u \
    || (OPENJ7_EEPROM_DTC_OFFSET % EEPROM24_PAGE_SIZE) != 0u \
    || (OPENJ7_EEPROM_LAMBDA_OFFSET % EEPROM24_PAGE_SIZE) != 0u \
    || (OPENJ7_EEPROM_KNOCK_OFFSET % EEPROM24_PAGE_SIZE) != 0u \
    || OPENJ7_EEPROM_STORE_SIZE / EEPROM24_PAGE_SIZE > 255u
#error EEPROM_store_byte_indices_require_current_page_geometry
#endif

/* Разметка OpenJ7, принятая в Iteration 31. Одна страница записи — 16 байт. */
static OPENJ7_XDATA uint8_t eeprom_store_page[EEPROM24_PAGE_SIZE];
static OPENJ7_XDATA uint8_t eeprom_store_dtc_bits[OPENJ7_EEPROM_DTC_SIZE];
static OPENJ7_XDATA uint16_t eeprom_store_actual;
/* Транзакции выполняются последовательно из foreground и уже используют одну
 * страницу. Контекст в XDATA не добавляет вложенности к аппаратному I2C-стеку. */
static OPENJ7_XDATA uint8_t eeprom_store_write_page_number;
static const OPENJ7_XDATA uint8_t * OPENJ7_XDATA eeprom_store_write_source;
static OPENJ7_XDATA uint8_t eeprom_store_write_pages;
static OPENJ7_XDATA uint8_t eeprom_store_knock_offset;
static OPENJ7_XDATA uint8_t eeprom_store_valid_before;
static OPENJ7_XDATA uint8_t eeprom_store_write_mode;
OPENJ7_XDATA uint8_t g_eeprom_store_error;

#if defined(OPENJ7_TEST_DTC_MASK)
void EEPROMStore_Test_Set_Error(uint8_t error)
{
    g_eeprom_store_error = error != 0u ? 1u : 0u;
}
#endif

#if defined(__SDCC_STACK_AUTO)
static uint16_t eeprom_store_crc_step(uint16_t crc, uint8_t value) __naked
{
    /* Тот же CCITT 0x1021, MSB-first, восемь шагов; формат EEPROM неизменен.
     * Значение следует за двухбайтным return address; R0 сохраняется. */
    __asm
        push ar0
        mov a,sp
        add a,#-3
        mov r0,a
        mov a,@r0
        xrl dph,a
        mov b,#8
    001$:
        mov a,dpl
        add a,acc
        mov dpl,a
        mov a,dph
        rlc a
        mov dph,a
        jnc 002$
        xrl dpl,#0x21
        xrl dph,#0x10
    002$:
        djnz b,001$
        pop ar0
        ret
    __endasm;
}
#else
static uint16_t eeprom_store_crc_step(uint16_t crc, uint8_t value)
{
    uint8_t bit;

    crc ^= (uint16_t)value << 8;
    for (bit = 0u; bit < 8u; ++bit) {
        crc = (crc & 0x8000u) != 0u
            ? (uint16_t)((crc << 1) ^ 0x1021u)
            : (uint16_t)(crc << 1);
    }
    return crc;
}
#endif

static EEPROM24_Result eeprom_store_read_header(void)
{
    uint8_t index;

    for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
        if (EEPROM24_Read_Byte(index) != EEPROM24_OK) {
            return EEPROM24_NACK;
        }
        eeprom_store_page[index] = EEPROM24_Read_Value;
    }
    return EEPROM24_OK;
}

/* Убираем лишний return address из глубокой цепочки сохранения EEPROM. */
#define eeprom_store_write_page(address) \
    EEPROM24_Write_Page_Verified((address), eeprom_store_page, EEPROM24_PAGE_SIZE)

static EEPROM24_Result eeprom_store_write_header(uint8_t flags)
{
    if (eeprom_store_read_header() != EEPROM24_OK) {
        return EEPROM24_NACK;
    }

    eeprom_store_page[0] = EEPROM_STORE_MAGIC_0;
    eeprom_store_page[1] = EEPROM_STORE_MAGIC_1;
    eeprom_store_page[2] = EEPROM_STORE_VERSION;
    eeprom_store_page[3] = flags;
    eeprom_store_page[EEPROM_STORE_CRC_LOW_OFFSET] = (uint8_t)eeprom_store_actual;
    eeprom_store_page[EEPROM_STORE_CRC_HIGH_OFFSET] = (uint8_t)(eeprom_store_actual >> 8);
    return eeprom_store_write_page(0u);
}

static uint8_t eeprom_store_crc(void)
{
    uint16_t address;
    uint16_t crc = 0xFFFFu;
    uint8_t value;

    for (address = 0u; address < OPENJ7_EEPROM_STORE_SIZE; ++address) {
        if (address == 3u) {
            /* CRC рассчитывается для итогового VALID-состояния. */
            value = EEPROM_STORE_FLAG_VALID;
        } else if (address == EEPROM_STORE_CRC_LOW_OFFSET
                || address == EEPROM_STORE_CRC_HIGH_OFFSET) {
            /* Поле CRC входит в структуру как два нулевых байта. */
            value = 0u;
        } else if (EEPROM24_Read_Byte(address) == EEPROM24_OK) {
            value = EEPROM24_Read_Value;
        } else {
            return 0u;
        }
        crc = eeprom_store_crc_step(crc, value);
    }
    eeprom_store_actual = crc;
    return 1u;
}

static uint8_t eeprom_store_validate(void)
{
    if (eeprom_store_read_header() != EEPROM24_OK) {
        return 2u;
    }
    if (eeprom_store_page[0] != EEPROM_STORE_MAGIC_0
            || eeprom_store_page[1] != EEPROM_STORE_MAGIC_1
            || eeprom_store_page[2] != EEPROM_STORE_VERSION
            || eeprom_store_page[3] != EEPROM_STORE_FLAG_VALID) {
        return 0u;
    }
    if (eeprom_store_crc() == 0u) {
        return 2u;
    }
    /* Расчёт CRC читает EEPROM и сохраняет буфер заголовка. Ожидаемое
     * значение остаётся в нём на протяжении всего обхода. */
    if ((uint8_t)eeprom_store_actual != eeprom_store_page[EEPROM_STORE_CRC_LOW_OFFSET]
            || (uint8_t)(eeprom_store_actual >> 8)
                != eeprom_store_page[EEPROM_STORE_CRC_HIGH_OFFSET]) {
        return 2u;
    }
    return 1u;
}

enum {
    EEPROM_AREA_DTC,
    EEPROM_AREA_LAMBDA,
    EEPROM_AREA_KNOCK,
    EEPROM_AREA_KNOCK_TAIL,
    EEPROM_AREA_RESET_LAMBDA,
    EEPROM_AREA_RESET_KNOCK
};

static uint8_t eeprom_store_write_area(uint8_t area)
{
    static const OPENJ7_CODE_CONST uint8_t starts[] = {
        OPENJ7_EEPROM_DTC_OFFSET / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_LAMBDA_OFFSET / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_KNOCK_OFFSET / EEPROM24_PAGE_SIZE,
        (OPENJ7_EEPROM_KNOCK_OFFSET + Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT)
            / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_LAMBDA_OFFSET / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_KNOCK_OFFSET / EEPROM24_PAGE_SIZE
    };
    static const OPENJ7_CODE_CONST uint8_t pages[] = {
        OPENJ7_EEPROM_DTC_SIZE / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_LAMBDA_SIZE / EEPROM24_PAGE_SIZE,
        Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT / EEPROM24_PAGE_SIZE,
        (OPENJ7_EEPROM_KNOCK_SIZE - Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT)
            / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_LAMBDA_SIZE / EEPROM24_PAGE_SIZE,
        OPENJ7_EEPROM_KNOCK_SIZE / EEPROM24_PAGE_SIZE
    };
    uint8_t index;

    /* Все области выровнены по странице. Номер страницы помещается в байт. */
    eeprom_store_write_page_number = starts[area];
    eeprom_store_write_pages = pages[area];
    eeprom_store_write_mode = area;
    if (area == EEPROM_AREA_DTC) {
        eeprom_store_write_source = eeprom_store_dtc_bits;
    } else if (area == EEPROM_AREA_LAMBDA) {
        eeprom_store_write_source = (const OPENJ7_XDATA uint8_t *)g_lambda_learning_table;
    } else if (area == EEPROM_AREA_KNOCK) {
        eeprom_store_knock_offset = 0u;
    } else {
        uint8_t value = area == EEPROM_AREA_KNOCK_TAIL ? 0u : 0xFFu;
        for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
            eeprom_store_page[index] = value;
        }
    }
    do {
        if (eeprom_store_write_mode < EEPROM_AREA_KNOCK) {
            for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
                eeprom_store_page[index] = *eeprom_store_write_source++;
            }
        } else if (eeprom_store_write_mode == EEPROM_AREA_KNOCK) {
            /* У обучения детонации нет публичного указателя на RAM;
             * все 48 ячеек читаются через тот же getter, что и раньше. */
            for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
                eeprom_store_page[index] =
                    Knock_Get_Learning_Value(eeprom_store_knock_offset++);
            }
        }
        if (eeprom_store_write_page((uint16_t)eeprom_store_write_page_number
                * EEPROM24_PAGE_SIZE) != EEPROM24_OK) {
            return 0u;
        }
        ++eeprom_store_write_page_number;
    } while (--eeprom_store_write_pages != 0u);
    return 1u;
}

static uint8_t eeprom_store_encode_dtc(void)
{
    uint8_t index;
    uint8_t slot;
    uint8_t bit;
    uint16_t code;

    for (index = 0u; index < OPENJ7_EEPROM_DTC_SIZE; ++index) {
        eeprom_store_dtc_bits[index] = 0u;
    }

    for (slot = 0u; slot < OPENJ7_DTC_CAPACITY; ++slot) {
        code = g_dtc_list[slot].code;
        if (code == 0u) {
            continue;
        }
        for (index = 0u; index < EEPROM_STORE_DTC_SLOT_COUNT; ++index) {
            if (Diagnostics_DTC_Code_For_EEPROM_Index(index) == code) {
                bit = (uint8_t)(1u << (index & 0x07u));
                if (g_dtc_list[slot].status == OPENJ7_DTC_STATUS_ACTIVE) {
                    eeprom_store_dtc_bits[index >> 3] |= bit;
                    eeprom_store_dtc_bits[0x20u + (index >> 3)] |= bit;
                } else if (g_dtc_list[slot].status == OPENJ7_DTC_STATUS_STORED) {
                    eeprom_store_dtc_bits[0x20u + (index >> 3)] |= bit;
                }
                break;
            }
        }
        if (index == EEPROM_STORE_DTC_SLOT_COUNT) {
            return 0u;
        }
    }
    return 1u;
}

static uint8_t eeprom_store_load_payload(void)
{
    uint8_t index;
    uint8_t status;
    uint8_t bit;
    uint8_t active = 0u;
    uint8_t confirmed = 0u;

    /* Ровно 256 ячеек: байтовый индекс обходит их до первого wrap. */
    index = 0u;
    do {
        if (EEPROM24_Read_Byte(
                (uint16_t)(OPENJ7_EEPROM_LAMBDA_OFFSET + index))
                != EEPROM24_OK) {
            return 0u;
        }
        g_lambda_learning_table[index] = (int8_t)EEPROM24_Read_Value;
    } while (++index != 0u);

    for (index = 0u; index < Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT; ++index) {
        if (EEPROM24_Read_Byte(
                (uint16_t)(OPENJ7_EEPROM_KNOCK_OFFSET + index))
                != EEPROM24_OK) {
            return 0u;
        }
        Knock_Load_Learning_Value(index, EEPROM24_Read_Value);
    }

    for (index = 0u; index < EEPROM_STORE_DTC_SLOT_COUNT; ++index) {
        if ((index & 0x07u) == 0u) {
            if (EEPROM24_Read_Byte((uint16_t)(EEPROM_STORE_ACTIVE_BITMAP_OFFSET
                    + (index >> 3))) != EEPROM24_OK) {
                return 0u;
            }
            active = EEPROM24_Read_Value;
            if (EEPROM24_Read_Byte((uint16_t)(
                    EEPROM_STORE_CONFIRMED_BITMAP_OFFSET + (index >> 3)))
                    != EEPROM24_OK) {
                return 0u;
            }
            confirmed = EEPROM24_Read_Value;
        }
        bit = (uint8_t)(1u << (index & 0x07u));
        status = (active & bit) != 0u ? OPENJ7_DTC_STATUS_ACTIVE
            : (confirmed & bit) != 0u ? OPENJ7_DTC_STATUS_STORED
            : OPENJ7_DTC_STATUS_INACTIVE;
        Diagnostics_Load_EEPROM_DTC(index, status,
            EEPROM_STORE_DTC_AGE_MAX);
    }
    return 1u;
}

uint8_t EEPROMStore_Load_All(void)
{
    uint8_t validation;

    Diagnostics_Clear_All_DTCs();
    validation = eeprom_store_validate();
    if (validation != 1u || eeprom_store_load_payload() == 0u) {
        if (validation != 0u) {
            g_eeprom_store_error = 1u;
        }
        Diagnostics_Clear_All_DTCs();
        Lambda_Reset_Learning();
        Knock_Reset_Learning();
        return 0u;
    }
    g_lambda_learning_dirty = 0u;
    g_dtc_eeprom_dirty = 0u;
    g_eeprom_store_error = 0u;
    Knock_Clear_Learning_Dirty();
    return 1u;
}

uint8_t EEPROMStore_Commit_All(void)
{
    uint8_t index;

    eeprom_store_valid_before = eeprom_store_validate();
    if (eeprom_store_valid_before == 2u) {
        g_eeprom_store_error = 1u;
        eeprom_store_valid_before = 0u;
    }
    eeprom_store_actual = 0u;
    if (eeprom_store_encode_dtc() == 0u
            || eeprom_store_write_header(EEPROM_STORE_FLAG_DIRTY)
                != EEPROM24_OK) {
        goto eeprom_store_commit_failed;
    }

    if (eeprom_store_write_area(EEPROM_AREA_DTC) == 0u
            || eeprom_store_write_area(EEPROM_AREA_LAMBDA) == 0u
            || eeprom_store_write_area(EEPROM_AREA_KNOCK) == 0u
            || (eeprom_store_valid_before == 0u
                && eeprom_store_write_area(EEPROM_AREA_KNOCK_TAIL) == 0u)) {
        goto eeprom_store_commit_failed;
    }

    if (eeprom_store_crc() == 0u) {
        goto eeprom_store_commit_failed;
    }
    if (eeprom_store_write_header(EEPROM_STORE_FLAG_DIRTY)
                != EEPROM24_OK) {
        goto eeprom_store_commit_failed;
    }
    if (eeprom_store_write_header(EEPROM_STORE_FLAG_VALID)
            != EEPROM24_OK) {
        goto eeprom_store_commit_failed;
    }

    g_lambda_learning_dirty = 0u;
    g_dtc_eeprom_dirty = 0u;
    g_eeprom_store_error = 0u;
    Knock_Clear_Learning_Dirty();
    for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
        eeprom_store_page[index] = 0u;
    }
    return 1u;

eeprom_store_commit_failed:
    g_eeprom_store_error = 1u;
    return 0u;
}

uint8_t EEPROMStore_Clear_Adaptations(void)
{
    /* DIRTY инвалидирует весь снимок до завершения обеих областей. */
    eeprom_store_actual = 0u;
    if (eeprom_store_write_header(EEPROM_STORE_FLAG_DIRTY)
            != EEPROM24_OK
            || eeprom_store_write_area(EEPROM_AREA_RESET_LAMBDA) == 0u
            || eeprom_store_write_area(EEPROM_AREA_RESET_KNOCK) == 0u) {
        goto eeprom_store_clear_failed;
    }

    /* VALID=0 оставляет загрузчику выбор калибровочных значений по умолчанию. */
    if (eeprom_store_write_header(0u) != EEPROM24_OK) {
        goto eeprom_store_clear_failed;
    }
    g_eeprom_store_error = 0u;
    return 1u;

eeprom_store_clear_failed:
    g_eeprom_store_error = 1u;
    return 0u;
}
