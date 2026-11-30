#include "diagnostics.h"
#include "../src/sensors.c"

/* Вход ISR сохраняет контекст. Вызов через указатель в стенде использует
 * полный ABI вместо межпроцедурного вывода SDCC для локального __naked. */
static void (* volatile OPENJ7_XDATA dispatch_capture)(uint16_t);

int main(void)
{
    uint8_t tooth;
    uint16_t capture = 100u;

    Sensors_Init();
    SENSOR_IEN0 &= (uint8_t)~SENSOR_IEN0_EA;
    Diagnostics_Init();
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Test_Set_DTC_Mask(3u, 0u);
    dispatch_capture = sensor_int6_capture;
    dispatch_capture(capture);
    dispatch_capture(200u);
    dispatch_capture(300u);
    dispatch_capture(600u);
    if (crank_diag_phase != 4u || crank_diag_tooth != 0u) {
        return 1;
    }
    capture = 600u;
    for (tooth = 0u; tooth < 57u; ++tooth) {
        capture += 100u;
        dispatch_capture(capture);
    }
    if (crank_diag_tooth != 57u || (SENSOR_CCEN & 0xC0u) != 0x80u
            || SENSOR_CCL3 != (uint8_t)(capture + 100u)
            || SENSOR_CCH3 != (uint8_t)((capture + 100u) >> 8)) {
        return 2;
    }
    dispatch_capture((uint16_t)(capture + 100u));
    if (crank_diag_tooth != 58u
            || SENSOR_CCL3 != (uint8_t)(capture + 200u)
            || SENSOR_CCH3 != (uint8_t)((capture + 200u) >> 8)) {
        return 3;
    }
    dispatch_capture((uint16_t)(capture + 200u));
    if (crank_diag_tooth != 59u || (SENSOR_CCEN & 0xC0u) != 0x40u
            || dpkv_previous_capture != capture) {
        return 4;
    }
    capture += 300u;
    dispatch_capture(capture);
    dispatch_capture((uint16_t)(capture + 25u));
    if (crank_diag_short != 2u || crank_diag_tooth != 0u
            || crank_diag_capture != capture || g_crank_interval_fault != 0u) {
        return 5;
    }
    dispatch_capture((uint16_t)(capture + 45u));
    if (g_crank_interval_fault == 0u || crank_diag_phase != 0u) {
        return 6;
    }
    Diagnostics_Process();
    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_SYNC_UNUSED) != 0u) {
        return 7;
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 0x04u);
    Diagnostics_Process();
    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_SYNC_UNUSED) == 0u) {
        return 8;
    }
    dispatch_capture((uint16_t)(capture + 100u));
    dispatch_capture((uint16_t)(capture + 200u));
    dispatch_capture((uint16_t)(capture + 300u));
    if (g_crank_interval_fault == 0u) {
        return 9;
    }
    dispatch_capture((uint16_t)(capture + 600u));
    Diagnostics_Process();
    if (g_crank_interval_fault != 0u
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_SYNC_UNUSED) != 0u) {
        return 10;
    }
    /* Порог короткого интервала включающий. После проигнорированного
     * фронта требуются два принятых интервала, чтобы обнулить обе метки. */
    crank_diag_capture = 0xFFE0u;
    crank_diag_interval = 101u;
    dispatch_capture(0x0012u);
    if (crank_diag_short != 2u || crank_diag_capture != 0xFFE0u) {
        return 11;
    }
    dispatch_capture(0x0013u);
    if (crank_diag_short != 1u || crank_diag_interval != 51u
            || crank_diag_capture != 0x0013u) {
        return 12;
    }
    dispatch_capture(0x0046u);
    if (crank_diag_short != 0u || g_crank_interval_fault != 0u) {
        return 13;
    }
    /* Для длинного интервала старший байт предыдущего значения
     * выбирает предел 2*prev вместо prev+floor(prev/2). */
    crank_diag_capture = 1000u;
    crank_diag_interval = 256u;
    dispatch_capture(1512u);
    if (crank_diag_interval != 512u || g_crank_interval_fault != 0u) {
        return 14;
    }
    dispatch_capture(2537u);
    if (g_crank_interval_fault == 0u || crank_diag_phase != 0u) {
        return 15;
    }
    return 0;
}
