#include "olt.h"
#include "xram_layout.h"
#include "calibration_data.h"
#include "diagnostics.h"
#include "eeprom_store.h"
#include "fuel.h"
#include "ignition.h"
#include "lambda.h"
#include "sensors.h"
#include "hal.h"
#include "xram_bootloader.h"

#define OLT_FRAME_HEADER_LENGTH 3u
#define OLT_FRAME_LONG_HEADER_LENGTH 4u
#define OLT_FRAME_MAX_PAYLOAD 255u
#define OLT_FRAME_MAX_LENGTH OPENJ7_XRAM_OLT_RX_SIZE
#define OLT_TX_QUEUE_CAPACITY OPENJ7_XRAM_OLT_TX_SIZE
#define OLT_UART_RX_CAPACITY 64u
#define OLT_UART_RX_MASK (OLT_UART_RX_CAPACITY - 1u)
#define OLT_RX_BATCH_SIZE 64u
#define OLT_HSP_SESSION_TIMEOUT_TICKS 100u
#define OLT_RAM_READ_MAX_COUNT 254u
#define OLT_RAM_WRITE_MAX_COUNT 96u
#define OLT_FRAME_KIND_MASK 0xC0u
#define OLT_SHORT_FRAME_KIND 0x80u
#define OLT_S0CON_RI_MASK 0x01u
#define OLT_S0CON_TI_MASK 0x02u
#define OLT_S0CON_REN_MASK 0x10u

#if defined(__SDCC)
__sfr __at (0x87) OLT_PCON;
__sfr __at (0x98) OLT_S0CON;
__sfr __at (0x99) OLT_S0BUF;
__sbit __at (0xAC) OLT_ES0;
__sfr __at (0xAA) OLT_S0RELL;
__sfr __at (0xBA) OLT_S0RELH;
__sfr __at (0xB4) OLT_PRSC;
__sfr __at (0xD8) OLT_ADCON0;
#elif defined(__C51__)
sfr OLT_PCON = 0x87;
sfr OLT_S0CON = 0x98;
sfr OLT_S0BUF = 0x99;
sbit OLT_ES0 = 0xAC;
sfr OLT_S0RELL = 0xAA;
sfr OLT_S0RELH = 0xBA;
sfr OLT_PRSC = 0xB4;
sfr OLT_ADCON0 = 0xD8;
#endif

#if defined(__SDCC)
/* Содержимое очередей переживает подготовку и приём образа по 0xF400. */
static __xdata __at (OPENJ7_XRAM_OLT_RX_START) uint8_t olt_rx_frame[OLT_FRAME_MAX_LENGTH];
static __xdata __at (OPENJ7_XRAM_OLT_TX_START) uint8_t olt_tx_queue[OLT_TX_QUEUE_CAPACITY];
#else
static OPENJ7_XDATA uint8_t olt_rx_frame[OLT_FRAME_MAX_LENGTH];
static OPENJ7_XDATA uint8_t olt_tx_queue[OLT_TX_QUEUE_CAPACITY];
#endif
/* UART ISR только складывает байты; разбор кадра остаётся за главным циклом. */
static OPENJ7_XDATA volatile uint8_t olt_uart_rx_queue[OLT_UART_RX_CAPACITY];
static volatile uint8_t olt_uart_rx_head;
static volatile uint8_t olt_uart_rx_tail;
static OPENJ7_XDATA volatile uint8_t olt_uart_rx_overflow;
/* Состояние парсера вынесено в XDATA, чтобы сохранить внутренний стек C509. */
static uint16_t olt_rx_count;
static OPENJ7_XDATA uint16_t olt_rx_expected;
static OPENJ7_BIT olt_rx_ready;
static OPENJ7_XDATA uint8_t olt_rx_timeout_ticks;
/* Содержимое и индексы очереди остаются в XRAM, сохраняя внутренний
 * стек. Чтение и публикация 16-битных индексов защищены ES0. */
static OPENJ7_XDATA volatile uint16_t olt_tx_head;
static OPENJ7_XDATA volatile uint16_t olt_tx_tail;
static volatile uint8_t olt_tx_in_flight;
/* Стенд читает локальный статус через getter. Ответы протокола
 * формируются отдельно и не зависят от этой переменной. */
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG) || defined(OPENJ7_TEST_EEPROM_OLT_PATH)
static uint8_t olt_last_status;
#define OLT_SET_STATUS(value) (olt_last_status = (value))
#define OLT_QUEUE_STATUS(result, ok, error) OLT_SET_STATUS((result) ? (ok) : (error))
static OPENJ7_XDATA uint16_t olt_valid_frame_count;
static OPENJ7_XDATA uint16_t olt_invalid_frame_count;
#define OLT_COUNT_VALID() (++olt_valid_frame_count)
#define OLT_COUNT_INVALID() (++olt_invalid_frame_count)
#else
#define OLT_SET_STATUS(value) ((void)(value))
#define OLT_QUEUE_STATUS(result, ok, error) ((void)(result))
/* Счётчики не имеют production-reader и не входят в протокол. */
#define OLT_COUNT_VALID() ((void)0)
#define OLT_COUNT_INVALID() ((void)0)
#endif
static OPENJ7_XDATA uint8_t olt_last_service;
static uint8_t olt_current_frame_length;
static OPENJ7_XDATA uint16_t olt_handler_value;
static OPENJ7_XDATA uint8_t olt_handler_count;
static uint8_t olt_handler_index;
static OPENJ7_XDATA uint8_t olt_handler_capture_id;
static volatile OPENJ7_BIT olt_hsp_enabled;
static OPENJ7_XDATA uint8_t olt_hsp_rx_escape;
static OPENJ7_XDATA volatile uint8_t olt_hsp_snapshot_ready;
static volatile uint8_t olt_hsp_timeout_ticks;
static OPENJ7_XDATA volatile uint8_t olt_hsp_interval_count;
static OPENJ7_XDATA uint8_t olt_hsp_period;
static OPENJ7_XDATA volatile uint16_t olt_hsp_previous_capture;
static OPENJ7_XDATA volatile uint16_t olt_hsp_interval_sum;
static volatile OPENJ7_BIT olt_hsp_capture_initialized;
static OPENJ7_XDATA volatile uint8_t olt_hsp_snapshot[9];
static OPENJ7_XDATA uint8_t olt_hsp_ignition_correction;
static OPENJ7_XDATA uint8_t olt_extended_response[8];
OPENJ7_BIT volatile g_olt_ram_mode;
OPENJ7_XDATA volatile uint8_t g_olt_capture_mode;
/* Парсер вызывается только из главного цикла; указатель вынесен из стека. */
static volatile OPENJ7_XDATA uint8_t * OPENJ7_XDATA olt_write_memory;

static void olt_hsp_reset_session(uint8_t enable)
{
    olt_hsp_enabled = 0u;
    olt_hsp_rx_escape = 0u;
    olt_hsp_snapshot_ready = 0u;
    olt_hsp_timeout_ticks = enable != 0u
        ? OLT_HSP_SESSION_TIMEOUT_TICKS : 0u;
    olt_hsp_interval_count = 0u;
    olt_hsp_previous_capture = 0u;
    olt_hsp_interval_sum = 0u;
    olt_hsp_capture_initialized = 0u;
    olt_hsp_ignition_correction = 0u;
    olt_hsp_enabled = enable != 0u ? 1u : 0u;
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
/* Фиксированные кадры в XDATA не требуют длинных стековых инициализаций. */
static OPENJ7_XDATA uint8_t olt_smoke_valid_frame[8] = {
    0x84u, 0x10u, 0xF1u, 0x30u, 0x0Fu, 0x06u, 0x01u, 0xCBu
};
static OPENJ7_XDATA uint8_t olt_smoke_write_frame[11] = {
    0x80u, 0x10u, 0xF1u, 0x06u, OLT_SERVICE_RAM_WRITE,
    0x00u, 0xFEu, 0x00u, 0x01u, 0xA5u, 0x00u
};
static OPENJ7_XDATA uint8_t olt_smoke_boot_write_frame[26] = {
    0x80u, 0x10u, 0xF1u, 0x15u, OLT_SERVICE_RAM_WRITE,
    0x00u, 0xF4u, 0x00u, 0x10u,
    0x02u, 0xFEu, 0x00u, 0x00u, 0x00u, 0x00u, 0x00u,
    0x00u, 0x00u, 0x00u, 0x00u, 0x00u, 0x00u, 0x00u, 0x00u,
    0x00u, 0x00u
};
static OPENJ7_XDATA uint8_t olt_smoke_boot_command_frame[7] = {
    0x83u, 0x10u, 0xF1u, OLT_SERVICE_RAM_MODE, 0x71u, 0xFFu, 0x00u
};
static OPENJ7_XDATA uint8_t olt_smoke_read_frame[9] = {
    0x85u, 0x10u, 0xF1u, OLT_SERVICE_RAM_READ,
    0x00u, 0xFEu, 0x00u, 0x01u, 0x00u
};
/* Стендовый ответ хранится в XDATA, чтобы не уменьшать запас стека МК. */
static OPENJ7_XDATA uint8_t olt_smoke_response_byte;
static OPENJ7_XDATA uint8_t olt_smoke_bench_channel;
static OPENJ7_XDATA uint16_t olt_smoke_bench_value;
static OPENJ7_XDATA uint8_t olt_smoke_bench_expected_status;
static OPENJ7_XDATA uint8_t olt_smoke_index;
static OPENJ7_XDATA uint8_t olt_smoke_checksum;
#endif

static uint8_t olt_xdata_range_fits(uint16_t address, uint8_t count)
{
    /* Проверяем последний адрес, не вводя 32-битную арифметику. */
    return count != 0u
        && (uint16_t)(count - 1u) <= (uint16_t)(0xFFFFu - address)
        ? 1u : 0u;
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
static uint8_t olt_ram_write_range_fits(uint16_t address, uint8_t count)
{
    uint16_t end_address = (uint16_t)(address + count);

    if (count == 0u || end_address < address) {
        return 0u;
    }
    return address >= OPENJ7_XRAM_STAGING_START
        && end_address <= OPENJ7_XRAM_STAGING_END
        ? 1u : 0u;
}
#endif

#if !defined(OPENJ7_XRAM_BOOTLOADER) && defined(__SDCC)
static void olt_jump_to_external_driver(void) __naked
{
    __asm
        clr  0xAF
        anl  0xD0,#0xE7
        mov  0x81,#0x54
        mov  0x86,#0x80
        setb 0xAE
        setb 0xBE
        anl  0xB2,#0xFB
        orl  0xB2,#0x81
        orl  0xB2,#0x40
        ljmp 0xF400
    __endasm;
}
#endif

uint8_t OLT_XRAM_Image_CRC_Valid(void)
{
    volatile OPENJ7_XDATA uint8_t *image =
        (volatile OPENJ7_XDATA uint8_t *)OPENJ7_XRAM_BOOT_START;
    uint16_t crc;

    crc = EEPROMStore_CRC16_XRAM(OPENJ7_XRAM_BOOT_START,
        OPENJ7_XRAM_BOOT_SIZE - OPENJ7_XRAM_BOOT_CRC_SIZE);

    return image[OPENJ7_XRAM_BOOT_SIZE - OPENJ7_XRAM_BOOT_CRC_SIZE]
            == (uint8_t)(crc >> 8)
        && image[OPENJ7_XRAM_BOOT_SIZE - 1u] == (uint8_t)crc
        ? 1u : 0u;
}

static OPENJ7_BIT olt_tx_queue_empty(void)
{
    uint8_t previous_es0 = OLT_ES0;
    uint8_t empty;

    OLT_ES0 = 0u;
    empty = olt_tx_head == olt_tx_tail ? 1u : 0u;
    if (previous_es0 != 0u) {
        OLT_ES0 = 1u;
    }
    return empty;
}

static void olt_tx_commit(void)
{
    uint16_t tail = (uint16_t)(olt_tx_tail + 1u);

    if (tail == OLT_TX_QUEUE_CAPACITY) {
        tail = 0u;
    }
    olt_tx_tail = tail;
}

/* ISR и drain используют один переход: TI подтверждает прежний байт,
 * затем очередь выдаёт следующий. В foreground ES0 запрещён. */
static OPENJ7_BIT olt_tx_advance(void)
{
    OLT_S0CON &= (uint8_t)~OLT_S0CON_TI_MASK;
    if (olt_tx_in_flight != 0u) {
        olt_tx_commit();
        olt_tx_in_flight = 0u;
    }
    if (olt_tx_tail == olt_tx_head) {
        return 0u;
    }
    OLT_S0BUF = olt_tx_queue[olt_tx_tail];
    olt_tx_in_flight = 1u;
    return 1u;
}

static void olt_uart_rx_enqueue(uint8_t byte)
{
    uint8_t head = olt_uart_rx_head;
    uint8_t next = (uint8_t)((head + 1u) & OLT_UART_RX_MASK);

    if (next == olt_uart_rx_tail) {
        olt_uart_rx_overflow = 1u;
        return;
    }
    olt_uart_rx_queue[head] = byte;
    olt_uart_rx_head = next;
}

static void olt_parse_hsp_byte(uint8_t received)
{
    olt_hsp_timeout_ticks = OLT_HSP_SESSION_TIMEOUT_TICKS;
    if (olt_hsp_rx_escape != 0u) {
        olt_hsp_rx_escape = 0u;
        if (received == 0x88u) {
            olt_hsp_reset_session(0u);
        } else {
            /* HSP_RI0_TI0: байт после EE становится F88F. */
            olt_hsp_ignition_correction = received;
        }
    } else if (received == 0xEEu) {
        olt_hsp_rx_escape = 1u;
    }
}

static void olt_flush_hsp_snapshot(void)
{
    uint8_t index;

    if (olt_hsp_snapshot_ready == 0u || olt_tx_queue_empty() == 0u) {
        return;
    }
    for (index = 0u; index < sizeof(olt_hsp_snapshot); ++index) {
        if (OLT_Tx_Queue_Byte(olt_hsp_snapshot[index]) == 0u) {
            return;
        }
    }
    olt_hsp_snapshot_ready = 0u;
}

#if defined(__SDCC)
void OLT_UART0_ISR(void) __interrupt (4)
{
    uint8_t control = OLT_S0CON;

    if ((control & OLT_S0CON_RI_MASK) != 0u) {
        uint8_t received = OLT_S0BUF;

        OLT_S0CON &= (uint8_t)~OLT_S0CON_RI_MASK;
        olt_uart_rx_enqueue(received);
    }
    if ((control & OLT_S0CON_TI_MASK) != 0u) {
        (void)olt_tx_advance();
    }
}
#elif defined(__C51__)
void OLT_UART0_ISR(void) interrupt 4
{
    uint8_t control = OLT_S0CON;

    if ((control & OLT_S0CON_RI_MASK) != 0u) {
        uint8_t received = OLT_S0BUF;

        OLT_S0CON &= (uint8_t)~OLT_S0CON_RI_MASK;
        olt_uart_rx_enqueue(received);
    }
    if ((control & OLT_S0CON_TI_MASK) != 0u) {
        (void)olt_tx_advance();
    }
}
#endif

static OPENJ7_BIT olt_queue_boot_reply(uint8_t capture_id,
    uint8_t success, uint8_t error)
{
    static OPENJ7_CODE_CONST const uint8_t ready_prefix[12] = {
        0x80u, 0x10u, 0xF1u, 0x08u, 0x70u, 0x71u, 0u,
        OLT_STATUS_BOOTLOADER_READY, 0xF4u, 0x00u,
        OPENJ7_XRAM_BOOT_SIZE >> 8, OPENJ7_XRAM_BOOT_SIZE & 0xFFu
    };
    static OPENJ7_CODE_CONST const uint8_t error_prefix[8] = {
        0x85u, 0xF1u, 0x10u, 0x7Fu, OLT_SERVICE_RAM_MODE, 0x71u, 0u, 0u
    };
    const OPENJ7_CODE_CONST uint8_t *prefix;
    uint8_t length;
    uint8_t index;
    uint8_t value;
    uint8_t checksum = 0u;

    if (olt_tx_queue_empty() == 0u) {
        return 0u;
    }

    if (success != 0u) {
        prefix = ready_prefix;
        length = sizeof(ready_prefix);
    } else {
        prefix = error_prefix;
        length = sizeof(error_prefix);
    }
    /* Одинаковый цикл сохраняет побайтный wire-format обоих ответов. */
    for (index = 0u; index < length; ++index) {
        value = index == 6u ? capture_id
            : index == 7u && success == 0u ? error : prefix[index];
        checksum = (uint8_t)(checksum + value);
        if (OLT_Tx_Queue_Byte(value) == 0u) {
            return 0u;
        }
    }
    return OLT_Tx_Queue_Byte(checksum);
}

#if defined(__SDCC) || defined(__C51__)
static OPENJ7_BIT olt_flush_tx_before_jump(void)
{
    uint16_t wait;
    uint8_t previous_es0 = OLT_ES0;

    /* На время drain serial ISR не должен менять tail или TI. */
    OLT_ES0 = 0u;
    for (;;) {
        wait = 0u;
        while ((OLT_S0CON & OLT_S0CON_TI_MASK) == 0u) {
            ++wait;
            if (wait == 0u) {
                if (previous_es0 != 0u) {
                    OLT_ES0 = 1u;
                }
                return 0u;
            }
        }
        if (olt_tx_advance() == 0u) {
            break;
        }
    }

    if (previous_es0 != 0u) {
        OLT_ES0 = 1u;
    }
    return 1u;
}
#endif

static void olt_queue_bootloader_failure(uint8_t status)
{
    OLT_SET_STATUS(status);
    (void)olt_queue_boot_reply(olt_handler_capture_id, 0u, status);
}

static void olt_handle_bootloader_transition(void)
{
    if (g_olt_ram_mode == 0u) {
        olt_queue_bootloader_failure(OLT_STATUS_BOOTLOADER_REJECTED);
        return;
    }

#if !defined(OPENJ7_XRAM_BOOTLOADER) \
    && !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_BENCH) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    if (OLT_XRAM_Image_CRC_Valid() == 0u) {
        olt_queue_bootloader_failure(OLT_STATUS_BOOTLOADER_REJECTED);
        return;
    }
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    /* Стенд проверяет маршрут и ответ; физическую EEPROM не трогаем. */
    if (olt_queue_boot_reply(olt_handler_capture_id, 1u, 0u) == 0u) {
        OLT_SET_STATUS(OLT_STATUS_TX_QUEUE_FULL);
        return;
    }
    OLT_SET_STATUS(OLT_STATUS_BOOTLOADER_READY);
#else
    HAL_Quiesce_Engine_For_Service();
    if (olt_handler_capture_id == 0xFFu) {
        if (!EEPROMStore_Commit_If_Dirty()) {
            olt_queue_bootloader_failure(OLT_STATUS_BOOTLOADER_SAVE_FAILED);
            return;
        }
    } else {
        if (EEPROMStore_Clear_Adaptations() == 0u) {
            olt_queue_bootloader_failure(OLT_STATUS_BOOTLOADER_CLEAR_FAILED);
            return;
        }
    }

    if (olt_queue_boot_reply(olt_handler_capture_id, 1u, 0u) == 0u) {
        OLT_SET_STATUS(OLT_STATUS_TX_QUEUE_FULL);
        return;
    }
    if (olt_flush_tx_before_jump() == 0u) {
        OLT_SET_STATUS(OLT_STATUS_BOOTLOADER_TX_TIMEOUT);
        return;
    }
    OLT_SET_STATUS(OLT_STATUS_BOOTLOADER_READY);
#if defined(OPENJ7_XRAM_BOOTLOADER)
    XramBootloader_Arm();
#elif defined(__SDCC)
    HAL_Prepare_XRAM_Boot_Handoff();
    HAL_Watchdog_Feed();
    olt_jump_to_external_driver();
#endif
#endif
}

static OPENJ7_BIT olt_queue_ram_read_response(uint16_t address,
    uint8_t count)
{
    volatile OPENJ7_XDATA uint8_t *memory;
    uint8_t checksum;
    uint8_t index;
    uint8_t response_length;

    if (olt_tx_queue_empty() == 0u) {
        return 0u;
    }

    response_length = (uint8_t)(count + 1u);
    checksum = (uint8_t)(0x80u + 0xF1u + 0x10u + response_length
        + OLT_SERVICE_RAM_READ + 0x40u);
    {
        static OPENJ7_CODE_CONST const uint8_t prefix[5] = {
            0x80u, 0xF1u, 0x10u, 0u, OLT_SERVICE_RAM_READ + 0x40u
        };
        for (index = 0u; index < sizeof(prefix); ++index) {
            if (!OLT_Tx_Queue_Byte(index == 3u ? response_length : prefix[index])) {
                return 0u;
            }
        }
    }

    memory = (volatile OPENJ7_XDATA uint8_t *)address;
    for (index = 0u; index < count; ++index) {
        uint8_t value = memory[index];

        checksum = (uint8_t)(checksum + value);
        if (OLT_Tx_Queue_Byte(value) == 0u) {
            return 0u;
        }
    }
    return OLT_Tx_Queue_Byte(checksum);
}

static OPENJ7_BIT olt_queue_bench_response(uint8_t sequence, uint8_t status)
{
    uint8_t checksum = (uint8_t)(0x85u + 0xF1u + 0x10u + 0x70u
        + OLT_SERVICE_RAM_MODE + OLT_SERVICE_SOFTWARE_BENCH
        + sequence + status);

    if (olt_tx_queue_empty() == 0u) {
        return 0u;
    }
    {
        static OPENJ7_CODE_CONST const uint8_t prefix[6] = {
            0x85u, 0xF1u, 0x10u, 0x70u, OLT_SERVICE_RAM_MODE,
            OLT_SERVICE_SOFTWARE_BENCH
        };
        uint8_t index;
        for (index = 0u; index < sizeof(prefix); ++index) {
            if (!OLT_Tx_Queue_Byte(prefix[index])) {
                return 0u;
            }
        }
    }
    return OLT_Tx_Queue_Byte(sequence)
        && OLT_Tx_Queue_Byte(status)
        && OLT_Tx_Queue_Byte(checksum);
}

static void olt_handle_software_bench_request(void)
{
    uint8_t channel;
    uint16_t value;
    uint8_t response_status;

    if (olt_current_frame_length != 10u
        || olt_rx_frame[0] != 0x86u
        || olt_rx_frame[1] != 0x10u
        || olt_rx_frame[2] != 0xF1u
        || olt_rx_frame[3] != OLT_SERVICE_RAM_MODE
        || olt_rx_frame[4] != OLT_SERVICE_SOFTWARE_BENCH) {
        OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
        return;
    }

    channel = olt_rx_frame[6];
    value = (uint16_t)(((uint16_t)olt_rx_frame[7] << 8)
        | olt_rx_frame[8]);
    if (g_olt_ram_mode == 0u) {
        response_status = OLT_STATUS_BENCH_SESSION_REQUIRED;
    } else if (channel > OPENJ7_BENCH_INPUT_COOLANT) {
        response_status = OLT_STATUS_BENCH_BAD_CHANNEL;
    } else if (channel != OPENJ7_BENCH_INPUT_RPM
        && olt_rx_frame[7] != 0u) {
        response_status = OLT_STATUS_BENCH_BAD_VALUE;
    } else {
#if defined(OPENJ7_SOFTWARE_BENCH)
        response_status = Sensors_Bench_Set_Input(channel, value) != 0u
            ? OLT_STATUS_BENCH_ACCEPTED : OLT_STATUS_BENCH_BAD_VALUE;
#else
        response_status = OLT_STATUS_BENCH_NOT_ENABLED;
#endif
    }

    if (olt_tx_queue_empty() == 0u) {
        OLT_SET_STATUS(OLT_STATUS_TX_BUSY);
    } else {
        OLT_QUEUE_STATUS(olt_queue_bench_response(olt_rx_frame[5],
            response_status), response_status, OLT_STATUS_TX_QUEUE_FULL);
    }
}

static OPENJ7_BIT olt_checksum_valid(uint16_t length)
{
    uint8_t checksum = 0u;
    uint8_t expected;

    if (length < OLT_FRAME_HEADER_LENGTH + 1u) {
        return 0u;
    }

    expected = olt_rx_frame[--length];
    do {
        checksum = (uint8_t)(checksum + olt_rx_frame[--length]);
    } while (length != 0u);
    return checksum == expected ? 1u : 0u;
}

static void olt_parse_frame_byte(uint8_t byte)
{
    if (olt_rx_ready != 0u) {
        return;
    }
    olt_rx_timeout_ticks = 0u;

    if (olt_rx_count == 0u) {
        if ((byte & OLT_FRAME_KIND_MASK) != OLT_SHORT_FRAME_KIND) {
            OLT_SET_STATUS(OLT_STATUS_BAD_HEADER);
            OLT_COUNT_INVALID();
            return;
        }

        olt_rx_expected = (byte & 0x3Fu) != 0u
            ? (uint16_t)(OLT_FRAME_HEADER_LENGTH + (byte & 0x3Fu) + 1u)
            : 0u;
    }

    if (olt_rx_count >= OLT_FRAME_MAX_LENGTH) {
        olt_rx_count = 0u;
        olt_rx_expected = 0u;
        OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
        OLT_COUNT_INVALID();
        return;
    }

    olt_rx_frame[olt_rx_count] = byte;
    ++olt_rx_count;

    /* Для кадра 0x80 длина следует в четвёртом байте. */
    if (olt_rx_count == OLT_FRAME_HEADER_LENGTH + 1u
        && olt_rx_expected == 0u) {
        olt_rx_expected = (uint16_t)(OLT_FRAME_LONG_HEADER_LENGTH
            + olt_rx_frame[OLT_FRAME_HEADER_LENGTH] + 1u);
    }
    if (olt_rx_count == olt_rx_expected) {
        olt_rx_ready = 1u;
    }
}

void OLT_Receive_Byte(uint8_t byte)
{
    olt_uart_rx_enqueue(byte);
}

static OPENJ7_BIT olt_is_boot_request(void)
{
    return olt_rx_frame[0] == 0x83u
        && olt_rx_frame[1] == 0x10u
        && olt_rx_frame[2] == 0xF1u
        && olt_rx_frame[3] == OLT_SERVICE_RAM_MODE
        && olt_rx_frame[4] == 0x71u
        && (olt_rx_frame[5] == 0xFFu || olt_rx_frame[5] == 0xFEu);
}

void OLT_Notify_20ms_Tick(void)
{
    uint8_t capture_id;
    uint8_t boot_transition;

    if (olt_hsp_enabled != 0u) {
        if (olt_hsp_timeout_ticks != 0u) {
            --olt_hsp_timeout_ticks;
        }
        if (olt_hsp_timeout_ticks == 0u) {
            olt_hsp_reset_session(0u);
        }
    }

    if (olt_rx_count == 0u || olt_rx_ready != 0u) {
        olt_rx_timeout_ticks = 0u;
        return;
    }

    ++olt_rx_timeout_ticks;
    if (olt_rx_timeout_ticks < 5u) {
        return;
    }

    boot_transition = (uint8_t)(olt_rx_count >= 6u
        && olt_is_boot_request());
    capture_id = boot_transition != 0u ? olt_rx_frame[5] : 0u;
    olt_rx_count = 0u;
    olt_rx_expected = 0u;
    olt_rx_timeout_ticks = 0u;
    OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
    OLT_COUNT_INVALID();

    if (boot_transition != 0u) {
        OLT_QUEUE_STATUS(olt_queue_boot_reply(capture_id, 0u,
            OLT_STATUS_BAD_LENGTH), OLT_STATUS_BAD_LENGTH,
            OLT_STATUS_TX_QUEUE_FULL);
    }
}

void OLT_Init(void)
{
#if defined(__SDCC) || defined(__C51__)
    OLT_ES0 = 0u;
#endif
#if defined(OPENJ7_XRAM_BOOTLOADER)
    XramBootloader_Init();
#endif
#ifndef OPENJ7_COLD_START
    olt_rx_count = 0u;
    olt_rx_expected = 0u;
    olt_rx_ready = 0u;
    olt_rx_timeout_ticks = 0u;
    olt_uart_rx_head = 0u;
    olt_uart_rx_tail = 0u;
    olt_uart_rx_overflow = 0u;
    olt_tx_head = 0u;
    olt_tx_tail = 0u;
    olt_tx_in_flight = 0u;
#endif
    OLT_SET_STATUS(OLT_STATUS_IDLE);
#ifndef OPENJ7_COLD_START
    olt_last_service = 0u;
    olt_hsp_enabled = 0u;
    olt_hsp_rx_escape = 0u;
    olt_hsp_snapshot_ready = 0u;
    olt_hsp_timeout_ticks = 0u;
    olt_hsp_interval_count = 0u;
#endif
    olt_hsp_period =
        Calibration_Scalar_J7_489_period_otpravki_soobscheniy[0];
#ifndef OPENJ7_COLD_START
    olt_hsp_previous_capture = 0u;
    olt_hsp_interval_sum = 0u;
    olt_hsp_capture_initialized = 0u;
    olt_hsp_ignition_correction = 0u;
    g_olt_ram_mode = 0u;
    g_olt_capture_mode = 0u;

#endif
    /* Настройки UART0 перенесены из reset-контракта C509-L/J7ESA. */
    OLT_S0CON = 0x40u;
    OLT_PCON = 0x80u;
    OLT_ADCON0 = 0xC0u;
    OLT_PRSC = 0xD5u;
    OLT_S0RELH = 0x03u;
    OLT_S0RELL = 0xD0u;
    OLT_S0CON |= OLT_S0CON_REN_MASK;
    OLT_S0CON |= OLT_S0CON_TI_MASK;
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_BENCH) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    OLT_ES0 = 1u;
#endif
}

static OPENJ7_BIT olt_queue_ignition_override_reply(uint8_t operation,
    uint8_t value, uint8_t is_error)
{
    uint8_t length = is_error != 0u ? 7u : 8u;
    uint8_t index;
    uint8_t checksum = 0u;

    if (olt_tx_queue_empty() == 0u) {
        return 0u;
    }

    olt_extended_response[0] = is_error ? 0x83u : 0x84u;
    olt_extended_response[1] = olt_rx_frame[2];
    olt_extended_response[2] = 0x10u;
    if (is_error != 0u) {
        olt_extended_response[3] = 0x7Fu;
        olt_extended_response[4] = OLT_SERVICE_RAM_MODE;
        olt_extended_response[5] = 0x25u;
    } else {
        olt_extended_response[3] = 0x70u;
        olt_extended_response[4] = OLT_COMMAND_IGNITION_OVERRIDE;
        olt_extended_response[5] = operation;
        olt_extended_response[6] = value;
    }
    --length;
    for (index = 0u; index < length; ++index) {
        uint8_t byte = olt_extended_response[index];
        checksum += byte;
        if (!OLT_Tx_Queue_Byte(byte)) {
            return 0u;
        }
    }
    return OLT_Tx_Queue_Byte(checksum);
}

static uint8_t olt_handle_ignition_override_request(void)
{
    uint8_t operation;
    uint8_t raw_advance = 0u;
    uint8_t response_value;

    if (olt_current_frame_length < 6u
        || (olt_rx_frame[0] != 0x84u && olt_rx_frame[0] != 0x85u)
        || olt_rx_frame[1] != 0x10u || olt_rx_frame[3] != 0u
        || olt_rx_frame[4] != OLT_SERVICE_RAM_MODE
        || olt_rx_frame[5] != OLT_COMMAND_IGNITION_OVERRIDE) {
        return 0u;
    }
    if (olt_current_frame_length < 7u) {
        OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
        return 1u;
    }
    if (olt_current_frame_length != 8u
        && olt_current_frame_length != 9u) {
        OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
        return 1u;
    }

    operation = olt_rx_frame[6];
    if ((operation == 0u || operation == 1u)
        && olt_current_frame_length == 8u && olt_rx_frame[0] == 0x84u) {
        /* Чтение и сброс без payload: последний байт — проверенная сумма. */
    } else if (operation == 7u && olt_current_frame_length == 9u
        && olt_rx_frame[0] == 0x85u) {
        raw_advance = olt_rx_frame[7];
    } else if (operation != 0u && operation != 1u && operation != 7u) {
        if (olt_queue_ignition_override_reply(operation, 0u, 1u) == 0u) {
            OLT_SET_STATUS(olt_tx_queue_empty() != 0u
                ? OLT_STATUS_TX_QUEUE_FULL : OLT_STATUS_TX_BUSY);
        } else {
            OLT_SET_STATUS(OLT_STATUS_EXTENDED_STATUS_QUEUED);
        }
        return 1u;
    } else {
        OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
        return 1u;
    }

    if (olt_tx_queue_empty() == 0u) {
        OLT_SET_STATUS(OLT_STATUS_TX_BUSY);
        return 1u;
    }
    response_value = Ignition_Runtime_Override_Apply(operation, raw_advance);
    if (olt_queue_ignition_override_reply(operation, response_value, 0u) == 0u) {
        OLT_SET_STATUS(OLT_STATUS_TX_QUEUE_FULL);
    } else {
        OLT_SET_STATUS(OLT_STATUS_EXTENDED_RESPONSE_QUEUED);
    }
    return 1u;
}

void OLT_Handle_Request(void)
{
    if (olt_handle_ignition_override_request() != 0u) {
        return;
    }

    switch (olt_last_service) {
    case OLT_SERVICE_RAM_READ:
        if (g_olt_ram_mode == 0u) {
            OLT_SET_STATUS(OLT_STATUS_READ_REJECTED);
            break;
        }
        if (olt_current_frame_length != 9u
            || olt_rx_frame[0] != 0x85u
            || olt_rx_frame[1] != 0x10u
            || olt_rx_frame[2] != 0xF1u
            || olt_rx_frame[4] != 0x00u) {
            OLT_SET_STATUS(OLT_STATUS_READ_UNQUALIFIED);
            break;
        }
        {
            olt_handler_value = (uint16_t)(
                ((uint16_t)olt_rx_frame[5] << 8) | olt_rx_frame[6]);
            olt_handler_count = olt_rx_frame[7];

            /* Только read-only внутренний XRAM; payload/identity ещё TODO. */
            if (olt_handler_value < 0xF400u || olt_handler_count == 0u
                || olt_handler_count > OLT_RAM_READ_MAX_COUNT
                || olt_xdata_range_fits(olt_handler_value,
                    olt_handler_count) == 0u) {
                OLT_SET_STATUS(OLT_STATUS_READ_REJECTED);
            } else if (olt_tx_queue_empty() == 0u) {
                OLT_SET_STATUS(OLT_STATUS_TX_BUSY);
            } else {
                OLT_QUEUE_STATUS(olt_queue_ram_read_response(olt_handler_value,
                    olt_handler_count), OLT_STATUS_READ_RESPONSE_QUEUED,
                    OLT_STATUS_TX_QUEUE_FULL);
            }
        }
        break;
    case OLT_SERVICE_RAM_WRITE:
        /* Запись в рабочий XRAM запрещена до транзакционного контракта. */
        if (g_olt_ram_mode == 0u) {
            OLT_SET_STATUS(OLT_STATUS_WRITE_REJECTED);
            break;
        }
        if (olt_current_frame_length < 10u
            || olt_rx_frame[1] != 0x10u
            || olt_rx_frame[2] != 0xF1u
            || olt_rx_frame[4] != OLT_SERVICE_RAM_WRITE) {
            OLT_SET_STATUS(OLT_STATUS_WRITE_UNQUALIFIED);
            break;
        }
        {
            olt_handler_value = (uint16_t)(
                ((uint16_t)olt_rx_frame[6] << 8) | olt_rx_frame[7]);
            olt_handler_count = olt_rx_frame[8];

            if (olt_handler_count == 0u
                || olt_handler_count > OLT_RAM_WRITE_MAX_COUNT
                || olt_current_frame_length
                    != (uint16_t)(olt_handler_count + 10u)
                || olt_rx_frame[3] != (uint8_t)(olt_handler_count + 5u)) {
                OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
            } else if (olt_handler_value >= OPENJ7_XRAM_STAGING_START
                && olt_handler_value < OPENJ7_XRAM_STAGING_END
                && (uint16_t)olt_handler_count
                    <= (uint16_t)(OPENJ7_XRAM_STAGING_END
                        - olt_handler_value)) {
                olt_write_memory =
                    (volatile OPENJ7_XDATA uint8_t *)olt_handler_value;
                for (olt_handler_index = 0u;
                        olt_handler_index < olt_handler_count;
                        ++olt_handler_index) {
                    olt_write_memory[olt_handler_index] =
                        olt_rx_frame[9u + olt_handler_index];
                }
                /* TODO: Stage 4 — Flash writes require a separate transaction. */
                OLT_SET_STATUS(OLT_STATUS_WRITE_ACCEPTED);
            } else {
                OLT_SET_STATUS(OLT_STATUS_WRITE_REJECTED);
            }
        }
        break;
    case OLT_SERVICE_RAM_MODE:
        if (olt_current_frame_length == 10u
            && olt_rx_frame[4] == OLT_SERVICE_SOFTWARE_BENCH) {
            olt_handle_software_bench_request();
        } else if ((olt_current_frame_length != 7u && olt_current_frame_length != 8u)
                || olt_rx_frame[1] != 0x10u || olt_rx_frame[2] != 0xF1u
                || olt_rx_frame[3] != OLT_SERVICE_RAM_MODE) {
            OLT_SET_STATUS(OLT_STATUS_MODE_UNQUALIFIED);
        } else if (olt_current_frame_length == 7u && olt_rx_frame[4] == 0x71u) {
            olt_handler_capture_id = olt_rx_frame[5];
            if (olt_handler_capture_id >= 0xFEu) {
                olt_handle_bootloader_transition();
            } else {
                OLT_SET_STATUS(OLT_STATUS_UNSUPPORTED);
            }
        } else if (olt_current_frame_length == 8u) {
            static const uint8_t replies[16] = {
                0x84u, 0xF1u, 0x10u, 0x70u, 0x0Fu, 0x06u, 0x01u, 0x0Bu,
                0x84u, 0xF1u, 0x10u, 0x70u, 0x72u, 0x01u, 0x00u, 0x68u
            };
            uint8_t offset;
            if (olt_rx_frame[0] == 0x84u && olt_rx_frame[4] == 0x72u
                    && olt_rx_frame[5] == 1u && olt_rx_frame[6] == 0u) {
                if (!olt_tx_queue_empty()) {
                    OLT_SET_STATUS(OLT_STATUS_TX_BUSY);
                    return;
                }
                offset = 8u;
            } else if (olt_rx_frame[4] == 0x0Fu && olt_rx_frame[5] == 6u
                    && olt_rx_frame[6] == 1u) {
                offset = 0u;
            } else {
                OLT_SET_STATUS(OLT_STATUS_MODE_UNQUALIFIED);
                return;
            }
            for (olt_handler_index = 0u; olt_handler_index < 8u; ++olt_handler_index) {
                if (!OLT_Tx_Queue_Byte(replies[offset + olt_handler_index])) {
                    OLT_SET_STATUS(OLT_STATUS_TX_QUEUE_FULL);
                    return;
                }
            }
            if (offset) {
                olt_hsp_reset_session(1u);
            } else {
                g_olt_ram_mode = 1u;
            }
            OLT_SET_STATUS(OLT_STATUS_MODE_RESPONSE_QUEUED);
        } else {
            OLT_SET_STATUS(OLT_STATUS_MODE_UNQUALIFIED);
        }
        break;
    default:
        OLT_SET_STATUS(OLT_STATUS_UNSUPPORTED);
        break;
    }
}

void Process_OLT(void)
{
    uint16_t frame_length;
    uint8_t received;
    uint8_t batch_count;
    uint8_t previous_es0;

#if defined(OPENJ7_XRAM_BOOTLOADER)
    if (XramBootloader_Is_Receiving() != 0u) {
        XramBootloader_Poll();
        return;
    }
#endif

    if (olt_uart_rx_overflow != 0u) {
        previous_es0 = OLT_ES0;
        OLT_ES0 = 0u;
        olt_uart_rx_tail = olt_uart_rx_head;
        olt_uart_rx_overflow = 0u;
        if (previous_es0 != 0u) {
            OLT_ES0 = 1u;
        }
        olt_rx_count = 0u;
        olt_rx_expected = 0u;
        olt_rx_ready = 0u;
        OLT_SET_STATUS(OLT_STATUS_BAD_LENGTH);
        OLT_COUNT_INVALID();
    }

    batch_count = 0u;
    while (olt_rx_ready == 0u && batch_count < OLT_RX_BATCH_SIZE
            && olt_uart_rx_tail != olt_uart_rx_head) {
        received = olt_uart_rx_queue[olt_uart_rx_tail];
        olt_uart_rx_tail = (uint8_t)((olt_uart_rx_tail + 1u) & OLT_UART_RX_MASK);
        if (olt_hsp_enabled != 0u) {
            olt_parse_hsp_byte(received);
        } else {
            olt_parse_frame_byte(received);
        }
        ++batch_count;
    }

    if (olt_rx_ready == 0u) {
        olt_flush_hsp_snapshot();
        return;
    }

    frame_length = olt_rx_count;
    /* Обработчики принимают только кадры <=106 байт. Большой валидный
     * кадр остаётся заведомо неподходящей длиной, без усечения modulo 256. */
    olt_current_frame_length = frame_length > 0xFFu
        ? 0xFFu : (uint8_t)frame_length;
    olt_rx_ready = 0u;
    olt_rx_count = 0u;
    olt_rx_expected = 0u;

    if (olt_checksum_valid(frame_length) == 0u) {
        OLT_SET_STATUS(OLT_STATUS_BAD_CHECKSUM);
        OLT_COUNT_INVALID();
        if (frame_length == 7u && olt_is_boot_request()) {
            OLT_QUEUE_STATUS(olt_queue_boot_reply(olt_rx_frame[5], 0u,
                OLT_STATUS_BAD_CHECKSUM), OLT_STATUS_BAD_CHECKSUM,
                OLT_STATUS_TX_QUEUE_FULL);
        }
        return;
    }

    OLT_COUNT_VALID();
    if ((olt_rx_frame[0] == 0x84u || olt_rx_frame[0] == 0x85u)
        && olt_rx_frame[1] == 0x10u && olt_current_frame_length >= 5u
        && olt_rx_frame[3] == 0u
        && olt_rx_frame[4] == OLT_SERVICE_RAM_MODE) {
        olt_last_service = OLT_SERVICE_RAM_MODE;
    } else {
        olt_last_service = (olt_rx_frame[0] & 0x3Fu) != 0u
            ? olt_rx_frame[OLT_FRAME_HEADER_LENGTH]
            : olt_rx_frame[OLT_FRAME_LONG_HEADER_LENGTH];
    }
    OLT_Handle_Request();
    olt_flush_hsp_snapshot();
}

/* head имеет единственного писателя. Лишние локальные копии head/tail
 * вызывают spill и дефект push/pop у callee-saves SDCC 4.6; прямое чтение
 * под ES0=0 оставляет параметры в регистрах. Баланс проверяется uCsim. */
OPENJ7_BIT OLT_Tx_Queue_Byte(uint8_t byte)
{
    uint8_t previous_es0 = OLT_ES0;
    uint16_t next;

    OLT_ES0 = 0u;
    next = (uint16_t)(olt_tx_head + 1u);
    if (next == OLT_TX_QUEUE_CAPACITY) {
        next = 0u;
    }

    if (next == olt_tx_tail) {
        if (previous_es0 != 0u) {
            OLT_ES0 = 1u;
        }
        return 0u;
    }

    olt_tx_queue[olt_tx_head] = byte;
    olt_tx_head = next;
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_BENCH) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    if (olt_tx_in_flight == 0u) {
        OLT_S0CON |= OLT_S0CON_TI_MASK;
    }
#endif
    if (previous_es0 != 0u) {
        OLT_ES0 = 1u;
    }
    return 1u;
}

void OLT_HSP_Observe_Capture(uint16_t timer2_capture, uint8_t r7)
{
    uint16_t interval;

    if (olt_hsp_enabled == 0u || (r7 % 3u) != 0u) {
        return;
    }
    if (olt_hsp_capture_initialized == 0u) {
        olt_hsp_previous_capture = timer2_capture;
        olt_hsp_capture_initialized = 1u;
        return;
    }

    interval = (uint16_t)(timer2_capture - olt_hsp_previous_capture);
    olt_hsp_previous_capture = timer2_capture;
    ++olt_hsp_interval_count;
    olt_hsp_interval_sum = (uint16_t)(olt_hsp_interval_sum + interval);
    if ((uint8_t)(olt_hsp_interval_sum >> 8) < olt_hsp_period) {
        return;
    }

    if (olt_hsp_snapshot_ready == 0u) {
        olt_hsp_snapshot[0] = 0xA5u;
        olt_hsp_snapshot[1] = 0x05u;
        olt_hsp_snapshot[2] = olt_hsp_interval_count;
        olt_hsp_snapshot[3] = (uint8_t)olt_hsp_interval_sum;
        olt_hsp_snapshot[4] = (uint8_t)(olt_hsp_interval_sum >> 8);
        olt_hsp_snapshot[5] = olt_hsp_ignition_correction;
        /* HSP_SEND_MSG передаёт ALF_2, а не текущую signed-поправку ALF_1. */
        olt_hsp_snapshot[6] = g_lambda_target_raw;
        olt_hsp_snapshot[7] = (uint8_t)g_fuel_hsp_additional_raw;
        olt_hsp_snapshot[8] =
            (uint8_t)(g_fuel_hsp_additional_raw >> 8);
        /* INT6 публикует снимок; только foreground владеет TX-очередью. */
        olt_hsp_snapshot_ready = 1u;
    }
    olt_hsp_interval_count = 0u;
    olt_hsp_interval_sum = 0u;
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
uint8_t OLT_Tx_Try_Pop(uint8_t *byte)
{
    if (byte == 0 || olt_tx_tail == olt_tx_head) {
        return 0u;
    }

    *byte = olt_tx_queue[olt_tx_tail];
    ++olt_tx_tail;
    if (olt_tx_tail >= OLT_TX_QUEUE_CAPACITY) {
        olt_tx_tail = 0u;
    }
    return 1u;
}
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
uint8_t OLT_Get_Last_Status(void)
{
    return olt_last_status;
}

uint8_t OLT_Get_Last_Service(void)
{
    return olt_last_service;
}
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
static uint8_t olt_smoke_bench_input(void)
{
    static OPENJ7_XDATA uint8_t request[10] = {
        0x86u, 0x10u, 0xF1u, OLT_SERVICE_RAM_MODE,
        OLT_SERVICE_SOFTWARE_BENCH, 0x5Au, 0u, 0u, 0u, 0u
    };
    static OPENJ7_XDATA uint8_t response[9];
    uint8_t checksum = 0u;
    uint8_t index;

    request[6] = olt_smoke_bench_channel;
    request[7] = (uint8_t)(olt_smoke_bench_value >> 8);
    request[8] = (uint8_t)olt_smoke_bench_value;
    for (index = 0u; index < 9u; ++index) {
        checksum = (uint8_t)(checksum + request[index]);
    }
    request[9] = checksum;
    for (index = 0u; index < sizeof(request); ++index) {
        OLT_Receive_Byte(request[index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != olt_smoke_bench_expected_status) {
        return 0u;
    }
    for (index = 0u; index < sizeof(response); ++index) {
        if (OLT_Tx_Try_Pop(&response[index]) == 0u) {
            return 0u;
        }
    }
    checksum = 0u;
    for (index = 0u; index < 8u; ++index) {
        checksum = (uint8_t)(checksum + response[index]);
    }
    return response[0] == 0x85u && response[1] == 0xF1u
        && response[2] == 0x10u && response[3] == 0x70u
        && response[4] == OLT_SERVICE_RAM_MODE
        && response[5] == OLT_SERVICE_SOFTWARE_BENCH
        && response[6] == 0x5Au
        && response[7] == olt_smoke_bench_expected_status
        && response[8] == checksum ? 1u : 0u;
}
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
uint8_t OLT_Smoke_Check(void)
{
    static const uint8_t expected_response[8] = {
        0x84u, 0xF1u, 0x10u, 0x70u, 0x0Fu, 0x06u, 0x01u, 0x0Bu
    };
    /* Тест меняет эти поля, поэтому каждый вызов стартует с чистого кадра. */
    olt_smoke_valid_frame[7] = 0xCBu;
    olt_smoke_boot_command_frame[5] = 0xFFu;
    OLT_Init();

    if (olt_xdata_range_fits(0xFFFFu, 1u) == 0u
        || olt_xdata_range_fits(0xFFFFu, 2u) != 0u
        || olt_xdata_range_fits(0xFF01u, 0xFFu) == 0u
        || olt_xdata_range_fits(0xFF02u, 0xFFu) != 0u
        || olt_xdata_range_fits(0u, 0u) != 0u) {
        return 0u;
    }
    if (olt_ram_write_range_fits(OPENJ7_XRAM_STAGING_START - 1u, 2u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_STAGING_START, 2u) == 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_BOOT_START,
            OLT_RAM_WRITE_MAX_COUNT) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_BOOT_END - 1u, 2u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_OLT_RX_START - 1u, 1u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_OLT_RX_START - 1u, 2u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_OLT_RX_START, 1u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_OLT_TX_START, 1u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_OLT_END - 1u, 1u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_OLT_END, 1u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_STAGING_START - 1u, 1u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_STAGING_START, 1u) == 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_BOOT_STATE - 1u, 1u) == 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_BOOT_STATE - 1u, 2u) != 0u
        || olt_ram_write_range_fits(OPENJ7_XRAM_BOOT_STATE, 1u) != 0u) {
        return 0u;
    }

    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_valid_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_valid_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_MODE_RESPONSE_QUEUED
        || g_olt_ram_mode == 0u
        || OLT_Get_Last_Service() != OLT_SERVICE_RAM_MODE) {
        return 0u;
    }

    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(expected_response);
            ++olt_smoke_index) {
        if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
            || olt_smoke_response_byte != expected_response[olt_smoke_index]) {
            return 0u;
        }
    }

    for (olt_smoke_index = 0u; olt_smoke_index < 6u; ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_MODE_RESPONSE_QUEUED
            || g_olt_ram_mode == 0u) {
        return 0u;
    }
    for (olt_smoke_index = 0u; olt_smoke_index < 5u; ++olt_smoke_index) {
        OLT_Notify_20ms_Tick();
    }
    if (OLT_Get_Last_Status() != OLT_STATUS_BAD_LENGTH) {
        return 0u;
    }
    {
        static const uint8_t expected_partial_reply[9] = {
            0x85u, 0xF1u, 0x10u, 0x7Fu, OLT_SERVICE_RAM_MODE,
            0x71u, 0xFFu, OLT_STATUS_BAD_LENGTH, 0xA7u
        };

        for (olt_smoke_index = 0u;
                olt_smoke_index < sizeof(expected_partial_reply);
                ++olt_smoke_index) {
            if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
                    || olt_smoke_response_byte
                        != expected_partial_reply[olt_smoke_index]) {
                return 0u;
            }
        }
    }

    olt_smoke_checksum = 0u;
    for (olt_smoke_index = 0u; olt_smoke_index < 6u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    olt_smoke_boot_command_frame[6] = (uint8_t)(olt_smoke_checksum ^ 1u);
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_boot_command_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_BAD_CHECKSUM
            || g_olt_ram_mode == 0u) {
        return 0u;
    }
    {
        static const uint8_t expected_bad_checksum_reply[9] = {
            0x85u, 0xF1u, 0x10u, 0x7Fu, OLT_SERVICE_RAM_MODE,
            0x71u, 0xFFu, OLT_STATUS_BAD_CHECKSUM, 0xA8u
        };

        for (olt_smoke_index = 0u;
                olt_smoke_index < sizeof(expected_bad_checksum_reply);
                ++olt_smoke_index) {
            if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
                    || olt_smoke_response_byte
                        != expected_bad_checksum_reply[olt_smoke_index]) {
                return 0u;
            }
        }
    }

    olt_smoke_checksum = 0u;
    for (olt_smoke_index = 0u; olt_smoke_index < 10u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_write_frame[olt_smoke_index]);
    }
    olt_smoke_write_frame[10] = olt_smoke_checksum;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_write_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_write_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_WRITE_ACCEPTED
        || *((volatile OPENJ7_XDATA uint8_t *)0xFE00u) != 0xA5u) {
        return 0u;
    }

    olt_smoke_checksum = 0u;
    *((volatile OPENJ7_XDATA uint8_t *)OPENJ7_XRAM_BOOT_START) = 0xA7u;
    for (olt_smoke_index = 0u; olt_smoke_index < 25u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_boot_write_frame[olt_smoke_index]);
    }
    olt_smoke_boot_write_frame[25] = olt_smoke_checksum;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_boot_write_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_boot_write_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_WRITE_REJECTED
        || *((volatile OPENJ7_XDATA uint8_t *)OPENJ7_XRAM_BOOT_START) != 0xA7u) {
        return 0u;
    }

#if !defined(OPENJ7_XRAM_BOOTLOADER) && defined(__SDCC) \
    && !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_BENCH) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    olt_smoke_checksum = 0u;
    for (olt_smoke_index = 0u; olt_smoke_index < 6u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    olt_smoke_boot_command_frame[6] = olt_smoke_checksum;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_boot_command_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_BOOTLOADER_REJECTED) {
        return 0u;
    }
    for (olt_smoke_index = 0u; olt_smoke_index < 9u; ++olt_smoke_index) {
        if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u) {
            return 0u;
        }
    }
#endif

    olt_smoke_checksum = 0u;
    for (olt_smoke_index = 0u; olt_smoke_index < 6u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    olt_smoke_boot_command_frame[6] = olt_smoke_checksum;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_boot_command_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_BOOTLOADER_READY
        || OLT_Get_Last_Service() != OLT_SERVICE_RAM_MODE) {
        return 0u;
    }
    {
        static const uint8_t expected_boot_reply[13] = {
            0x80u, 0x10u, 0xF1u, 0x08u, 0x70u, 0x71u, 0xFFu,
            OLT_STATUS_BOOTLOADER_READY, 0xF4u, 0x00u,
            0x07u, 0x73u, 0xE7u
        };

        for (olt_smoke_index = 0u;
                olt_smoke_index < sizeof(expected_boot_reply);
                ++olt_smoke_index) {
            if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
                    || olt_smoke_response_byte
                        != expected_boot_reply[olt_smoke_index]) {
                return 0u;
            }
        }
    }

    olt_smoke_boot_command_frame[5] = 0xFEu;
    olt_smoke_checksum = 0u;
    for (olt_smoke_index = 0u; olt_smoke_index < 6u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    olt_smoke_boot_command_frame[6] = olt_smoke_checksum;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_boot_command_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_boot_command_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_BOOTLOADER_READY) {
        return 0u;
    }
    {
        static const uint8_t expected_clear_reply[13] = {
            0x80u, 0x10u, 0xF1u, 0x08u, 0x70u, 0x71u, 0xFEu,
            OLT_STATUS_BOOTLOADER_READY, 0xF4u, 0x00u,
            0x07u, 0x73u, 0xE6u
        };

        for (olt_smoke_index = 0u;
                olt_smoke_index < sizeof(expected_clear_reply);
                ++olt_smoke_index) {
            if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
                    || olt_smoke_response_byte
                        != expected_clear_reply[olt_smoke_index]) {
                return 0u;
            }
        }
    }

    olt_smoke_checksum = 0u;
    for (olt_smoke_index = 0u; olt_smoke_index < 8u; ++olt_smoke_index) {
        olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
            + olt_smoke_read_frame[olt_smoke_index]);
    }
    olt_smoke_read_frame[8] = olt_smoke_checksum;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_read_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_read_frame[olt_smoke_index]);
    }
    Process_OLT();
    if (OLT_Get_Last_Status() != OLT_STATUS_READ_RESPONSE_QUEUED) {
        return 0u;
    }
    {
        static const uint8_t expected_read_prefix[6] = {
            0x80u, 0xF1u, 0x10u, 0x02u, 0x63u, 0xA5u
        };

        olt_smoke_checksum = 0u;
        for (olt_smoke_index = 0u;
                olt_smoke_index < sizeof(expected_read_prefix);
                ++olt_smoke_index) {
            olt_smoke_checksum = (uint8_t)(olt_smoke_checksum
                + expected_read_prefix[olt_smoke_index]);
            if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
                || olt_smoke_response_byte
                    != expected_read_prefix[olt_smoke_index]) {
                return 0u;
            }
        }
        if (OLT_Tx_Try_Pop(&olt_smoke_response_byte) == 0u
            || olt_smoke_response_byte != olt_smoke_checksum) {
            return 0u;
        }
    }

    olt_smoke_valid_frame[7] ^= 1u;
    for (olt_smoke_index = 0u;
            olt_smoke_index < sizeof(olt_smoke_valid_frame);
            ++olt_smoke_index) {
        OLT_Receive_Byte(olt_smoke_valid_frame[olt_smoke_index]);
    }
    Process_OLT();
    olt_smoke_checksum = OLT_Get_Last_Status() == OLT_STATUS_BAD_CHECKSUM
        ? 1u : 0u;
    /* Повторный вызов должен начинаться с корректного кадра RAM-mode. */
    olt_smoke_valid_frame[7] ^= 1u;
    return olt_smoke_checksum;
}
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
uint8_t OLT_Bench_Smoke_Check(void)
{
    OLT_Init();
    if (OLT_Smoke_Check() == 0u) {
        return 0u;
    }
    olt_smoke_bench_expected_status = OLT_STATUS_BENCH_ACCEPTED;
    olt_smoke_bench_channel = OPENJ7_BENCH_INPUT_RPM;
    olt_smoke_bench_value = 850u;
    if (olt_smoke_bench_input() == 0u || Sensor_Get_F94A_RPM() != 850u) {
        return 0u;
    }
    olt_smoke_bench_channel = OPENJ7_BENCH_INPUT_THROTTLE;
    olt_smoke_bench_value = 37u;
    if (olt_smoke_bench_input() == 0u || Sensor_Read_Throttle() != 37u) {
        return 0u;
    }
    olt_smoke_bench_channel = OPENJ7_BENCH_INPUT_COOLANT;
    olt_smoke_bench_value = 91u;
    return olt_smoke_bench_input() != 0u
        && Sensor_Read_Coolant() == 91u ? 1u : 0u;
}
#endif
