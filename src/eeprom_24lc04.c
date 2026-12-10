#include "eeprom_24lc04.h"

OPENJ7_XDATA uint8_t EEPROM24_Page[EEPROM24_PAGE_SIZE];

#if defined(OPENJ7_ENABLE_TEST_API) || defined(OPENJ7_TEST_EEPROM_TRANSPORT)
OPENJ7_XDATA uint8_t EEPROM24_Read_Value;
#endif

#if defined(OPENJ7_TEST_EEPROM_TRANSPORT)
/* Стенд подменяет только электрический транспорт, не алгоритм драйвера. */
void EEPROM24_Test_Start(void);
void EEPROM24_Test_Stop(void);
uint8_t EEPROM24_Test_Send(uint8_t value);
uint8_t EEPROM24_Test_Receive(uint8_t acknowledge);
#define eeprom24_start EEPROM24_Test_Start
#define eeprom24_stop EEPROM24_Test_Stop
#define eeprom24_send_byte EEPROM24_Test_Send
#define eeprom24_receive_byte EEPROM24_Test_Receive
#define eeprom24_delay() ((void)0)
#define eeprom24_sda(high) ((void)0)
#define eeprom24_scl(high) ((void)0)
#define eeprom24_sda_is_high() 1u
#define eeprom24_scl_is_high() 1u
#else
#if defined(__SDCC)
__sbit __at (0xFE) EEPROM24_SCL;
__sbit __at (0xFF) EEPROM24_SDA;
#elif defined(__C51__)
sfr EEPROM24_P5 = 0xF8;
sbit EEPROM24_SCL = EEPROM24_P5 ^ 6;
sbit EEPROM24_SDA = EEPROM24_P5 ^ 7;
#else
#error EEPROM driver requires SDCC MCS-51 or Keil C51
#endif

#define EEPROM24_SCL_MASK 0x40u
#define EEPROM24_SDA_MASK 0x80u

#if defined(__SDCC)
static void eeprom24_delay(void) __naked
{
    /* ACC caller-clobbered: счётчик на 14 вместо сохранения R7 на 12
     * сохраняет прежнюю длительность задержки и убирает PUSH/POP. */
    __asm
        mov a,#14
    001$:
        djnz acc,001$
        ret
    __endasm;
}
#else
static void eeprom24_delay(void)
{
    /* Keil-вариант с тем же циклом, что применялся до оптимизации. */
    volatile uint8_t count = 4u;

    while (count != 0u) {
        --count;
    }
}
#endif

/* Макросы позволяют SDCC заменить постоянные уровни на setb/clr. */
#define eeprom24_scl(high) do { \
    EEPROM24_SCL = (high) != 0u; \
} while (0)
#define eeprom24_sda(high) do { \
    EEPROM24_SDA = (high) != 0u; \
} while (0)
#define eeprom24_sda_is_high() ((uint8_t)EEPROM24_SDA)
#define eeprom24_scl_is_high() ((uint8_t)EEPROM24_SCL)

static void eeprom24_start(void)
{
    eeprom24_sda(1u);
    eeprom24_scl(1u);
    eeprom24_delay();
    eeprom24_sda(0u);
    eeprom24_delay();
    eeprom24_scl(0u);
    eeprom24_delay();
}

static void eeprom24_stop(void)
{
    eeprom24_sda(0u);
    /* Предыдущий такт уже выдержал tLOW; далее сохраняем tSU:STO
     * и время освобождения шины после STOP. */
    eeprom24_scl(1u);
    eeprom24_delay();
    eeprom24_sda(1u);
    eeprom24_delay();
}

#if defined(__SDCC_STACK_AUTO)
static uint8_t eeprom24_send_byte(uint8_t value) __naked
{
    (void)value;
    /* Сохраняем число задержек и границы тактов драйвера C.
     * DPL и ACC являются scratch; ни один R-регистр не меняется. */
    __asm
        push b
        mov b,#8
    001$:
        mov a,dpl
        add a,acc
        mov dpl,a
        mov 0xFF,c
        lcall _eeprom24_delay
        setb 0xFE
        lcall _eeprom24_delay
        clr 0xFE
        lcall _eeprom24_delay
        djnz b,001$
        setb 0xFF
        lcall _eeprom24_delay
        setb 0xFE
        lcall _eeprom24_delay
        mov c,0xFF
        cpl c
        clr 0xFE
        lcall _eeprom24_delay
        clr a
        rlc a
        mov dpl,a
        pop b
        ret
    __endasm;
}

static uint8_t eeprom24_receive_byte(uint8_t acknowledge) __naked
{
    (void)acknowledge;
    __asm
        mov dph,dpl
        mov dpl,#0
        mov b,#8
        setb 0xFF
    001$:
        setb 0xFE
        lcall _eeprom24_delay
        mov c,0xFF
        mov a,dpl
        rlc a
        mov dpl,a
        clr 0xFE
        lcall _eeprom24_delay
        djnz b,001$
        mov a,dph
        add a,#0xFF
        cpl c
        mov 0xFF,c
        lcall _eeprom24_delay
        setb 0xFE
        lcall _eeprom24_delay
        clr 0xFE
        lcall _eeprom24_delay
        setb 0xFF
        ret
    __endasm;
}
#else
static uint8_t eeprom24_send_byte(uint8_t value)
{
    uint8_t bit;
    uint8_t acknowledged;

    for (bit = 0u; bit < 8u; ++bit) {
        /* Сдвиг даёт строго 0/1 и не требует промежуточного byte -> bool. */
        EEPROM24_SDA = (uint8_t)(value >> 7);
        eeprom24_delay();
        eeprom24_scl(1u);
        eeprom24_delay();
        eeprom24_scl(0u);
        eeprom24_delay();
        value <<= 1;
    }

    eeprom24_sda(1u);
    eeprom24_delay();
    eeprom24_scl(1u);
    eeprom24_delay();
    acknowledged = eeprom24_sda_is_high() == 0u ? 1u : 0u;
    eeprom24_scl(0u);
    eeprom24_delay();
    return acknowledged;
}

static uint8_t eeprom24_receive_byte(uint8_t acknowledge)
{
    uint8_t bit;
    uint8_t value = 0u;

    eeprom24_sda(1u);
    for (bit = 0u; bit < 8u; ++bit) {
        value <<= 1;
        eeprom24_scl(1u);
        eeprom24_delay();
        if (eeprom24_sda_is_high() != 0u) {
            value |= 1u;
        }
        eeprom24_scl(0u);
        eeprom24_delay();
    }

    eeprom24_sda(acknowledge == 0u);
    eeprom24_delay();
    eeprom24_scl(1u);
    eeprom24_delay();
    eeprom24_scl(0u);
    eeprom24_delay();
    eeprom24_sda(1u);
    return value;
}
#endif
#endif

#define EEPROM24_CONTROL_BASE 0xA0u
#define EEPROM24_ACK_POLL_LIMIT 255u

static uint8_t eeprom24_recover_bus(void)
{
    uint8_t clocks = 9u;

    eeprom24_sda(1u);
    eeprom24_scl(1u);
    eeprom24_delay();
    if (eeprom24_scl_is_high() == 0u) {
        return 0u;
    }
    while (eeprom24_sda_is_high() == 0u && clocks != 0u) {
        eeprom24_scl(0u);
        eeprom24_delay();
        eeprom24_scl(1u);
        eeprom24_delay();
        if (eeprom24_scl_is_high() == 0u) {
            eeprom24_sda(1u);
            return 0u;
        }
        --clocks;
    }
    eeprom24_stop();
    return eeprom24_sda_is_high();
}

static EEPROM24_Result eeprom24_ack_poll_once(uint8_t control)
{
    uint8_t attempt = EEPROM24_ACK_POLL_LIMIT;

    do {
        eeprom24_start();
        if (eeprom24_send_byte(control) != 0u) {
            eeprom24_stop();
            return EEPROM24_OK;
        }
        eeprom24_stop();
        eeprom24_delay();
    } while (--attempt != 0u);
    return EEPROM24_TIMEOUT;
}

static EEPROM24_Result eeprom24_ack_poll(uint8_t control)
{
    EEPROM24_Result result = eeprom24_ack_poll_once(control);

    if (result == EEPROM24_TIMEOUT && eeprom24_sda_is_high() == 0u
            && eeprom24_recover_bus() != 0u) {
        result = eeprom24_ack_poll_once(control);
    }
    return result;
}

void EEPROM24_Init(void)
{
    eeprom24_sda(1u);
    eeprom24_scl(1u);
    if (eeprom24_recover_bus() != 0u) {
        /* После сброса контроллера EEPROM ещё может завершать свою запись. */
        (void)eeprom24_ack_poll(EEPROM24_CONTROL_BASE);
    }
}

#if defined(OPENJ7_ENABLE_TEST_API) || defined(OPENJ7_TEST_EEPROM_TRANSPORT)
static uint8_t eeprom24_control_byte(uint16_t address)
{
    return (uint8_t)(EEPROM24_CONTROL_BASE | ((address >> 7) & 2u));
}

static uint8_t eeprom24_set_address(uint16_t address)
{
    eeprom24_start();
    return eeprom24_send_byte(eeprom24_control_byte(address)) != 0u
        && eeprom24_send_byte((uint8_t)address) != 0u;
}

static uint8_t eeprom24_begin_read(uint16_t address)
{
    if (eeprom24_set_address(address) == 0u) {
        return 0u;
    }
    eeprom24_start();
    return eeprom24_send_byte((uint8_t)(eeprom24_control_byte(address) | 1u));
}

EEPROM24_Result EEPROM24_Read_Byte(uint16_t address)
{
    if (address >= EEPROM24_CAPACITY) {
        return EEPROM24_INVALID_ARGUMENT;
    }

    if (eeprom24_begin_read(address) == 0u) {
        eeprom24_stop();
        return EEPROM24_NACK;
    }
    EEPROM24_Read_Value = eeprom24_receive_byte(0u);
    eeprom24_stop();
    return EEPROM24_OK;
}

#endif

/* Только foreground. Индекс и адрес переживают вызовы транспорта
 * в XDATA: ни чтение, ни read-back не сохраняют их на аппаратном стеке. */
static OPENJ7_XDATA uint8_t page_control;
static OPENJ7_XDATA uint8_t page_offset;
static OPENJ7_XDATA uint8_t page_index;
static OPENJ7_XDATA uint8_t page_verify;

static uint8_t eeprom24_send_page_address(void)
{
    eeprom24_start();
    if (eeprom24_send_byte(page_control) == 0u) {
        return 0u;
    }
    return eeprom24_send_byte(page_offset);
}

#define EEPROM24_VERIFY_PAGE 0x80u

static EEPROM24_Result eeprom24_transfer_page(uint8_t request)
{
    uint8_t value;

    page_control = (uint8_t)(EEPROM24_CONTROL_BASE | ((request & 0x10u) >> 3));
    page_offset = (uint8_t)(request << 4);
    page_verify = request & EEPROM24_VERIFY_PAGE;

    if (page_verify != 0u) {
        EEPROM24_Result result;

        if (eeprom24_send_page_address() == 0u) {
            goto nack;
        }
        for (page_index = 0u; page_index < EEPROM24_PAGE_SIZE; ++page_index) {
            if (eeprom24_send_byte(EEPROM24_Page[page_index]) == 0u) {
                goto nack;
            }
        }
        eeprom24_stop();
        result = eeprom24_ack_poll(page_control);
        if (result != EEPROM24_OK) {
            return result;
        }
    }

    if (eeprom24_send_page_address() == 0u) {
        goto nack;
    }
    eeprom24_start();
    if (eeprom24_send_byte(page_control | 1u) == 0u) {
        goto nack;
    }
    for (page_index = 0u; page_index < EEPROM24_PAGE_SIZE; ++page_index) {
        value = eeprom24_receive_byte(page_index != EEPROM24_PAGE_SIZE - 1u);
        if (page_verify == 0u) {
            EEPROM24_Page[page_index] = value;
        } else if (EEPROM24_Page[page_index] != value) {
            eeprom24_stop();
            return EEPROM24_VERIFY_ERROR;
        }
    }
    eeprom24_stop();
    return EEPROM24_OK;

nack:
    eeprom24_stop();
    return EEPROM24_NACK;
}

EEPROM24_Result EEPROM24_Read_Page(uint8_t page)
{
    if (page >= EEPROM24_CAPACITY / EEPROM24_PAGE_SIZE) {
        return EEPROM24_INVALID_ARGUMENT;
    }
    return eeprom24_transfer_page(page);
}

EEPROM24_Result EEPROM24_Write_Full_Page(uint8_t page)
{
    if (page >= EEPROM24_CAPACITY / EEPROM24_PAGE_SIZE) {
        return EEPROM24_INVALID_ARGUMENT;
    }
    return eeprom24_transfer_page(page | EEPROM24_VERIFY_PAGE);
}

#if defined(OPENJ7_ENABLE_TEST_API) || defined(OPENJ7_TEST_EEPROM_TRANSPORT)
EEPROM24_Result EEPROM24_Write_Page_Verified(uint16_t address,
    const volatile OPENJ7_XDATA uint8_t *data, uint8_t length)
{
    if (data == 0 || length == 0u || length > EEPROM24_PAGE_SIZE
            || address >= EEPROM24_CAPACITY
            || (uint8_t)(address & 0x0Fu) + length > EEPROM24_PAGE_SIZE) {
        return EEPROM24_INVALID_ARGUMENT;
    }
    {
        EEPROM24_Result result;
        uint8_t i;

        if (eeprom24_set_address(address) == 0u) {
            eeprom24_stop();
            return EEPROM24_NACK;
        }
        for (i = 0u; i < length; ++i) {
            if (eeprom24_send_byte(data[i]) == 0u) {
                eeprom24_stop();
                return EEPROM24_NACK;
            }
        }
        eeprom24_stop();
        result = eeprom24_ack_poll(eeprom24_control_byte(address));
        if (result != EEPROM24_OK) {
            return result;
        }
        if (eeprom24_begin_read(address) == 0u) {
            eeprom24_stop();
            return EEPROM24_NACK;
        }
        for (i = 0u; i < length; ++i) {
            if (eeprom24_receive_byte(i + 1u < length) != data[i]) {
                eeprom24_stop();
                return EEPROM24_VERIFY_ERROR;
            }
        }
        eeprom24_stop();
        return EEPROM24_OK;
    }
}
#endif
