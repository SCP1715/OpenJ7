#include "../src/olt.c"

#if defined(__SDCC)
__sfr __at (0xBA) TEST_S0RELH;
#elif defined(__C51__)
sfr TEST_S0RELH = 0xBA;
#endif

/* Периферийные эффекты не нужны для проверки транспорта; ABI остаётся production. */
__code __at (0x5F30) const uint8_t Calibration_Scalar_J7_489_period_otpravki_soobscheniy[1] = { 1u };
OPENJ7_XDATA uint8_t g_lambda_target_raw;
OPENJ7_XDATA volatile uint16_t g_fuel_hsp_additional_raw;
uint16_t EEPROMStore_CRC16_XRAM(uint16_t address, uint16_t length) {
    (void)address; (void)length; return 0u;
}
uint8_t EEPROMStore_Commit_If_Dirty(void) { return 1u; }
uint8_t EEPROMStore_Clear_Adaptations(void) { return 1u; }
void HAL_Prepare_XRAM_Boot_Handoff(void) { }
void HAL_Quiesce_Engine_For_Service(void) { }
void HAL_DA10_Apply_Engine_Stop_Output_State(void) { }
void HAL_Watchdog_Feed(void) { }
uint8_t Ignition_Runtime_Override_Apply(uint8_t operation,
        uint8_t raw_advance) {
    (void)operation;
    return raw_advance;
}
void HAL_Timer1_ISR(void) __interrupt (3) { }
void HAL_CCU_Compare_ISR(void) __interrupt (18) { }
void Sensors_INT6_ISR(void) __interrupt (13) { }

#if defined(OPENJ7_SOFTWARE_BENCH)
static OPENJ7_XDATA uint16_t test_bench_rpm;
static OPENJ7_XDATA uint8_t test_bench_throttle;
static OPENJ7_XDATA uint8_t test_bench_coolant;

uint8_t Sensors_Bench_Set_Input(uint8_t channel, uint16_t value)
{
    if (channel == OPENJ7_BENCH_INPUT_RPM) {
        test_bench_rpm = value;
        return 1u;
    }
    if (value > 0xFFu) {
        return 0u;
    }
    if (channel == OPENJ7_BENCH_INPUT_THROTTLE) {
        test_bench_throttle = (uint8_t)value;
        return 1u;
    }
    if (channel == OPENJ7_BENCH_INPUT_COOLANT) {
        test_bench_coolant = (uint8_t)value;
        return 1u;
    }
    return 0u;
}

uint16_t Sensor_Get_F94A_RPM(void) { return test_bench_rpm; }
uint8_t Sensor_Read_Throttle(void) { return test_bench_throttle; }
uint8_t Sensor_Read_Coolant(void) { return test_bench_coolant; }
#endif

static OPENJ7_XDATA uint8_t expected[9] = {0x80u,0xF1u,0x10u,4u,0x63u,0xAAu,0xBBu,0xCCu,0u};
static OPENJ7_XDATA uint8_t frame[9] = {0x85u,0x10u,0xF1u,0x23u,0u,0xFEu,0u,3u,0u};
static OPENJ7_XDATA uint16_t index;
static OPENJ7_XDATA uint8_t checksum;
static OPENJ7_XDATA uint16_t saved_tail;

static uint8_t take_transmitted(void) {
    /* Чтение SBUF возвращает RX, а не содержимое передающего регистра.
     * Проверяем байт занятого TX-слота перед явным подтверждением TI. */
    uint8_t byte = olt_tx_queue[olt_tx_tail];
    OLT_S0CON |= OLT_S0CON_TI_MASK;
    (void)olt_tx_advance();
    return byte;
}
int main(void) {
    /* EA остаётся нулём: имитируем TI явно, без зависимости от модели UART. */
    TEST_S0RELH = 0u;
    OLT_Init();
    if (TEST_S0RELH != 0x03u) return 20;
    if (!OLT_Tx_Queue_Byte(0x55u)) return 1;
    saved_tail = olt_tx_tail;
    if (!olt_tx_advance() || olt_tx_queue[olt_tx_tail] != 0x55u || olt_tx_tail != saved_tail) return 2;
    OLT_S0CON &= (uint8_t)~OLT_S0CON_TI_MASK;
    if (olt_flush_tx_before_jump() || olt_tx_tail != saved_tail || !olt_tx_in_flight) return 3;
    if (take_transmitted() != 0x55u || !olt_tx_queue_empty()) return 4;
    for (index = 0u; index < 600u; ++index) {
        if (!OLT_Tx_Queue_Byte((uint8_t)index) || !olt_tx_advance()) return 5;
        if (take_transmitted() != (uint8_t)index || !olt_tx_queue_empty()) return 6;
    }
    OLT_Init();
    for (index = 0u; index < OLT_TX_QUEUE_CAPACITY - 1u; ++index)
        if (!OLT_Tx_Queue_Byte((uint8_t)index)) return 7;
    if (OLT_Tx_Queue_Byte(0xFFu)) return 8;
    (void)olt_tx_advance();
    for (index = 0u; index < OLT_TX_QUEUE_CAPACITY - 1u; ++index)
        if (take_transmitted() != (uint8_t)index) return 9;
    if (!olt_tx_queue_empty()) return 10;
    OLT_Init();
    for (index = 0u; index < OLT_UART_RX_CAPACITY; ++index) OLT_Receive_Byte(0u);
    if (!olt_uart_rx_overflow) return 11;
    Process_OLT();
    if (olt_uart_rx_overflow || olt_uart_rx_head != olt_uart_rx_tail || olt_rx_count) return 12;
    g_olt_ram_mode = 1u;
    ((uint8_t OPENJ7_XDATA *)0xFE00u)[0] = 0xAAu;
    ((uint8_t OPENJ7_XDATA *)0xFE00u)[1] = 0xBBu;
    ((uint8_t OPENJ7_XDATA *)0xFE00u)[2] = 0xCCu;
    checksum = 0u;
    for (index = 0u; index < 8u; ++index) checksum += frame[index];
    frame[8] = checksum;
    for (index = 0u; index < 9u; ++index) OLT_Receive_Byte(frame[index]);
    Process_OLT();
    if (!olt_tx_advance()) return 13;
    checksum = 0u;
    for (index = 0u; index < 8u; ++index) checksum += expected[index];
    expected[8] = checksum;
    for (index = 0u; index < 9u; ++index)
        if (take_transmitted() != expected[index]) return 14;
    if (!olt_tx_queue_empty()) return 15;
    olt_hsp_enabled = 1u; olt_hsp_timeout_ticks = OLT_HSP_SESSION_TIMEOUT_TICKS;
    for (index = 0u; index < OLT_HSP_SESSION_TIMEOUT_TICKS; ++index) OLT_Notify_20ms_Tick();
    if (olt_hsp_enabled) return 16;
    /* Максимальный wire-кадр не может превратиться в короткую длину. */
    OLT_Init(); checksum = 0u;
    for (index = 0u; index < 260u; ++index) {
        uint8_t byte = index == 0u ? 0x80u : index == 1u ? 0x10u
            : index == 2u ? 0xF1u : index == 3u ? 255u
            : index == 4u ? OLT_SERVICE_RAM_WRITE : 0u;
        if (index == 259u) byte = checksum;
        else checksum += byte;
        OLT_Receive_Byte(byte); Process_OLT();
    }
    if (olt_current_frame_length != 255u || olt_last_status != OLT_STATUS_WRITE_REJECTED) return 17;
#if defined(OPENJ7_TEST_OLT)
    if (OLT_Smoke_Check() == 0u) return 18;
#endif
#if defined(OPENJ7_TEST_BENCH)
    if (OLT_Bench_Smoke_Check() == 0u) return 19;
#endif
    return 0;
}
