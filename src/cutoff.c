#include "cutoff.h"

#include "calibration.h"
#include "calibration_data.h"
#include "gtc.h"
#include "sensors.h"

#ifndef OPENJ7_DECEL_CUT_ENTRY_RPM
#define OPENJ7_DECEL_CUT_ENTRY_RPM \
    ((uint16_t)Calibration_Cutoff_Entry_Threshold[0] * 30u)
#endif
#ifndef OPENJ7_DECEL_CUT_RESUME_RPM
#define OPENJ7_DECEL_CUT_RESUME_RPM \
    ((uint16_t)Calibration_Cutoff_Resume_Threshold[0] * 30u)
#endif
#define CUTOFF_20MS_TICKS_PER_SECOND 50u
/* RAM_4A растёт в каждом TF1 ISR; RAM_29.0 публикуется через 20 ISR. */
#define CUTOFF_TIMER1_TICKS_PER_20MS 20u

OPENJ7_BIT volatile g_fuel_cut_active;
OPENJ7_BIT volatile g_overrev_cut_active;
OPENJ7_BIT volatile g_overheat_cut_active;
OPENJ7_BIT volatile g_decel_cut_active;
OPENJ7_XDATA volatile uint8_t g_decel_cut_stage;
OPENJ7_BIT volatile g_launch_active;
OPENJ7_XDATA volatile uint8_t g_launch_ignition_retard;
OPENJ7_XDATA volatile uint8_t g_launch_rpm_limit;
OPENJ7_XDATA volatile uint8_t g_dsa_diag_state;

static uint8_t decel_last_phase;
static OPENJ7_BIT decel_cut_pending;
static OPENJ7_XDATA uint8_t decel_cut_elapsed_ticks;
static OPENJ7_XDATA uint8_t decel_ignition_subticks;
static OPENJ7_XDATA uint8_t decel_ignition_elapsed_seconds;
static OPENJ7_XDATA uint8_t decel_ignition_cycles;
static OPENJ7_XDATA uint8_t decel_ignition_override;
static OPENJ7_XDATA uint8_t launch_timer1_ticks;
static OPENJ7_BIT launch_cut_active;
static OPENJ7_XDATA uint8_t dsa_timer_count;
static OPENJ7_XDATA uint8_t dsa_20ms_tick_count;
static uint8_t dsa_motion_state;
static uint8_t decel_ff3e;

static void reset_decel_cut(void)
{
    g_decel_cut_active = 0u;
    g_decel_cut_stage = 0u;
    decel_cut_pending = 0u;
    decel_cut_elapsed_ticks = 0u;
    decel_ignition_subticks = 0u;
    decel_ignition_elapsed_seconds = 0u;
    decel_ignition_cycles = 0u;
    decel_ignition_override = 0u;
}

void Cutoff_Init(void)
{
    g_fuel_cut_active = 0u;
    g_overrev_cut_active = 0u;
    g_overheat_cut_active = 0u;
    decel_last_phase = (uint8_t)(g_phase_index & 0x03u);
    g_launch_active = 0u;
    g_launch_ignition_retard = 0u;
    g_launch_rpm_limit = 0u;
    launch_timer1_ticks = 0u;
    launch_cut_active = 0u;
    dsa_timer_count = 0u;
    dsa_20ms_tick_count = 0u;
    dsa_motion_state = 0u;
    g_dsa_diag_state = 0u;
    /* FF3E получает ID 215 при старте; code_4B85 заменяет его картой 216. */
    decel_ff3e = Calibration_Scalar_J7_215_hachalnaya_zaderzhka_otklyucheniya_toplivopodachi[0];
    reset_decel_cut();
}

void Cutoff_Notify_Idle_Exit(uint16_t rpm)
{
    /* code_4B85 заменяет FF3E табличным значением только при выходе с ХХ. */
    decel_ff3e = Map_J7_216_zaderzhka_otklyucheniya_toplivopodachi[
        Calibration_Rpm_Runtime32(rpm)];
}

void Cutoff_DSA_20ms_Tick(void)
{
    uint8_t motion_threshold;
    uint8_t rpm_threshold;
    uint8_t gbc_threshold;
    uint8_t second_tick = 0u;

    /* RESET_0 выставляет RAM_29.1 раз в 50 циклов по 20 мс; F8C0 считает секунды. */
    ++dsa_20ms_tick_count;
    if (dsa_20ms_tick_count >= CUTOFF_20MS_TICKS_PER_SECOND) {
        dsa_20ms_tick_count = 0u;
        second_tick = 1u;
    }

    motion_threshold = dsa_motion_state != 0u
        ? Calibration_Scalar_J7_375_nizhniy_porog_skorosti_priznaka_dvizheniya[0]
        : Calibration_Scalar_J7_376_verkhniy_porog_skorosti_priznaka_dvizheniya[0];
    dsa_motion_state = g_sensor_vss_speed_raw > motion_threshold ? 1u : 0u;

    if (Sensors_CTP_Launch_Enabled() == 0u) {
        return;
    }
    if (dsa_motion_state != 0u) {
        g_dsa_diag_state = 0u;
        dsa_timer_count = 0u;
        return;
    }
    if (g_dsa_diag_state != 0u) {
        return;
    }

    rpm_threshold = (uint8_t)(
        Calibration_Scalar_J7_466_nomer_rezhimnoy_tochki_po_rpm_dlya_diagnostiki_dsa[0]
        << 4);
    gbc_threshold = (uint8_t)(
        Calibration_Scalar_J7_467_nomer_rezhimnoy_tochki_po_gbc_dlya_diagnostiki_dsa[0]
        << 4);
    /* Проверка GBC дешёвая и часто сбрасывает диагностику; сначала
     * исключаем этот случай, не заходя в более глубокий RPM lookup.
     */
    if (g_gtc_gbc_coordinate <= gbc_threshold
            || Calibration_Rpm_Runtime(g_sensor_rpm_raw) <= rpm_threshold) {
        dsa_timer_count = 0u;
        return;
    }

    if (second_tick == 0u) {
        return;
    }

    /* F8C0 увеличивается только при секундном gate RAM_29.1. */
    ++dsa_timer_count;
    if (dsa_timer_count
            == Calibration_Scalar_J7_468_vremya_dlya_diagnostiki_dsa[0]) {
        g_dsa_diag_state = 1u;
    }
}

#if defined(OPENJ7_TEST_CUTOFF)
uint8_t Cutoff_DSA_Smoke_Check(void)
{
    uint8_t tick;

    dsa_20ms_tick_count = 0u;
    dsa_timer_count = 0u;
    for (tick = 1u; tick < CUTOFF_20MS_TICKS_PER_SECOND; ++tick) {
        Cutoff_DSA_20ms_Tick();
        if (dsa_20ms_tick_count != tick) {
            return 0u;
        }
    }
    Cutoff_DSA_20ms_Tick();
    return dsa_20ms_tick_count == 0u ? 1u : 0u;
}
#endif

void Launch_Update(uint16_t f94a_rpm, uint8_t speed_raw,
    uint8_t tick_20ms)
{
    uint8_t speed_threshold;
    uint8_t map_index;
    uint8_t mapped_limit;
    uint8_t rpm_code;
    uint8_t rpm_difference;

    if (tick_20ms == 0u) {
        return;
    }
    speed_threshold =
        Calibration_Scalar_J7_202_skorost_vkhoda_v_rezhim_launch_km_ch[0];
    /* code_2D0E сбрасывает таймер Launch при установленном RAM_25.6. */
    if (Sensors_CTP_Launch_Enabled() == 0u
            || g_dsa_diag_state != 0u
            || g_sensor_vss_valid == 0u
            || speed_raw <= speed_threshold) {
        launch_timer1_ticks = 0u;
        launch_cut_active = 0u;
        g_launch_active = 0u;
        g_launch_ignition_retard = 0u;
        g_launch_rpm_limit =
            Calibration_Scalar_J7_208_oboroty_blokirovki_vpryska[0];
        return;
    }

    if (launch_timer1_ticks == 0u) {
        launch_timer1_ticks = 1u;
    } else if (launch_timer1_ticks
            <= (uint8_t)(0xFFu - CUTOFF_TIMER1_TICKS_PER_20MS)) {
        launch_timer1_ticks = (uint8_t)(launch_timer1_ticks
            + CUTOFF_TIMER1_TICKS_PER_20MS);
    } else {
        launch_timer1_ticks = 0xFFu;
    }
    map_index = (uint8_t)(launch_timer1_ticks >> 3);
    if (map_index >= Map_J7_201_oboroty_blokirovki_vpryska_v_rezhim_launch_COUNT) {
        map_index = Map_J7_201_oboroty_blokirovki_vpryska_v_rezhim_launch_COUNT - 1u;
    }
    mapped_limit =
        Map_J7_201_oboroty_blokirovki_vpryska_v_rezhim_launch[map_index];
    /* ID 208 и ID 203 — один CODE[0x605C]; в ASM это один порог RPM. */
    g_launch_rpm_limit =
        Calibration_Scalar_J7_208_oboroty_blokirovki_vpryska[0];
    if (mapped_limit < g_launch_rpm_limit) {
        g_launch_rpm_limit = mapped_limit;
    }

    /* code_1F56: при включённом ДАД давление выше порога 5F8C
     * принудительно блокирует подачу, независимо от RPM-состояния Launch. */
    if ((Sensors_Get_Options_5F02() & 0x01u) != 0u
            && g_sensor_map_raw
                > Calibration_Scalar_J7_207_davlenie_blokirovki_vpryska[0]) {
        launch_cut_active = 1u;
        g_launch_ignition_retard = Map_J7_204_otskok_uoz_v_rezhime_launch[0];
        g_launch_active = 1u;
        return;
    }

    /* F9B7=min(F9A6, Map[RAM_4A>>3]); RAM_69=F9B7-RPM. */
    if (f94a_rpm > (uint16_t)g_launch_rpm_limit * OPENJ7_LIMIT_RPM_PER_COUNT) {
        launch_cut_active = 1u;
        g_launch_ignition_retard = Map_J7_204_otskok_uoz_v_rezhime_launch[0];
    } else {
        launch_cut_active = 0u;
        rpm_code = (uint8_t)(f94a_rpm / OPENJ7_LIMIT_RPM_PER_COUNT);
        rpm_difference = (uint8_t)(g_launch_rpm_limit - rpm_code);
        g_launch_ignition_retard = rpm_difference < 7u
            ? Map_J7_204_otskok_uoz_v_rezhime_launch[rpm_difference] : 0u;
    }
    g_launch_active = launch_cut_active;
}

void Cutoff_Notify_20ms_Tick(void)
{
    if (g_decel_cut_active == 0u) {
        decel_ignition_subticks = 0u;
        decel_ignition_elapsed_seconds = 0u;
        decel_ignition_cycles = 0u;
        decel_ignition_override = 0u;
        return;
    }

    ++decel_ignition_subticks;
    if (decel_ignition_subticks >= CUTOFF_20MS_TICKS_PER_SECOND) {
        decel_ignition_subticks = 0u;
        if (decel_ignition_elapsed_seconds != 0xFFu) {
            ++decel_ignition_elapsed_seconds;
        }
    }
    if (decel_ignition_elapsed_seconds >=
            Calibration_Scalar_J7_217_zaderzhka_korrektsii_uoz_pri_otklyuchenii_toplivopodachi[0]
            && decel_ignition_cycles >=
                Calibration_Scalar_J7_086_chislo_tsiklov_d_k_uoz_na_tormozhenii[0]) {
        decel_ignition_override = 1u;
    }
}

void Cutoff_Update_Overrev(void)
{
    /* code_1F56 сравнивает обороты с базовым порогом 0x605C.
     * Пороги 0x60EA/0x60E9 обслуживают отдельный режим ПХХ. */
    uint16_t limit = (uint16_t)Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska[0]
        * OPENJ7_LIMIT_RPM_PER_COUNT;

    g_overrev_cut_active = g_sensor_rpm_raw > limit;
}

void Cutoff_Calculate(void)
{
    uint8_t coolant_code;
    uint8_t phase_available;
    uint8_t delay_allowed = 1u;

    Cutoff_Update_Overrev();

    coolant_code = Sensor_Get_Coolant_Temperature_Code();
    g_overheat_cut_active = coolant_code
        > Calibration_Scalar_J7_300_temperatura_peregretogo_dvigatelya[0]
        ? 1u : 0u;
    phase_available = g_phase_state != OPENJ7_PHASE_UNKNOWN
        && g_phase_state != OPENJ7_PHASE_WAIT_CAM ? 1u : 0u;

    if (g_sensor_throttle_raw != 0u
            || coolant_code <
                Calibration_Scalar_J7_212_temperatura_razresheniya_otklyucheniya_topliva[0]
            || phase_available == 0u) {
        reset_decel_cut();
    } else if (Sensors_CTP_Launch_Enabled() != 0u
            && g_dsa_diag_state == 0u
            && g_sensor_vss_speed_raw
                < Calibration_Scalar_J7_211_skorost_razresheniya_otklyucheniya_topliva[0]) {
        /* code_4BF1: при активной опции Launch скорость ниже 607B
         * не сбрасывает RAM_6C, а лишь не даёт ему увеличиваться. */
        delay_allowed = 0u;
    } else if ((Sensors_Get_Hardware_6051() & 0x40u) != 0u) {
        /* Исходный Hardware.6 на входе code_4BBE полностью запрещает ПХХ. */
        reset_decel_cut();
    } else if (g_sensor_egt_valid != 0u
            && g_sensor_egt_code >=
                Calibration_Scalar_J7_213_temperatura_og_zapreta_otklyucheniya_topliva[0]
            && g_sensor_vss_speed_raw >=
                Calibration_Scalar_J7_214_skorost_avtomobilya_dlya_zapreta_otklyucheniya_topliva[0]) {
        /* code_4BBE: при высокой температуре ОГ и скорости выше 6050
         * топливная отсечка запрещается для защиты нейтрализатора. */
        reset_decel_cut();
    } else if (g_decel_cut_active != 0u || decel_cut_pending != 0u) {
        if (g_sensor_rpm_raw < OPENJ7_DECEL_CUT_RESUME_RPM) {
            reset_decel_cut();
        }
    } else if (g_sensor_rpm_raw >= OPENJ7_DECEL_CUT_ENTRY_RPM) {
        decel_cut_pending = 1u;
        decel_cut_elapsed_ticks = 0u;
    }

    /* FF3E/RAM_6C меняются в каждом проходе code_4C1B, не в 20-мс ISR.
     * Читаем текущее FF3E, как ASM: после выхода с ХХ оно заменяется картой 216.
     */
    if (delay_allowed != 0u && decel_cut_pending != 0u
            && g_decel_cut_active == 0u) {
        ++decel_cut_elapsed_ticks;
        if (decel_cut_elapsed_ticks >= decel_ff3e) {
            decel_cut_pending = 0u;
            g_decel_cut_active = 1u;
            g_decel_cut_stage = 1u;
            decel_cut_elapsed_ticks = 0u;
            decel_last_phase = (uint8_t)(g_phase_index & 0x03u);
        }
    }

    phase_available = (uint8_t)(g_phase_index & 0x03u);
    if (g_decel_cut_active != 0u) {
        if (decel_last_phase == 3u && phase_available == 0u
                && g_decel_cut_stage < 4u) {
            ++g_decel_cut_stage;
        }
        if (decel_last_phase == 3u && phase_available == 0u
                && decel_ignition_cycles != 0xFFu) {
            ++decel_ignition_cycles;
        }
    } else {
        g_decel_cut_stage = 0u;
    }
    decel_last_phase = phase_available;
    g_fuel_cut_active = (g_overrev_cut_active != 0u
        || g_decel_cut_active != 0u || launch_cut_active != 0u
        || g_overheat_cut_active != 0u) ? 1u : 0u;
}

uint8_t Cutoff_Get_Decel_Ignition_Advance(uint16_t rpm,
    uint8_t OPENJ7_IDATA *raw_advance)
{
    uint8_t rpm_index;
    uint16_t dynamic_product;
    uint16_t dynamic_advance;
    uint16_t combined;

    if (decel_ignition_override == 0u || raw_advance == 0) {
        return 0u;
    }
    rpm_index = Calibration_Rpm_Runtime32(rpm);
    *raw_advance = (uint8_t)
        Map_J7_220_uoz_pri_otklyuchenii_podachi_topliva[rpm_index];
    dynamic_product = (uint16_t)decel_ignition_elapsed_seconds
        * Calibration_Scalar_J7_089_koeffitsient_dinamicheskoy_korrektsii_tormozheniya[0];
    dynamic_advance = (uint16_t)(dynamic_product / 100u)
        * (uint16_t)(rpm / 1000u);
    if (dynamic_advance >
            Calibration_Scalar_J7_091_maksimalnoe_operezhenie_po_d_k_uoz_na_tormozhenii[0]) {
        dynamic_advance =
            Calibration_Scalar_J7_091_maksimalnoe_operezhenie_po_d_k_uoz_na_tormozhenii[0];
    }
    combined = (uint16_t)*raw_advance + dynamic_advance;
    *raw_advance = combined > 0xFFu ? 0xFFu : (uint8_t)combined;
    return 1u;
}

uint8_t Cutoff_Is_Cylinder_Cut(uint8_t cylinder, uint8_t slot)
{
    uint8_t paired;
    uint16_t firing_cylinders;

    if (cylinder >= OPENJ7_CYLINDER_COUNT) {
        return 0u;
    }

    if ((g_overrev_cut_active != 0u
                && Sensors_CTP_Overrev_Cylinder_Cutoff_Enabled() != 0u)
            || (launch_cut_active != 0u
                && Sensors_CTP_Launch_Cylinder_Cutoff_Enabled() != 0u)) {
        paired = (uint8_t)(g_phase_state != OPENJ7_PHASE_SYNCED_CAM
            && g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE);
        firing_cylinders = Sensors_Map_Firing_Order_Slots(slot, paired);
        if ((uint8_t)firing_cylinders == cylinder
                || (uint8_t)(firing_cylinders >> 8) == cylinder) {
            return 1u;
        }
    }

    if (g_decel_cut_active != 0u && g_decel_cut_stage != 0u) {
        for (slot = 0u; slot < g_decel_cut_stage; ++slot) {
            if (Sensors_Get_Firing_Order_Cylinder(slot) == cylinder) {
                return 1u;
            }
        }
    }
    return 0u;
}

uint8_t Cutoff_Requires_Global_Injector_Cut(void)
{
    /* У каждой стратегии свой независимый флаг комплектации. Ноль сохраняет
     * совместимый режим: источник отсечки отключает все форсунки сразу. */
    return (uint8_t)(g_overheat_cut_active != 0u
        || (g_overrev_cut_active != 0u
            && Sensors_CTP_Overrev_Cylinder_Cutoff_Enabled() == 0u)
        || (launch_cut_active != 0u
            && Sensors_CTP_Launch_Cylinder_Cutoff_Enabled() == 0u));
}
