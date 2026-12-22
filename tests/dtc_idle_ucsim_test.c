#include "diagnostics.h"
#include "idle.h"
#include "sensors.h"
#include "dtc_flag_fixture.h"

/* Нулевой байт комплектации означает шаговый, а не моментный РХХ. */
__code __at (0xFFCB) const uint8_t Idle_Test_Algorithm = 0u;
static OPENJ7_XDATA uint8_t subsecond;
static OPENJ7_XDATA uint16_t test_count;

static inline void step(uint8_t regulated, uint8_t temperature)
{
    g_diagnostic_second_tick = 0u;
    if (++subsecond == 50u) {
        subsecond = 0u;
        g_diagnostic_second_tick = 1u;
    }
    Idle_Test_Diagnostic_Step(regulated, temperature, 0u);
}

static inline void ticks(uint16_t count, uint8_t temperature)
{
    do {
        step(1u, temperature);
    } while (--count != 0u);
}

static void setup(void)
{
    Idle_Init();
    subsecond = 0u;
    g_idle_mode_active = 1u;
    g_idle_target_rpm_raw = 20u;
    g_sensor_rpm_raw = 100u;
    g_sensor_vehicle_moving = 0u;
    g_sensor_vss_speed_raw = 0u;
}

int main(void)
{
    setup();
    ticks(1535u, 255u);
    if (g_idle_control_fault != 0u) {
        return 1;
    }
    step(1u, 255u);
    if (g_idle_control_fault == 0u) {
        return 2;
    }
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Test_Set_DTC_Mask(3u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[59u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 3;
    }
    Diagnostics_Test_Set_DTC_Mask(3u, 0x80u);
    Diagnostics_Process();
    if (g_dtc_list[59u].code != OPENJ7_DTC_IDLE_CONTROL
            || g_dtc_list[59u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 4;
    }
    /* Подтверждённая смена условия снимает флаг только на границе окна. */
    g_sensor_rpm_raw = 40u;
    ticks(127u, 255u);
    if (g_idle_control_fault == 0u) {
        return 5;
    }
    step(1u, 255u);
    if (g_idle_control_fault != 0u) {
        return 6;
    }
    /* TWAT==60F7 выбирает 10 секунд, а не горячую задержку 2 секунды.
     * Первое окно с delay>=10 заканчивается на тике 512. */
    setup();
    ticks(1919u, 80u);
    if (g_idle_control_fault != 0u) {
        return 7;
    }
    step(1u, 80u);
    if (g_idle_control_fault == 0u) {
        return 8;
    }
    /* DEV_FLAGS.5 замораживает автомат, выход из ХХ снимает защёлку. */
    g_idle_adaptation_override = 1u;
    g_sensor_rpm_raw = 40u;
    ticks(256u, 255u);
    if (g_idle_control_fault == 0u) {
        return 9;
    }
    g_idle_mode_active = 0u;
    step(0u, 255u);
    if (g_idle_control_fault != 0u) {
        return 10;
    }
    setup();
    g_sensor_vehicle_moving = 1u;
    ticks(2048u, 255u);
    if (g_idle_control_fault != 0u) {
        return 11;
    }
    setup();
    for (test_count = 0u; test_count < 2048u; ++test_count) {
        step(0u, 255u);
    }
    if (g_idle_control_fault != 0u) {
        return 12;
    }
    setup();
    g_sensor_vss_speed_raw = 1u;
    ticks(2048u, 255u);
    if (g_idle_control_fault != 0u) {
        return 13;
    }
    /* Разница 19 не срабатывает, равенство порогу 20 — срабатывает. */
    setup();
    g_sensor_rpm_raw = 78u;
    ticks(2048u, 255u);
    if (g_idle_control_fault != 0u) {
        return 14;
    }
    g_sensor_rpm_raw = 80u;
    ticks(1536u, 255u);
    if (g_idle_control_fault == 0u) {
        return 15;
    }
    return 0;
}
