#include "eeprom_24lc04.h"

OPENJ7_XDATA uint8_t EEPROM24_Read_Value;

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

#define EEPROM24_CONTROL_BASE 0xA0u
#define EEPROM24_ACK_POLL_LIMIT 255u

static uint8_t eeprom24_control_byte(uint16_t address)
{
    /* У 24LC04 адресный бит A8 находится в поле выбора одного из двух блоков. */
    return (uint8_t)(EEPROM24_CONTROL_BASE
        | (uint8_t)(((uint8_t)(address >> 8) & 0x01u) << 1));
}

static EEPROM24_Result eeprom24_ack_poll(uint16_t address)
{
    uint8_t attempt = EEPROM24_ACK_POLL_LIMIT;

    do {
        eeprom24_start();
        if (eeprom24_send_byte(eeprom24_control_byte(address)) != 0u) {
            eeprom24_stop();
            return EEPROM24_OK;
        }
        eeprom24_stop();
        eeprom24_delay();
    } while (--attempt != 0u);
    return EEPROM24_TIMEOUT;
}

static uint8_t eeprom24_begin_read(uint16_t address)
{
    uint8_t control = eeprom24_control_byte(address);

    eeprom24_start();
    if (eeprom24_send_byte(control) == 0u
            || eeprom24_send_byte((uint8_t)address) == 0u) {
        return 0u;
    }
    eeprom24_start();
    return eeprom24_send_byte((uint8_t)(control | 1u));
}

void EEPROM24_Init(void)
{
    /* Освобождаем обе линии; операция не инициирует запись в EEPROM. */
    eeprom24_sda(1u);
    eeprom24_scl(1u);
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

EEPROM24_Result EEPROM24_Write_Page_Verified(uint16_t address,
    const volatile OPENJ7_XDATA uint8_t *data, uint8_t length)
{
    EEPROM24_Result result;
    uint8_t i;

    /* Ёмкость кратна размеру страницы: допустимая запись без перехода
     * границы последней страницы не может выйти за границу EEPROM. */
    if (data == 0 || length == 0u || length > EEPROM24_PAGE_SIZE
            || address >= EEPROM24_CAPACITY
            || (uint8_t)(address & 0x0Fu) + length > EEPROM24_PAGE_SIZE) {
        return EEPROM24_INVALID_ARGUMENT;
    }

    eeprom24_start();
    if (eeprom24_send_byte(eeprom24_control_byte(address)) == 0u
            || eeprom24_send_byte((uint8_t)address) == 0u) {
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

    result = eeprom24_ack_poll(address);
    if (result != EEPROM24_OK) {
        return result;
    }
    /* Повторно используем параметры страницы из текущего кадра.
     * Последний байт завершается NACK при последовательном чтении. */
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
