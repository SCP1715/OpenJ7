#include "xram_bootloader.h"
#include "xram_layout.h"

#if defined(__SDCC)
#include "olt.h"
#include "hal.h"

__sfr __at (0x98) XRAM_S0CON;
__sfr __at (0x99) XRAM_S0BUF;
__sbit __at (0xAC) XRAM_ES0;

#define XRAM_BOOT_WRITE_MAX_COUNT 96u
#define XRAM_BOOT_RX_TIMEOUT_TICKS 16667u
#define XRAM_BOOT_RI 0x01u
#define XRAM_BOOT_TI 0x02u

#define XRAM_BOOT_STATE \
    ((volatile __xdata uint8_t *)OPENJ7_XRAM_BOOT_STATE)

/* Приёмник живёт дольше приложения и использует отдельное окно XRAM. */
__xdata __at (OPENJ7_XRAM_BOOT_STATE) volatile uint8_t xram_receiver_active;
static __xdata __at (OPENJ7_XRAM_BOOT_TIMER) uint16_t xram_last_rx_timer;

enum {
    BOOT_RX_STATE = 1u,
    BOOT_RX_SUM = 2u,
    BOOT_RX_LONG = 3u,
    BOOT_RX_LENGTH = 4u,
    BOOT_RX_CAPTURE = 5u,
    BOOT_RX_ADDR_HIGH = 6u,
    BOOT_RX_ADDR_LOW = 7u,
    BOOT_RX_COUNT = 8u,
    BOOT_RX_INDEX = 9u,
    BOOT_RX_WRITE_VALID = 10u,
    BOOT_IMAGE_SIZE_HIGH = 11u,
    BOOT_IMAGE_SIZE_LOW = 12u
};

static void xram_reset_parser(void)
{
    uint8_t count = (uint8_t)(BOOT_RX_WRITE_VALID - BOOT_RX_STATE + 1u);
    volatile __xdata uint8_t *state =
        &XRAM_BOOT_STATE[BOOT_RX_STATE];

    do {
        *state = 0u;
        ++state;
        --count;
    } while (count != 0u);
}

void XramBootloader_Init(void)
{
    xram_receiver_active = 0u;
}

void XramBootloader_Arm(void)
{
    /* UART обслуживается опросом, поэтому его прерывание отключается. */
    XRAM_ES0 = 0u;
    XRAM_S0CON &= (uint8_t)~XRAM_BOOT_RI;
    HAL_DA10_Stop_Engine_Outputs();
    HAL_DA10_Apply_Engine_Stop_Output_State();
    HAL_Boost_PWM_Set(0u, 0u);
    xram_reset_parser();
    XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_HIGH] = 0u;
    XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_LOW] = 0u;
    xram_receiver_active = 1u;
    xram_last_rx_timer = HAL_Timer2_Get();
    HAL_Watchdog_Feed();
}

static uint16_t xram_image_size(void)
{
    return (uint16_t)(((uint16_t)
        XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_HIGH] << 8)
        | XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_LOW]);
}

static uint16_t xram_write_address(void)
{
    return (uint16_t)(((uint16_t)
        XRAM_BOOT_STATE[BOOT_RX_ADDR_HIGH] << 8)
        | XRAM_BOOT_STATE[BOOT_RX_ADDR_LOW]);
}

static void xram_clear_partial_write(void)
{
    uint16_t address = xram_write_address();
    uint8_t count = XRAM_BOOT_STATE[BOOT_RX_COUNT];
    volatile __xdata uint8_t *memory =
        (volatile __xdata uint8_t *)address;

    while (count != 0u) {
        *memory = 0u;
        ++memory;
        --count;
    }
}

static void xram_abort_receiver(void)
{
    if (XRAM_BOOT_STATE[BOOT_RX_WRITE_VALID] != 0u) {
        xram_clear_partial_write();
    }
    xram_reset_parser();
    xram_receiver_active = 0u;
    HAL_Watchdog_Request_Clean_Reset();
    for (;;) {
    }
}

static uint8_t xram_send_byte(uint8_t value, uint8_t wait_previous)
{
    uint16_t timeout = 0xFFFFu;

    if (wait_previous != 0u) {
        while ((XRAM_S0CON & XRAM_BOOT_TI) == 0u) {
            --timeout;
            if (timeout == 0u) {
                return 0u;
            }
        }
    }
    XRAM_S0CON &= (uint8_t)~XRAM_BOOT_TI;
    XRAM_S0BUF = value;
    return 1u;
}

static uint8_t xram_wait_last_byte(void)
{
    uint16_t timeout = 0xFFFFu;

    while ((XRAM_S0CON & XRAM_BOOT_TI) == 0u) {
        --timeout;
        if (timeout == 0u) {
            return 0u;
        }
    }
    XRAM_S0CON &= (uint8_t)~XRAM_BOOT_TI;
    return 1u;
}

static uint8_t xram_send_reply(uint8_t status)
{
    static OPENJ7_CODE_CONST const uint8_t reply_header[12] = {
        0x80u, 0x10u, 0xF1u, 0x08u, 0x70u, 0x71u,
        0xFDu, 0x00u, 0xF4u, 0x00u,
        OPENJ7_XRAM_BOOT_SIZE >> 8, OPENJ7_XRAM_BOOT_SIZE & 0xFFu
    };
    uint8_t checksum = 0u;
    uint8_t index;
    uint8_t value;

    for (index = 0u; index < sizeof(reply_header); ++index) {
        value = index == 7u ? status : reply_header[index];
        if (xram_send_byte(value, (uint8_t)(index != 0u)) == 0u) {
            return 0u;
        }
        checksum = (uint8_t)(checksum + value);
    }
    if (xram_send_byte(checksum, 1u) == 0u) {
        return 0u;
    }
    return xram_wait_last_byte();
}

/* Настраиваем WDT в Normal Mode. После установки SWC переход должен быть
 * последней двухцикловой инструкцией, извлечённой из Flash. */
static void xram_jump_to_image(void) __naked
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

static void xram_finish_frame(uint8_t checksum_valid)
{
    if (XRAM_BOOT_STATE[BOOT_RX_WRITE_VALID] != 0u) {
        if (checksum_valid != 0u) {
            uint16_t size = (uint16_t)(xram_image_size()
                + XRAM_BOOT_STATE[BOOT_RX_COUNT]);

            XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_HIGH] =
                (uint8_t)(size >> 8);
            XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_LOW] = (uint8_t)size;
            HAL_Watchdog_Feed();
        } else {
            (void)xram_send_reply(OLT_STATUS_BOOTLOADER_REJECTED);
            xram_abort_receiver();
        }
        xram_reset_parser();
        return;
    }

    if (checksum_valid != 0u
            && xram_image_size() == OPENJ7_XRAM_BOOT_SIZE
            && OLT_XRAM_Image_CRC_Valid() != 0u) {
        if (xram_send_reply(OLT_STATUS_BOOTLOADER_STARTED) != 0u) {
            HAL_Prepare_XRAM_Boot_Handoff();
            HAL_Watchdog_Feed();
            xram_jump_to_image();
        }
    } else {
        if (xram_image_size() == OPENJ7_XRAM_BOOT_SIZE) {
            XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_HIGH] = 0u;
            XRAM_BOOT_STATE[BOOT_IMAGE_SIZE_LOW] = 0u;
            HAL_Watchdog_Feed();
        }
        (void)xram_send_reply(OLT_STATUS_BOOTLOADER_REJECTED);
        xram_abort_receiver();
    }
    xram_reset_parser();
}

static void xram_receive_byte(uint8_t byte)
{
    uint8_t state = XRAM_BOOT_STATE[BOOT_RX_STATE];
    uint8_t long_frame = XRAM_BOOT_STATE[BOOT_RX_LONG];
    uint8_t count;
    uint16_t address;
    volatile __xdata uint8_t *memory;

    if (state == 0u) {
        if (byte == 0x80u || byte == 0x83u) {
            xram_last_rx_timer = HAL_Timer2_Get();
            XRAM_BOOT_STATE[BOOT_RX_LONG] = byte == 0x80u ? 1u : 0u;
            XRAM_BOOT_STATE[BOOT_RX_SUM] = byte;
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 1u;
        }
        return;
    }

    xram_last_rx_timer = HAL_Timer2_Get();

    if (state != 10u && state != 13u) {
        XRAM_BOOT_STATE[BOOT_RX_SUM] = (uint8_t)(
            XRAM_BOOT_STATE[BOOT_RX_SUM] + byte);
    }

    switch (state) {
    case 1u:
        if (byte == 0x10u) {
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 2u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 2u:
        if (byte == 0xF1u) {
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 3u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 3u:
        if (long_frame != 0u) {
            if (byte < 6u || byte > 101u) {
                xram_abort_receiver();
            } else {
                XRAM_BOOT_STATE[BOOT_RX_LENGTH] = byte;
                XRAM_BOOT_STATE[BOOT_RX_STATE] = 4u;
            }
        } else if (byte == 0x30u) {
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 11u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 4u:
        if (byte == OLT_SERVICE_RAM_WRITE) {
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 5u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 5u:
        if (byte == 0u) {
            XRAM_BOOT_STATE[BOOT_RX_CAPTURE] = byte;
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 6u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 6u:
        XRAM_BOOT_STATE[BOOT_RX_ADDR_HIGH] = byte;
        XRAM_BOOT_STATE[BOOT_RX_STATE] = 7u;
        break;
    case 7u:
        XRAM_BOOT_STATE[BOOT_RX_ADDR_LOW] = byte;
        XRAM_BOOT_STATE[BOOT_RX_STATE] = 8u;
        break;
    case 8u:
        count = byte;
        address = xram_write_address();
        XRAM_BOOT_STATE[BOOT_RX_COUNT] = count;
        XRAM_BOOT_STATE[BOOT_RX_INDEX] = 0u;
        if (count != 0u && count <= XRAM_BOOT_WRITE_MAX_COUNT
                && XRAM_BOOT_STATE[BOOT_RX_LENGTH]
                    == (uint8_t)(count + 5u)
                && address >= OPENJ7_XRAM_BOOT_START
                && address < OPENJ7_XRAM_BOOT_END
                && count <= (uint16_t)(
                    OPENJ7_XRAM_BOOT_END - address)
                && address == (uint16_t)(
                    OPENJ7_XRAM_BOOT_START + xram_image_size())) {
            XRAM_BOOT_STATE[BOOT_RX_WRITE_VALID] = 1u;
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 9u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 9u:
        if (XRAM_BOOT_STATE[BOOT_RX_WRITE_VALID] != 0u) {
            address = (uint16_t)(xram_write_address()
                + XRAM_BOOT_STATE[BOOT_RX_INDEX]);
            memory = (volatile __xdata uint8_t *)address;
            *memory = byte;
        }
        ++XRAM_BOOT_STATE[BOOT_RX_INDEX];
        if (XRAM_BOOT_STATE[BOOT_RX_INDEX]
                >= XRAM_BOOT_STATE[BOOT_RX_COUNT]) {
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 10u;
        }
        break;
    case 10u:
        xram_finish_frame(byte == XRAM_BOOT_STATE[BOOT_RX_SUM]
            ? 1u : 0u);
        break;
    case 11u:
        if (byte == 0x71u) {
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 12u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 12u:
        if (byte == 0xFDu) {
            XRAM_BOOT_STATE[BOOT_RX_CAPTURE] = byte;
            XRAM_BOOT_STATE[BOOT_RX_STATE] = 13u;
        } else {
            xram_abort_receiver();
        }
        break;
    case 13u:
        xram_finish_frame(byte == XRAM_BOOT_STATE[BOOT_RX_SUM]
            ? 1u : 0u);
        break;
    default:
        xram_abort_receiver();
        break;
    }
}

void XramBootloader_Poll(void)
{
    uint8_t control;
    uint8_t byte;

    if (xram_receiver_active == 0u) {
        return;
    }
    control = XRAM_S0CON;
    if ((control & XRAM_BOOT_RI) != 0u) {
        byte = XRAM_S0BUF;
        XRAM_S0CON &= (uint8_t)~XRAM_BOOT_RI;
        xram_receive_byte(byte);
    } else if (XRAM_BOOT_STATE[BOOT_RX_STATE] != 0u
            && (uint16_t)(HAL_Timer2_Get() - xram_last_rx_timer)
                >= XRAM_BOOT_RX_TIMEOUT_TICKS) {
        /* 100 мс по номинальному тику Timer 2; проверить cadence OpenOLT. */
        (void)xram_send_reply(OLT_STATUS_BOOTLOADER_REJECTED);
        xram_abort_receiver();
    }
}
#else
void XramBootloader_Init(void)
{
}

void XramBootloader_Arm(void)
{
}

uint8_t XramBootloader_Is_Receiving(void)
{
    return 0u;
}

void XramBootloader_Poll(void)
{
}
#endif
