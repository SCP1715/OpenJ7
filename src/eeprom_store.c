#include "eeprom_store.h"

#include "diagnostics.h"
#include "eeprom_24lc04.h"
#include "calibration_data.h"
#include "lambda.h"
#include "knock.h"
#include "hal.h"

#define STORE_MAGIC_0 0x4Fu
#define STORE_MAGIC_1 0x4Au
#define STORE_VERSION 2u
#define STORE_DTC_ACTIVE_PAGE 1u
#define STORE_DESCRIPTOR_FIRST 2u
#define STORE_DTC_CONFIRMED_PAGE 3u
#define STORE_DESCRIPTOR_SECOND 4u
#define STORE_LAMBDA_FIRST 5u
#define STORE_KNOCK_FIRST 21u
#define STORE_LAST_DATA_PAGE 23u
#define STORE_JOURNAL_PAGE 24u
#define STORE_CLEARED 0xFFu

#if EEPROM24_PAGE_SIZE != 16u || EEPROM24_CAPACITY != 512u \
    || OPENJ7_EEPROM_DTC_OFFSET != 16u * STORE_DTC_ACTIVE_PAGE \
    || OPENJ7_DTC_CAPACITY > 128u \
    || OPENJ7_EEPROM_LAMBDA_OFFSET != 16u * STORE_LAMBDA_FIRST \
    || OPENJ7_EEPROM_LAMBDA_SIZE != 256u \
    || OPENJ7_EEPROM_KNOCK_OFFSET != 16u * STORE_KNOCK_FIRST \
    || Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT != 48u
#error EEPROM_store_page_geometry_changed
#endif

enum {
    STORE_PREPARE,
    STORE_WRITE_JOURNAL,
    STORE_WRITE_DESCRIPTOR,
    STORE_WRITE_HOME
};

/* Только главный цикл обращается к хранилищу. Буферы остаются в XDATA
 * между шагами, включая повторную попытку после ошибки I2C. */
#define store_io EEPROM24_Page
static OPENJ7_XDATA uint8_t store_dtc[2u * EEPROM24_PAGE_SIZE];
static OPENJ7_XDATA uint16_t store_checksum;
static OPENJ7_XDATA uint16_t store_page_crc;
static OPENJ7_XDATA uint16_t store_read_checksum;
static uint8_t store_revision;
static uint8_t store_target;
static uint8_t store_cursor;
/* BIT_BANK требует свободный байт 0x2F. Фазы записи занимают два
 * младших бита, флаги хранилища помещаются в тот же байт DATA. */
#define STORE_STAGE_MASK 0x03u
#define STORE_NEEDS_REPLAY 0x08u
#define STORE_METADATA_SCANNED 0x10u
#define STORE_HAS_PAYLOAD 0x20u
#define STORE_HAS_DESCRIPTOR 0x40u
#define STORE_WRITABLE 0x80u
static uint8_t store_state;
#define STORE_SET_STEP(step) \
    (store_state = (store_state & (uint8_t)~STORE_STAGE_MASK) | (step))
OPENJ7_BIT g_eeprom_store_error;

#if defined(OPENJ7_TEST_DTC_MASK)
void EEPROMStore_Test_Set_Error(uint8_t error)
{
    g_eeprom_store_error = error != 0u ? 1u : 0u;
}
#endif

#if defined(__SDCC_STACK_AUTO)
static uint16_t eeprom_store_crc_step(uint16_t crc, uint8_t value) __naked
{
    (void)crc;
    (void)value;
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

uint16_t EEPROMStore_CRC16_XRAM(uint16_t address, uint16_t length)
{
    volatile OPENJ7_XDATA uint8_t *memory =
        (volatile OPENJ7_XDATA uint8_t *)address;
    uint16_t crc = 0xFFFFu;
    uint8_t chunk_count = 0u;

    while (length != 0u) {
        crc = eeprom_store_crc_step(crc, *memory);
        ++memory;
        --length;
        ++chunk_count;
        if (chunk_count == 32u) {
            HAL_Watchdog_Feed();
            chunk_count = 0u;
        }
    }
    return crc;
}

/* CRC страницы привязан к её номеру. Сумма CRC по 21 странице
 * позволяет обновить проверку всего снимка, прочитав одну старую страницу. */
static uint16_t store_crc(uint16_t crc, uint8_t count)
{
    uint8_t i;

    for (i = 0u; i < count; ++i) {
        crc = eeprom_store_crc_step(crc, store_io[i]);
    }
    return crc;
}

#define STORE_PAGE_CRC(page) store_crc((uint16_t)(0xFF00u | (page)), EEPROM24_PAGE_SIZE)
#define STORE_WRITE(page) (EEPROM24_Write_Full_Page(page) == EEPROM24_OK)
#define STORE_JOURNAL(revision) (STORE_JOURNAL_PAGE + ((revision) & 1u))

static void store_fill_page(uint8_t value)
{
    uint8_t i;

    for (i = 0u; i < EEPROM24_PAGE_SIZE; ++i) {
        store_io[i] = value;
    }
}

static void store_advance_page(void)
{
    ++store_cursor;
    if (store_cursor < STORE_LAMBDA_FIRST) {
        ++store_cursor;
    }
}

#define STORE_DESCRIPTOR_PAGE(revision) \
    (((revision) & 1u) != 0u ? STORE_DESCRIPTOR_SECOND : STORE_DESCRIPTOR_FIRST)

#if defined(__SDCC_STACK_AUTO)
static uint8_t store_read_descriptor(uint8_t page) __naked
{
    (void)page;
    /* Дескриптор выбирается только после проверки адреса, номера
     * редакции и остатка CRC, затем состояние копируется в RAM. */
    __asm
        mov _store_cursor,dpl
        lcall _EEPROM24_Read_Page
        mov r7,_store_cursor
        mov a,dpl
        jz 030$
        mov dpl,#0
        ret
    030$:
        mov dptr,#_EEPROM24_Page
        movx a,@dptr
        cjne a,#0x4F,038$
        inc dptr
        movx a,@dptr
        cjne a,#0x4A,038$
        inc dptr
        movx a,@dptr
        cjne a,#2,038$
        inc dptr
        movx a,@dptr
        mov r6,a
        anl a,#1
        inc a
        add a,acc
        xrl a,r7
        jnz 038$
        mov a,_store_state
        jnb acc.6,031$
        mov a,_store_revision
        inc a
        xrl a,r6
        jnz 038$
    031$:
        inc dptr
        movx a,@dptr
        cjne a,#0xFF,032$
        sjmp 034$
    032$:
        cjne a,#2,033$
        sjmp 038$
    033$:
        cjne a,#4,035$
        sjmp 038$
    035$:
        clr c
        subb a,#24
        jnc 038$
    034$:
        mov dptr,#0xFFFF
        mov a,#16
        push acc
        lcall _store_crc
        dec sp
        mov a,dpl
        orl a,dph
        jnz 038$
        mov dptr,#(_EEPROM24_Page + 3)
        movx a,@dptr
        mov _store_revision,a
        inc dptr
        movx a,@dptr
        mov _store_target,a
        inc dptr
        movx a,@dptr
        mov r4,a
        inc dptr
        movx a,@dptr
        mov r5,a
        inc dptr
        movx a,@dptr
        mov r6,a
        inc dptr
        movx a,@dptr
        mov r7,a
        mov dptr,#_store_checksum
        mov a,r4
        movx @dptr,a
        inc dptr
        mov a,r5
        movx @dptr,a
        mov dptr,#_store_page_crc
        mov a,r6
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        orl _store_state,#0x40
    038$:
        mov dpl,#1
        ret
    __endasm;
}

static uint8_t store_publish_descriptor(uint8_t target) __naked
{
    (void)target;
    __asm
        mov r7,dpl
        mov dptr,#_EEPROM24_Page
        mov a,#0x4F
        movx @dptr,a
        inc dptr
        mov a,#0x4A
        movx @dptr,a
        inc dptr
        mov a,#2
        movx @dptr,a
        inc dptr
        mov a,_store_revision
        inc a
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        mov dptr,#_store_checksum
        movx a,@dptr
        mov r4,a
        inc dptr
        movx a,@dptr
        mov r5,a
        mov dptr,#_store_page_crc
        movx a,@dptr
        mov r6,a
        inc dptr
        movx a,@dptr
        mov r7,a
        mov dptr,#(_EEPROM24_Page + 5)
        mov a,r4
        movx @dptr,a
        inc dptr
        mov a,r5
        movx @dptr,a
        inc dptr
        mov a,r6
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        inc dptr
        clr a
        mov r7,#5
    041$:
        movx @dptr,a
        inc dptr
        djnz r7,041$
        mov dptr,#0xFFFF
        mov a,#14
        push acc
        lcall _store_crc
        dec sp
        mov r7,dpl
        mov a,dph
        mov dptr,#(_EEPROM24_Page + 14)
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        mov a,_store_revision
        inc a
        anl a,#1
        inc a
        add a,acc
        mov dpl,a
        lcall _EEPROM24_Write_Full_Page
        mov a,dpl
        jnz 042$
        inc _store_revision
        orl _store_state,#0x40
        mov dpl,#1
        ret
    042$:
        mov dpl,#0
        ret
    __endasm;
}
#else
static uint8_t store_read_descriptor(uint8_t page)
{
    uint8_t target;

    if (EEPROM24_Read_Page(page) != EEPROM24_OK) {
        return 0u;
    }
    target = store_io[4];
    if (store_io[0] == STORE_MAGIC_0 && store_io[1] == STORE_MAGIC_1
            && store_io[2] == STORE_VERSION
            && STORE_DESCRIPTOR_PAGE(store_io[3]) == page
            && (target <= STORE_LAST_DATA_PAGE || target == STORE_CLEARED)
            && target != STORE_DESCRIPTOR_FIRST && target != STORE_DESCRIPTOR_SECOND
            && store_crc(0xFFFFu, EEPROM24_PAGE_SIZE) == 0u
            && (!(store_state & STORE_HAS_DESCRIPTOR) || (uint8_t)(store_revision + 1u) == store_io[3])) {
        store_revision = store_io[3];
        store_target = target;
        store_checksum = (uint16_t)store_io[5] | ((uint16_t)store_io[6] << 8);
        store_page_crc = (uint16_t)store_io[7] | ((uint16_t)store_io[8] << 8);
        store_state |= STORE_HAS_DESCRIPTOR;
    }
    return 1u;
}

static uint8_t store_publish_descriptor(uint8_t target)
{
    uint8_t i;
    uint8_t revision = store_revision + 1u;
    uint16_t crc;

    store_io[0] = STORE_MAGIC_0;
    store_io[1] = STORE_MAGIC_1;
    store_io[2] = STORE_VERSION;
    store_io[3] = revision;
    store_io[4] = target;
    store_io[5] = (uint8_t)store_checksum;
    store_io[6] = (uint8_t)(store_checksum >> 8);
    store_io[7] = (uint8_t)store_page_crc;
    store_io[8] = (uint8_t)(store_page_crc >> 8);
    for (i = 9u; i < 14u; ++i) {
        store_io[i] = 0u;
    }
    crc = store_crc(0xFFFFu, 14u);
    store_io[14] = (uint8_t)(crc >> 8);
    store_io[15] = (uint8_t)crc;
    if (!STORE_WRITE(STORE_DESCRIPTOR_PAGE(revision))) {
        return 0u;
    }
    store_revision = revision;
    store_state |= STORE_HAS_DESCRIPTOR;
    return 1u;
}

#endif

/* Разметка v1 всегда нулила страницы 2 и 4. При установке первого
 * дескриптора там они остаются нулями для проверки прежнего CRC. */
#if defined(__SDCC_STACK_AUTO)
static uint8_t store_legacy_status(void) __naked
{
    /* В ходе проверки v1 курсор и checksum ещё не опубликованы.
     * Между чтениями сохраняется только CRC из DPTR. */
    __asm
        mov dpl,#0
        lcall _EEPROM24_Read_Page
        mov a,dpl
        jz 009$
        mov dpl,#2
        ret
    009$:
        mov dptr,#_EEPROM24_Page
        movx a,@dptr
        cjne a,#0x4F,017$
        inc dptr
        movx a,@dptr
        cjne a,#0x4A,017$
        inc dptr
        movx a,@dptr
        cjne a,#1,017$
        inc dptr
        movx a,@dptr
        cjne a,#1,017$
        inc dptr
        movx a,@dptr
        mov r6,a
        clr a
        movx @dptr,a
        inc dptr
        movx a,@dptr
        mov r7,a
        clr a
        movx @dptr,a
        mov dptr,#_store_checksum
        mov a,r6
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        mov _store_cursor,#0
        mov dptr,#0xFFFF
    010$:
        mov a,#16
        push acc
        lcall _store_crc
        dec sp
        inc _store_cursor
        mov a,_store_cursor
        cjne a,#32,011$
        mov r6,dpl
        mov r7,dph
        mov dptr,#_store_checksum
        movx a,@dptr
        xrl a,r6
        jnz 016$
        inc dptr
        movx a,@dptr
        xrl a,r7
        jnz 016$
        mov dpl,#1
        ret
    011$:
        push dpl
        push dph
        lcall _HAL_Watchdog_Feed
        mov a,_store_cursor
        cjne a,#2,012$
        sjmp 013$
    012$:
        cjne a,#4,014$
    013$:
        mov dpl,#0
        lcall _store_fill_page
        sjmp 015$
    014$:
        mov dpl,a
        lcall _EEPROM24_Read_Page
        mov a,dpl
        jz 015$
        dec sp
        dec sp
        sjmp 018$
    015$:
        pop dph
        pop dpl
        sjmp 010$
    016$:
        mov dpl,#3
        ret
    017$:
        mov dpl,#0
        ret
    018$:
        mov dpl,#2
        ret
    __endasm;
}
#else
static uint8_t store_legacy_status(void)
{
    uint8_t page;
    uint16_t expected, crc;

    if (EEPROM24_Read_Page(0u) != EEPROM24_OK) {
        return 2u;
    }
    if (store_io[0] != STORE_MAGIC_0 || store_io[1] != STORE_MAGIC_1
            || store_io[2] != 1u || store_io[3] != 1u) {
        return 0u;
    }
    expected = (uint16_t)store_io[4] | ((uint16_t)store_io[5] << 8);
    store_io[4] = 0u;
    store_io[5] = 0u;
    crc = store_crc(0xFFFFu, EEPROM24_PAGE_SIZE);
    for (page = 1u; page < EEPROM24_CAPACITY / EEPROM24_PAGE_SIZE; ++page) {
        if (page == STORE_DESCRIPTOR_FIRST || page == STORE_DESCRIPTOR_SECOND) {
            store_fill_page(0u);
        } else if (EEPROM24_Read_Page(page) != EEPROM24_OK) {
            return 2u;
        }
        crc = store_crc(crc, EEPROM24_PAGE_SIZE);
        HAL_Watchdog_Feed();
    }
    return crc == expected ? 1u : 3u;
}

#endif

static void store_build_dtc(void)
{
    uint8_t i, slot, mask, byte, status;

    for (i = 0u; i < sizeof(store_dtc); ++i) {
        store_dtc[i] = 0u;
    }
    /* Диагностика всегда обновляет g_dtc_list в порядке своего реестра. */
    mask = 1u;
    byte = 0u;
    for (slot = 0u; slot < OPENJ7_DTC_CAPACITY; ++slot) {
        status = g_dtc_list[slot].status;
        if (status == OPENJ7_DTC_STATUS_ACTIVE) {
            store_dtc[byte] |= mask;
        }
        if (status == OPENJ7_DTC_STATUS_ACTIVE || status == OPENJ7_DTC_STATUS_STORED) {
            store_dtc[EEPROM24_PAGE_SIZE + byte] |= mask;
        }
        mask <<= 1;
        if (mask == 0u) {
            mask = 1u;
            ++byte;
        }
    }
}

static void store_load_dtc(void)
{
    uint8_t slot, a = 0u, b = 0u, status;

    for (slot = 0u; slot < OPENJ7_DTC_CAPACITY; ++slot) {
        if ((slot & 7u) == 0u) {
            a = store_dtc[slot >> 3];
            b = store_dtc[EEPROM24_PAGE_SIZE + (slot >> 3)];
        }
        status = (a & 1u) != 0u ? OPENJ7_DTC_STATUS_ACTIVE
            : (b & 1u) != 0u ? OPENJ7_DTC_STATUS_STORED : OPENJ7_DTC_STATUS_INACTIVE;
        Diagnostics_Restore_Saved_DTC(slot, status);
        a >>= 1;
        b >>= 1;
    }
}

static OPENJ7_XDATA uint8_t *store_page_data(uint8_t page)
{
    if (page < STORE_LAMBDA_FIRST) {
        return store_dtc + ((page & 2u) << 3);
    }
    if (page < STORE_KNOCK_FIRST) {
        return (OPENJ7_XDATA uint8_t *)g_lambda_learning_table
            + (uint8_t)((page - STORE_LAMBDA_FIRST) << 4);
    }
    return g_knock_learning_table + (uint8_t)((page - STORE_KNOCK_FIRST) << 4);
}

/* SDCC должен видеть полный ABI вызова: перенос данных использует R0–R7. */
static uint8_t store_transfer_payload(uint8_t to_ram);

static uint8_t store_read_journal(void)
{
    return EEPROM24_Read_Page(STORE_JOURNAL(store_revision)) == EEPROM24_OK
        && STORE_PAGE_CRC(store_target) == store_page_crc;
}

static uint8_t store_load_pages(void)
{
    store_read_checksum = 0u;
    for (store_cursor = STORE_DTC_ACTIVE_PAGE; store_cursor <= STORE_LAST_DATA_PAGE;
            store_advance_page()) {
        uint16_t crc;
        if (EEPROM24_Read_Page(store_cursor) != EEPROM24_OK) {
            return 0u;
        }
        crc = STORE_PAGE_CRC(store_cursor);
        if (store_cursor == store_target && crc != store_page_crc) {
            if (!store_read_journal()) {
                return 0u;
            }
            crc = store_page_crc;
            store_state |= STORE_NEEDS_REPLAY;
        }
        store_read_checksum += crc;
        (void)store_transfer_payload(1u);
        HAL_Watchdog_Feed();
    }

    /* Проверяем весь снимок до replay. Повреждение вне текущей страницы
     * не превращается в валидные данные при перезагрузке. */
    if ((store_state & STORE_HAS_DESCRIPTOR) && store_read_checksum != store_checksum) {
        return 0u;
    }
    if ((store_state & STORE_NEEDS_REPLAY)
            && (!store_read_journal() || !STORE_WRITE(store_target))) {
        return 0u;
    }
    store_checksum = store_read_checksum;
    store_load_dtc();
    return 1u;
}

static void store_clear_dirty(void)
{
    g_dtc_eeprom_dirty = 0u;
    g_lambda_learning_dirty = 0u;
    Knock_Clear_Learning_Dirty();
}

uint8_t EEPROMStore_Load_All(void)
{
    uint8_t legacy;

    Diagnostics_Clear_All_DTCs();
    store_cursor = 0u;
    store_state = 0u;
    store_revision = 0xFFu;
    store_target = 0u;
    g_eeprom_store_error = 1u;

    if (!store_read_descriptor(STORE_DESCRIPTOR_FIRST)
            || !store_read_descriptor(STORE_DESCRIPTOR_SECOND)) {
        goto defaults;
    }

    store_state |= STORE_METADATA_SCANNED;
    if ((store_state & STORE_HAS_DESCRIPTOR)) {
        if (store_target == STORE_CLEARED) {
            store_state |= STORE_WRITABLE;
            g_eeprom_store_error = 0u;
            goto defaults;
        }
    } else {
        legacy = store_legacy_status();
        if (legacy != 1u) {
            if (legacy != 2u) {
                store_state |= STORE_WRITABLE;
            }
            g_eeprom_store_error = legacy != 0u;
            goto defaults;
        }
    }

    if (store_load_pages() == 0u) {
        goto defaults;
    }

    store_cursor = 0u;
    store_state |= STORE_HAS_PAYLOAD | STORE_WRITABLE;
    g_eeprom_store_error = 0u;
    store_clear_dirty();
    return 1u;

defaults:
    store_cursor = 0u;
    Lambda_Reset_Learning();
    Knock_Reset_Learning();
    store_clear_dirty();
    return 0u;
}

uint8_t EEPROMStore_Is_Busy(void)
{
    return store_cursor != 0u;
}

uint8_t EEPROMStore_Begin_Commit(void)
{
    if (!(store_state & STORE_WRITABLE)) {
        return 0u;
    }
    if (store_cursor == 0u) {
        store_build_dtc();
        store_clear_dirty();
        store_cursor = STORE_DTC_ACTIVE_PAGE;
        STORE_SET_STEP(STORE_PREPARE);
        if (!(store_state & STORE_HAS_PAYLOAD)) {
            store_checksum = 0u;
        }
    }
    return 1u;
}

static uint8_t store_failed(void);

static uint8_t store_prepare_page(void)
{
    uint16_t old_crc = 0u;

    if ((store_state & STORE_HAS_PAYLOAD)) {
        if (EEPROM24_Read_Page(store_cursor) != EEPROM24_OK) {
            return store_failed();
        }
        old_crc = STORE_PAGE_CRC(store_cursor);
    }
    if (store_transfer_payload(0u) == 0u && (store_state & STORE_HAS_PAYLOAD)) {
        store_advance_page();
    } else {
        store_target = store_cursor;
        store_page_crc = STORE_PAGE_CRC(store_cursor);
        store_checksum += store_page_crc - old_crc;
        store_state |= (store_state & STORE_HAS_PAYLOAD)
            ? STORE_WRITE_JOURNAL : STORE_WRITE_HOME;
    }
    return 1u;
}


static uint8_t store_failed(void)
{
    /* Повторяем тот же шаг с тем же содержимым. После неясного ACK
     * нельзя переиспользовать журнал для другой страницы. */
    g_eeprom_store_error = 1u;
    g_dtc_eeprom_dirty = 1u;
    return 0u;
}

uint8_t EEPROMStore_Service(void)
{
    if (store_cursor == 0u) {
        return 1u;
    }
    g_eeprom_store_error = 0u;
    if (store_cursor > STORE_LAST_DATA_PAGE) {
        if (!(store_state & STORE_HAS_PAYLOAD) && !store_publish_descriptor(0u)) {
            return store_failed();
        }
        store_state |= STORE_HAS_PAYLOAD;
        store_cursor = 0u;
    } else if ((store_state & STORE_STAGE_MASK) == STORE_WRITE_HOME) {
        if (((store_state & STORE_HAS_PAYLOAD) && !store_read_journal()) || !STORE_WRITE(store_cursor)) {
            return store_failed();
        }
        STORE_SET_STEP(STORE_PREPARE);
        store_advance_page();
    } else if ((store_state & STORE_STAGE_MASK) == STORE_WRITE_DESCRIPTOR) {
        if (!store_publish_descriptor(store_cursor)) {
            return store_failed();
        }
        ++store_state;
    } else if ((store_state & STORE_STAGE_MASK) == STORE_WRITE_JOURNAL) {
        if (!STORE_WRITE(STORE_JOURNAL(store_revision + 1u))) {
            return store_failed();
        }
        ++store_state;
    } else if ((store_state & STORE_HAS_PAYLOAD) && !(store_state & STORE_HAS_DESCRIPTOR)) {
        if (!store_publish_descriptor(0u)) {
            return store_failed();
        }
    } else {
        return store_prepare_page();
    }
    return 1u;
}

uint8_t EEPROMStore_Commit_All(void)
{
    if (!EEPROMStore_Begin_Commit()) {
        return 0u;
    }
    do {
        if (!EEPROMStore_Service()) {
            return 0u;
        }
        HAL_Watchdog_Feed();
    } while (store_cursor != 0u);
    return 1u;
}

static OPENJ7_BIT store_needs_commit(void)
{
    return g_dtc_eeprom_dirty || g_lambda_learning_dirty || g_knock_learning_dirty;
}

void EEPROMStore_Request_If_Dirty(void)
{
    if (store_needs_commit()) {
        (void)EEPROMStore_Begin_Commit();
    }
}

uint8_t EEPROMStore_Commit_If_Dirty(void)
{
    if (store_cursor != 0u && !EEPROMStore_Commit_All()) {
        return 0u;
    }
    if (!store_needs_commit()) {
        return 1u;
    }
    return EEPROMStore_Commit_All();
}

uint8_t EEPROMStore_Clear_Adaptations(void)
{
    uint8_t page;

    if (!(store_state & STORE_METADATA_SCANNED)
            || (store_cursor != 0u && !EEPROMStore_Commit_All())
            || !store_publish_descriptor(STORE_CLEARED)) {
        return store_failed();
    }
    store_state = (store_state & (uint8_t)~STORE_HAS_PAYLOAD) | STORE_WRITABLE;
    store_fill_page(0xFFu);
    for (page = STORE_LAMBDA_FIRST; page < EEPROM24_CAPACITY / EEPROM24_PAGE_SIZE; ++page) {
        if (!STORE_WRITE(page)) {
            return store_failed();
        }
        HAL_Watchdog_Feed();
    }
    g_eeprom_store_error = 0u;
    return 1u;
}

#if defined(__SDCC_STACK_AUTO)
static uint8_t store_transfer_payload(uint8_t to_ram) __naked
{
    (void)to_ram;
    /* Два указателя XDATA. При загрузке насыщаем только RAM-копию
     * ячеек ДК после проверки CRC исходных байтов. */
    __asm
        push dpl
        mov dpl,_store_cursor
        lcall _store_page_data
        pop acc
        mov r0,dpl
        mov r1,dph
        mov r2,#<_EEPROM24_Page
        mov r3,#>_EEPROM24_Page
        mov r6,#0
        jz 022$
        mov a,r0
        xch a,r2
        mov r0,a
        mov a,r1
        xch a,r3
        mov r1,a
        mov a,_store_cursor
        clr c
        subb a,#5
        jc 022$
        subb a,#16
        jnc 022$
        inc r6
    022$:
        mov r7,#16
        mov r4,#0
    023$:
        mov dpl,r0
        mov dph,r1
        movx a,@dptr
        inc dptr
        mov r0,dpl
        mov r1,dph
        mov b,a
        mov a,r6
        jz 026$
        mov a,b
        add a,#128
        clr c
        subb a,#28
        jnc 024$
        mov b,#156
        sjmp 026$
    024$:
        clr c
        subb a,#201
        jc 026$
        mov b,#100
    026$:
        mov dpl,r2
        mov dph,r3
        movx a,@dptr
        xrl a,b
        orl a,r4
        mov r4,a
        mov a,b
        movx @dptr,a
        inc dptr
        mov r2,dpl
        mov r3,dph
        djnz r7,023$
        mov dpl,r4
        ret
    __endasm;
}
#else
static uint8_t store_transfer_payload(uint8_t to_ram)
{
    uint8_t i;
    uint8_t difference = 0u;
    OPENJ7_XDATA uint8_t *data = store_page_data(store_cursor);

    for (i = 0u; i < EEPROM24_PAGE_SIZE; ++i) {
        if (to_ram != 0u) {
            uint8_t value = store_io[i];

            if (store_cursor >= STORE_LAMBDA_FIRST && store_cursor < STORE_KNOCK_FIRST) {
                if ((int8_t)value > LAMBDA_CORRECTION_LIMIT) {
                    value = LAMBDA_CORRECTION_LIMIT;
                } else if ((int8_t)value < -LAMBDA_CORRECTION_LIMIT) {
                    value = (uint8_t)-LAMBDA_CORRECTION_LIMIT;
                }
            }
            data[i] = value;
        } else {
            difference |= store_io[i] ^ data[i];
            store_io[i] = data[i];
        }
    }
    return difference;
}
#endif
