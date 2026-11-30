#include "gtc.h"

#include "calibration.h"
#include "calibration_data.h"
#include "idle.h"
#include "sensors.h"
#include "start.h"

OPENJ7_XDATA uint8_t g_gtc_surface_cycle;
OPENJ7_XDATA uint8_t g_gtc_surface_limit;
OPENJ7_XDATA uint8_t g_gtc_surface_secondary_q4;
OPENJ7_XDATA uint8_t g_gtc_surface_output_852f;
OPENJ7_XDATA uint8_t g_gtc_surface_output_736d;
OPENJ7_XDATA uint8_t g_gtc_surface_current_output;
OPENJ7_XDATA uint8_t g_gtc_gbc_coordinate;
OPENJ7_XDATA uint8_t g_gtc_gbc_delta;
OPENJ7_XDATA uint16_t g_gtc_gbc_table_value;

static OPENJ7_XDATA uint8_t g_gtc_gbc_previous_coordinate;
static OPENJ7_BIT g_gtc_idle_previous_active;
static OPENJ7_BIT g_gtc_idle_exit_active;
OPENJ7_XDATA uint8_t g_gtc_idle_exit_state;
OPENJ7_XDATA uint16_t g_gtc_idle_exit_addition;
OPENJ7_XDATA uint16_t g_gtc_pressure_addition;
OPENJ7_XDATA uint16_t g_gtc_pressure_previous;
OPENJ7_XDATA uint8_t g_gtc_ff4d_coordinate;
OPENJ7_XDATA uint8_t g_gtc_ff4f_value;
OPENJ7_XDATA uint8_t g_gtc_fuel_air_correction_q7;
OPENJ7_XDATA uint16_t g_gtc_throttle_enrichment;
OPENJ7_XDATA uint8_t g_gtc_dynamic_ignition_correction;
OPENJ7_XDATA uint8_t g_gtc_acceleration_ignition_retard;

static OPENJ7_XDATA uint16_t g_gtc_pressure_retained;
static OPENJ7_BIT g_gtc_pressure_initialized;
static OPENJ7_BIT g_gtc_start_temp_initialized;
static OPENJ7_BIT g_gtc_load_transition_active;
static OPENJ7_XDATA uint8_t g_gtc_load_transition_index;
static OPENJ7_XDATA uint8_t g_gtc_load_transition_coefficient;
static OPENJ7_XDATA uint8_t g_gtc_fuel_air_state_q7;
static OPENJ7_BIT g_gtc_poststart_active;
static OPENJ7_XDATA uint8_t g_gtc_poststart_limit;
static OPENJ7_XDATA uint8_t gtc_film_block_seconds;
static OPENJ7_XDATA uint8_t gtc_film_block_subticks;
static OPENJ7_BIT gtc_film_block_initialized;
static OPENJ7_XDATA uint8_t gtc_second_tick;
static OPENJ7_XDATA uint8_t g_gtc_previous_throttle;
static OPENJ7_XDATA uint8_t g_gtc_previous_base_gbc;
static OPENJ7_BIT g_gtc_throttle_initialized;
static OPENJ7_XDATA uint8_t g_gtc_accel_previous_rpm;
static OPENJ7_BIT g_gtc_accel_previous_valid;
static OPENJ7_XDATA uint8_t g_gtc_accel_delay_count;
static OPENJ7_XDATA uint8_t g_gtc_gbc_correction_cycles;
static OPENJ7_XDATA uint8_t g_gtc_poststart_seconds;

void Gtc_Init(void)
{
    g_gtc_surface_cycle = 0u;
    g_gtc_surface_limit = 0u;
    g_gtc_surface_secondary_q4 = 0u;
    g_gtc_surface_output_852f = 0u;
    g_gtc_surface_output_736d = 0u;
    g_gtc_surface_current_output = 0x80u;
    g_gtc_gbc_coordinate = 0u;
    g_gtc_gbc_delta = 0u;
    g_gtc_gbc_table_value = 0u;
    g_gtc_gbc_previous_coordinate = 0u;
    g_gtc_idle_previous_active = 0u;
    g_gtc_idle_exit_active = 0u;
    g_gtc_idle_exit_state = 0u;
    g_gtc_idle_exit_addition = 0u;
    g_gtc_pressure_addition = 0u;
    g_gtc_pressure_previous = 0u;
    g_gtc_pressure_retained = 0u;
    g_gtc_pressure_initialized = 0u;
    g_gtc_ff4d_coordinate = 0u;
    g_gtc_ff4f_value = 0x80u;
    g_gtc_fuel_air_correction_q7 = 0x80u;
    g_gtc_throttle_enrichment = 0u;
    g_gtc_dynamic_ignition_correction = 0u;
    g_gtc_acceleration_ignition_retard = 0u;
    g_gtc_start_temp_initialized = 0u;
    g_gtc_load_transition_active = 0u;
    g_gtc_load_transition_index = 0u;
    g_gtc_load_transition_coefficient = 0u;
    g_gtc_fuel_air_state_q7 = 0x80u;
    g_gtc_poststart_active = 0u;
    g_gtc_poststart_limit = 0xFFu;
    gtc_film_block_seconds = 0u;
    gtc_film_block_subticks = 0u;
    gtc_film_block_initialized = 0u;
    gtc_second_tick = 0u;
    g_gtc_previous_throttle = 0u;
    g_gtc_previous_base_gbc = 0u;
    g_gtc_throttle_initialized = 0u;
    g_gtc_accel_previous_rpm = 0u;
    g_gtc_accel_previous_valid = 0u;
    g_gtc_accel_delay_count = 0u;
    g_gtc_gbc_correction_cycles = 0u;
    g_gtc_poststart_seconds = 0u;
}

void Gtc_Update_Poststart_State(uint8_t start_active,
    uint8_t coolant_temperature_index)
{
    uint8_t decrement;

    if (start_active == 0u) {
        g_gtc_poststart_active = 0u;
        g_gtc_poststart_limit = 0xFFu;
        g_gtc_gbc_correction_cycles = 0u;
        g_gtc_poststart_seconds = 0u;
        return;
    }
    if (gtc_second_tick != 0u) {
        if (g_gtc_poststart_seconds != 0xFFu) {
            ++g_gtc_poststart_seconds;
        }
    }
    if (coolant_temperature_index >=
            Map_J7_026_koeffitsient_umensheniya_gtc_posle_puska_COUNT) {
        coolant_temperature_index =
            Map_J7_026_koeffitsient_umensheniya_gtc_posle_puska_COUNT - 1u;
    }
    if (g_gtc_poststart_active == 0u) {
        g_gtc_poststart_active = 1u;
        g_gtc_poststart_limit = g_gtc_surface_output_852f
                > g_gtc_surface_output_736d
            ? g_gtc_surface_output_852f : g_gtc_surface_output_736d;
    }

    decrement = Map_J7_026_koeffitsient_umensheniya_gtc_posle_puska[
        coolant_temperature_index];
    g_gtc_poststart_limit = g_gtc_poststart_limit > decrement
        ? (uint8_t)(g_gtc_poststart_limit - decrement) : 0u;
}

void Gtc_Update_Film_Block_State(uint8_t coolant_temperature_index)
{
    gtc_second_tick = 0u;
    if (coolant_temperature_index >=
            Map_J7_112_blokirovka_raschetov_plenki_posle_puska_COUNT) {
        coolant_temperature_index =
            Map_J7_112_blokirovka_raschetov_plenki_posle_puska_COUNT - 1u;
    }
    if (gtc_film_block_initialized == 0u) {
        gtc_film_block_seconds =
            Map_J7_112_blokirovka_raschetov_plenki_posle_puska[
                coolant_temperature_index];
        gtc_film_block_initialized = 1u;
        gtc_film_block_subticks = 0u;
        return;
    }

    /* Счётчик F804 сбрасывается на 50 и поднимает RAM_29.1 раз в секунду. */
    ++gtc_film_block_subticks;
    if (gtc_film_block_subticks >= 50u) {
        gtc_film_block_subticks = 0u;
        gtc_second_tick = 1u;
        if (gtc_film_block_seconds != 0u) {
            --gtc_film_block_seconds;
        }
    }
}

uint8_t Gtc_Film_Calculation_Blocked(void)
{
    return gtc_film_block_seconds != 0u
        || g_gtc_gbc_delta <=
            Calibration_Scalar_J7_113_ctatsionarnost_po_gbc_dlya_zapreta_raschetov_plenki[0]
        ? 1u : 0u;
}

uint8_t Gtc_Update_Idle_Exit(uint8_t idle_active,
    uint8_t coolant_temperature_index)
{
    uint8_t idle_exit_started = 0u;
    uint8_t state;
    uint8_t coolant_coefficient;
    uint8_t state_coefficient;
    uint16_t base_product;

    if (coolant_temperature_index
            >= Map_J7_080_koeffitsient_korrektsii_gtcdr_pri_perekhode_ot_twat_COUNT) {
        coolant_temperature_index = Map_J7_080_koeffitsient_korrektsii_gtcdr_pri_perekhode_ot_twat_COUNT - 1u;
    }
    if (idle_active != 0u) {
        g_gtc_idle_previous_active = 1u;
        g_gtc_idle_exit_active = 0u;
        g_gtc_idle_exit_state = 0u;
        g_gtc_idle_exit_addition = 0u;
        g_gtc_load_transition_active = 0u;
        g_gtc_load_transition_index = 0u;
        g_gtc_load_transition_coefficient = 0u;
        return 0u;
    }
    if (g_gtc_idle_previous_active != 0u) {
        g_gtc_idle_previous_active = 0u;
        g_gtc_idle_exit_active = 1u;
        g_gtc_idle_exit_state = 1u;
        g_gtc_load_transition_active = 1u;
        g_gtc_load_transition_index = 0u;
        g_gtc_load_transition_coefficient =
            Map_J7_153_koeffitsient_d_k_gbc_pri_perekhode_ot_khkh_k_nagruzke[0];
        idle_exit_started = 1u;
    } else if (g_gtc_idle_exit_active != 0u) {
        if (g_gtc_idle_exit_state <
                Map_J7_079_gtcdr_pri_perekhode_ot_khkh_k_rabochim_rezhimam_COUNT - 1u) {
            ++g_gtc_idle_exit_state;
        } else {
            g_gtc_idle_exit_active = 0u;
            g_gtc_idle_exit_addition = 0u;
        }
        if (g_gtc_load_transition_active != 0u) {
            if (g_gtc_load_transition_index
                    < Map_J7_153_koeffitsient_d_k_gbc_pri_perekhode_ot_khkh_k_nagruzke_COUNT - 1u) {
                ++g_gtc_load_transition_index;
                g_gtc_load_transition_coefficient =
                    Map_J7_153_koeffitsient_d_k_gbc_pri_perekhode_ot_khkh_k_nagruzke[
                        g_gtc_load_transition_index];
            } else {
                g_gtc_load_transition_active = 0u;
                g_gtc_load_transition_coefficient = 0u;
            }
        }
        if (g_gtc_idle_exit_active == 0u) {
            return idle_exit_started;
        }
    } else {
        g_gtc_idle_exit_addition = 0u;
        g_gtc_load_transition_active = 0u;
        g_gtc_load_transition_coefficient = 0u;
        return idle_exit_started;
    }

    state = g_gtc_idle_exit_state;
    coolant_coefficient =
        Map_J7_080_koeffitsient_korrektsii_gtcdr_pri_perekhode_ot_twat[
            coolant_temperature_index];
    base_product = (uint16_t)
        Map_J7_079_gtcdr_pri_perekhode_ot_khkh_k_rabochim_rezhimam[state]
        * coolant_coefficient;
    base_product >>= 8;
    state_coefficient =
        Map_J7_081_koeffitsient_umensheniya_gtc_1_pri_vykhode_iz_khkh[state];
    g_gtc_idle_exit_addition = (uint16_t)(base_product
        * state_coefficient) >> 8;
    return idle_exit_started;
}

uint8_t Gtc_Update_Surface(uint8_t rpm_coordinate_q4,
    uint8_t coolant_temperature_code)
{
    uint8_t value;
    uint8_t use_852f;
    uint8_t coolant_coefficient;
    uint16_t secondary_q4;

    ++g_gtc_surface_cycle;
    if (g_gtc_surface_limit != 0xFFu) {
        ++g_gtc_surface_limit;
    }

    /* code_39BD: round TWAT * CODE[0x609C] as Q7, then cap at 0xF0. */
    coolant_coefficient =
        Calibration_Scalar_J7_330_koeffitsient_kvantovaniya_dtozh[0];
    secondary_q4 = (uint16_t)coolant_temperature_code
        * coolant_coefficient;
    secondary_q4 = (uint16_t)((secondary_q4 + 0x40u) >> 7);
    if (secondary_q4 > 0xF0u) {
        secondary_q4 = 0xF0u;
    }
    g_gtc_surface_secondary_q4 = (uint8_t)secondary_q4;

    use_852f = (uint8_t)(g_gtc_surface_cycle & 1u);
    if ((use_852f != 0u
            ? Calibration_Map16_Sample(
                Map_J7_117_dinamicheskaya_korrektsiya_gtc_po_oborotam_i_tozh_1,
                rpm_coordinate_q4, g_gtc_surface_secondary_q4, &value)
            : Calibration_Map16_Sample(
                Map_J7_118_dinamicheskaya_korrektsiya_gtc_po_oborotam_i_tozh_2,
                rpm_coordinate_q4, g_gtc_surface_secondary_q4, &value)) == 0u) {
        g_gtc_surface_current_output = use_852f != 0u
            ? g_gtc_surface_output_852f : g_gtc_surface_output_736d;
        return g_gtc_surface_current_output;
    }

    /* MOD00_FNAECA получает нижнюю границу 0 и верхнюю CODE/XDATA limit. */
    if (value >= g_gtc_surface_limit) {
        value = g_gtc_surface_limit;
    }
    if (g_gtc_poststart_active != 0u
            && value > g_gtc_poststart_limit) {
        value = g_gtc_poststart_limit;
    }
    if (use_852f != 0u) {
        g_gtc_surface_output_852f = value;
    } else {
        g_gtc_surface_output_736d = value;
    }
    g_gtc_surface_current_output = value;
    return g_gtc_surface_current_output;
}

uint16_t Gtc_Update_GBC_State(uint16_t gbc_value)
{
    uint16_t minimum =
        Calibration_Scalar_J7_144_minimum_dlya_kvantovaniya_gbc[0];
    uint16_t delta;
    uint16_t scaled_delta;
    uint16_t product;
    uint8_t multiplier =
        Calibration_Scalar_J7_145_shag_kvantovaniya_gbc[0];
    uint8_t coordinate;
    uint8_t table_index;
    uint8_t correction_coefficient;
    uint16_t dynamic_correction;

    if (gbc_value > Calibration_Scalar_J7_146_maksimalnoe_gbc[0]) {
        gbc_value = Calibration_Scalar_J7_146_maksimalnoe_gbc[0];
    }

    if (gbc_value <= minimum) {
        coordinate = 0u;
    } else {
        delta = (uint16_t)(gbc_value - minimum);
        scaled_delta = (uint16_t)(delta >> 3);
        /* MOD00 GBC quantizer (ASM 0x19BF..0x19F2):
         * DIV_R0R1_8, затем 16-битный MUL_R0R1_B; старший байт
         * и значения >= 0xF0 насыщаются в 0xF0. */
        product = (uint16_t)(scaled_delta * (uint16_t)multiplier);
        coordinate = product >= 0xF0u ? 0xF0u : (uint8_t)product;
    }

    g_gtc_gbc_delta = coordinate >= g_gtc_gbc_previous_coordinate
        ? (uint8_t)(coordinate - g_gtc_gbc_previous_coordinate)
        : (uint8_t)(g_gtc_gbc_previous_coordinate - coordinate);
    g_gtc_gbc_previous_coordinate = coordinate;
    g_gtc_gbc_coordinate = coordinate;

    /* BIN маскирует младший бит q и индексирует 16-битную таблицу по q/2. */
    table_index = (uint8_t)((coordinate & 0xFEu) >> 1);
    g_gtc_gbc_table_value = Calibration_Read_U16(
        Map_J7_116_dinamicheskaya_korrektsiya_gtc_po_gbc, table_index);
    /* В ASM коэффициент 0x7856 публикуется в F949 и участвует в downstream
     * GBC. До полного F949/F945 сопряжения сохраняем его как малую добавку. */
    correction_coefficient =
        Calibration_Scalar_J7_151_koeffitsient_dinamicheskoy_korrektsii_gbc[0];
    if (g_gtc_poststart_active != 0u
            && g_gtc_poststart_seconds <
                Calibration_Scalar_J7_149_vremya_deystviya_poslepuskovogo_k_d_k_gbc[0]
            && g_gtc_gbc_correction_cycles <
                Calibration_Scalar_J7_154_chislo_tsiklov_dinamicheskoy_korrektsii[0]) {
        correction_coefficient =
            Calibration_Scalar_J7_148_koeffitsient_dinamicheskoy_korrektsii_gbc_posle_puska[0];
        ++g_gtc_gbc_correction_cycles;
    } else if (g_idle_mode_active != 0u) {
        correction_coefficient =
            Calibration_Scalar_J7_150_koeffitsient_dinamicheskoy_korrektsii_gbc_dlya_khkh[0];
    } else if (g_sensor_rpm_raw > 5010u) {
        correction_coefficient =
            Calibration_Scalar_J7_152_k_d_k_gbc_na_oborotakh_vyshe_5010[0];
    }
    dynamic_correction = (uint16_t)g_gtc_gbc_delta
        * correction_coefficient;
    dynamic_correction >>= 8;
    g_gtc_gbc_table_value = (uint16_t)(g_gtc_gbc_table_value
        + dynamic_correction + g_gtc_load_transition_coefficient);
    return g_gtc_gbc_table_value;
}

uint8_t Gtc_Update_Fuel_Air_Coolant_Correction(
    uint8_t rpm_coordinate_q4, uint8_t gbc_coordinate_q4,
    uint8_t coolant_index, uint8_t air_temperature_index,
    uint8_t air_temperature_valid)
{
    uint8_t current_coolant_coordinate = g_gtc_surface_secondary_q4;
    uint8_t coolant_weight;
    uint8_t coolant_target;
    uint8_t air_target;
    uint8_t air_weight;

    if (coolant_index >= Map_Fuel_Temperature_Coolant_39_COUNT) {
        coolant_index = Map_Fuel_Temperature_Coolant_39_COUNT - 1u;
    }
    if (g_gtc_start_temp_initialized == 0u) {
        g_gtc_ff4d_coordinate = current_coolant_coordinate;
        g_gtc_start_temp_initialized = 1u;
    }

    /* F87D/FF4D/FF4F: CODE[0x6713] затем CODE[0x8193], как code_46B8. */
    if (Calibration_Map16_Sample(
            Map_J7_121_koeffitsient_vesovoy_korrektsii_ot_tozh,
            current_coolant_coordinate, g_gtc_ff4d_coordinate,
            &coolant_weight) == 0u) {
        coolant_weight = 0x80u;
    }
    g_gtc_ff4f_value = coolant_weight;
    if (Calibration_Map16_Sample(
            Map_J7_120_mnozhitel_korrektsii_po_tozh,
            rpm_coordinate_q4, gbc_coordinate_q4,
            &coolant_target) == 0u) {
        coolant_target = 0x80u;
    }
    g_gtc_fuel_air_state_q7 = Calibration_Blend_Q8(
        g_gtc_fuel_air_state_q7, coolant_target, coolant_weight);

    /* При отсутствии ДТВ исходная ветвь сохраняет нейтральный коэффициент. */
    if (air_temperature_valid != 0u) {
        if (air_temperature_index >= Map_J7_122_koeffitsient_vesovoy_korrektsii_po_tvozd_COUNT) {
            air_temperature_index = Map_J7_122_koeffitsient_vesovoy_korrektsii_po_tvozd_COUNT - 1u;
        }
        air_weight = Map_J7_122_koeffitsient_vesovoy_korrektsii_po_tvozd[
            air_temperature_index];
        if (Calibration_Map16_Sample(
                Map_J7_123_mnozhitel_korrektsii_po_tvozd,
                rpm_coordinate_q4, gbc_coordinate_q4,
                &air_target) != 0u) {
            g_gtc_fuel_air_state_q7 = Calibration_Blend_Q8(
                g_gtc_fuel_air_state_q7, air_target, air_weight);
        }
    }

    g_gtc_fuel_air_correction_q7 = g_gtc_fuel_air_state_q7;
    return g_gtc_fuel_air_state_q7;
}

uint16_t Gtc_Update_Pressure_State(uint16_t current_pressure,
    uint8_t coolant_index, uint8_t rpm_runtime32,
    uint8_t pressure_coordinate, uint8_t pressure_mode)
{
    uint16_t delta;
    uint16_t candidate;
    uint8_t pressure_index;

    if (pressure_mode == 0u) {
        return g_gtc_pressure_addition;
    }
    if (g_gtc_pressure_initialized == 0u) {
        g_gtc_pressure_previous = current_pressure;
        g_gtc_pressure_initialized = 1u;
        g_gtc_pressure_addition = g_gtc_pressure_retained;
        return g_gtc_pressure_addition;
    }

    if (current_pressure < g_gtc_pressure_previous) {
        delta = (uint16_t)(g_gtc_pressure_previous - current_pressure);
        if (delta != 0u) {
            --delta;
        }
        if (delta >= Calibration_Scalar_J7_138_porog_nechuvstvitelnosti_po_skachku_davleniya_padenie[0]) {
            g_gtc_pressure_retained = 0u;
        } else {
            g_gtc_pressure_retained = Calibration_Multiply_U16_Q8(
                g_gtc_pressure_retained,
                Calibration_Scalar_J7_139_koeffitsient_umensheniya_gtc_1_padenie[0]);
        }
    } else {
        delta = (uint16_t)(current_pressure - g_gtc_pressure_previous);
        if (delta < Calibration_Scalar_J7_140_porog_nechuvstvitelnosti_po_skachku_davleniya_statsionar[0]) {
            g_gtc_pressure_retained = Calibration_Multiply_U16_Q8(
                g_gtc_pressure_retained,
                Calibration_Scalar_J7_141_koeffitsient_umensheniya_gtc_2_statsionarnost[0]);
        } else {
            if (coolant_index >= Map_J7_135_ekstrapoliruyuschiy_koeffitsient_perescheta_davleniya_COUNT) {
                coolant_index = Map_J7_135_ekstrapoliruyuschiy_koeffitsient_perescheta_davleniya_COUNT - 1u;
            }
            if (rpm_runtime32 >= Map_J7_136_koeffitsient_topliva_po_oborotam_COUNT) {
                rpm_runtime32 = Map_J7_136_koeffitsient_topliva_po_oborotam_COUNT - 1u;
            }
            candidate = Calibration_Multiply_U16_Q8(delta,
                Map_J7_135_ekstrapoliruyuschiy_koeffitsient_perescheta_davleniya[
                    coolant_index]);
            candidate = Calibration_Multiply_U16_Q8(candidate,
                Map_J7_136_koeffitsient_topliva_po_oborotam[rpm_runtime32]);

            pressure_index = (uint8_t)(pressure_coordinate + 4u);
            pressure_index = (uint8_t)((pressure_index << 4)
                | (pressure_index >> 4));
            pressure_index = (uint8_t)((pressure_index << 1)
                | (pressure_index >> 7));
            pressure_index &= 0x1Fu;
            candidate = Calibration_Multiply_U16_Q8(candidate,
                Map_J7_137_koeffitsient_topliva_po_davleniyu[
                    pressure_index]);
            g_gtc_pressure_retained = candidate
                    < g_gtc_pressure_retained
                ? Calibration_Multiply_U16_Q8(
                    g_gtc_pressure_retained,
                    Calibration_Scalar_J7_141_koeffitsient_umensheniya_gtc_2_statsionarnost[0])
                : candidate;
        }
    }

    g_gtc_pressure_previous = current_pressure;
    g_gtc_pressure_addition = g_gtc_pressure_retained;
    return g_gtc_pressure_addition;
}

uint16_t Gtc_Update_Throttle_Enrichment(uint8_t throttle_code,
    uint8_t base_gbc, uint8_t coolant_index, uint8_t rpm_1)
{
    uint8_t throttle_delta;
    uint8_t base_delta;
    uint8_t coefficient;
    uint16_t candidate;
    uint16_t reduction;
    uint16_t result = g_gtc_throttle_enrichment;

    if (coolant_index >=
            Map_J7_125_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obogascheni_COUNT) {
        coolant_index = Map_J7_125_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obogascheni_COUNT - 1u;
    }
    if (g_gtc_throttle_initialized == 0u) {
        g_gtc_throttle_initialized = 1u;
        goto done;
    }

    if (rpm_1 > Calibration_Scalar_J7_273_oboroty_otklyucheniya_kontrolya_detonatsii[0]) {
        goto done;
    }

    if (throttle_code < g_gtc_previous_throttle) {
        throttle_delta = (uint8_t)(g_gtc_previous_throttle - throttle_code);
        if (throttle_delta <=
                Calibration_Scalar_J7_131_zona_nechuvstvitelnosti_po_drosselyu[0]) {
            goto done;
        }
        base_delta = g_gtc_previous_base_gbc > base_gbc
            ? (uint8_t)(g_gtc_previous_base_gbc - base_gbc) : 0u;
        coefficient = base_delta != 0u
            ? Calibration_Scalar_J7_132_koeffitsient_umensheniya_gtcdl_1_pri_obednenii[0]
            : Calibration_Scalar_J7_133_koeffitsient_umensheniya_gtcdl_2_pri_obednenii[0];
        candidate = Calibration_Multiply_U16_Q8(result, coefficient);
        if (base_delta != 0u) {
            reduction = (uint16_t)base_delta
                * Calibration_Scalar_J7_130_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obedneniya[0];
            reduction >>= 4;
            candidate = reduction < candidate
                ? (uint16_t)(candidate - reduction) : 0u;
        }
        result = candidate;
        goto store;
    }

    throttle_delta = (uint8_t)(throttle_code - g_gtc_previous_throttle);
    if (throttle_delta <=
            Calibration_Scalar_J7_126_zona_nechuvstvitelnosti_po_drosselyu[0]) {
        goto done;
    }

    base_delta = base_gbc > g_gtc_previous_base_gbc
        ? (uint8_t)(base_gbc - g_gtc_previous_base_gbc) : 0u;
    coefficient = g_idle_ac_active != 0u
        ? Calibration_Scalar_J7_044_koeffitsient_1_perekhodnogo_rezhima_kohdits[0]
        : Calibration_Scalar_J7_043_koeffitsient_1_perekhodnogo_rezhima[0];
    candidate = (uint16_t)((uint16_t)base_delta * coefficient) >> 7;
    coefficient = Map_J7_125_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obogascheni[
        coolant_index];
    candidate = Calibration_Multiply_U16_Q8(candidate, coefficient);
    candidate = Calibration_Multiply_U16_Q8(candidate,
        Calibration_Scalar_J7_045_koeffitsient_2_perekhodnogo_rezhima[0]);
    candidate = Calibration_Multiply_U16_Q8(candidate,
        Calibration_Scalar_J7_127_koeffitsient_umensheniya_gtcdr_1_pri_obogaschenii[0]);
    if (candidate >= result) {
        result = candidate;
    } else {
        result = Calibration_Multiply_U16_Q8(result,
            Calibration_Scalar_J7_128_koeffitsient_umensheniya_gtcdr_2_pri_obogaschenii[0]);
    }
store:
    g_gtc_throttle_enrichment = result;
done:
    g_gtc_previous_throttle = throttle_code;
    g_gtc_previous_base_gbc = base_gbc;
    return result;
}

uint8_t Gtc_Update_Dynamic_Ignition_Correction(uint8_t rpm_runtime32,
    uint8_t coolant_code)
{
    uint16_t total_addition;
    uint16_t correction;

    if (coolant_code <=
            Calibration_Scalar_J7_191_temperatura_razresheniya_dinamicheskoy_korrektsii[0]) {
        g_gtc_dynamic_ignition_correction = 0u;
        return 0u;
    }
    if (rpm_runtime32 >=
            Map_J7_192_koeffitsient_dinamicheskoy_korrektsii_COUNT) {
        rpm_runtime32 = Map_J7_192_koeffitsient_dinamicheskoy_korrektsii_COUNT - 1u;
    }
    total_addition = (uint16_t)(g_gtc_throttle_enrichment
        + g_gtc_pressure_addition);
    correction = Calibration_Multiply_U16_Q8(total_addition,
        Map_J7_192_koeffitsient_dinamicheskoy_korrektsii[rpm_runtime32]);
    if (correction > Calibration_Scalar_J7_084_maksimalnoe_operezhenie_dinamicheskoy_korektsii[0]) {
        correction = Calibration_Scalar_J7_084_maksimalnoe_operezhenie_dinamicheskoy_korektsii[0];
    }
    g_gtc_dynamic_ignition_correction = (uint8_t)correction;
    return g_gtc_dynamic_ignition_correction;
}

void Gtc_Update_Acceleration_Ignition_Retard(uint8_t rpm_runtime32,
    uint8_t speed_rpm_index, uint8_t speed_valid)
{
    uint8_t rpm_delta;
    uint8_t coefficient;
    uint8_t delay;
    uint8_t maximum;
    uint16_t scaled_delta;
    uint16_t correction;

    /* TODO: Stage 4 — сверить масштаб F94C и cadence RESET_0 на стенде. */
    if (speed_valid == 0u || speed_rpm_index == 0u) {
        g_gtc_accel_previous_rpm = rpm_runtime32;
        g_gtc_accel_previous_valid = 1u;
        g_gtc_accel_delay_count = 0u;
        g_gtc_acceleration_ignition_retard = 0u;
        return;
    }
    if (g_gtc_accel_previous_valid == 0u) {
        g_gtc_accel_previous_rpm = rpm_runtime32;
        g_gtc_accel_previous_valid = 1u;
        g_gtc_acceleration_ignition_retard = 0u;
        return;
    }

    rpm_delta = rpm_runtime32 > g_gtc_accel_previous_rpm
        ? (uint8_t)(rpm_runtime32 - g_gtc_accel_previous_rpm) : 0u;
    g_gtc_accel_previous_rpm = rpm_runtime32;
    if (rpm_delta <= Calibration_Scalar_J7_087_statsionarnost_po_oborotam[0]) {
        g_gtc_accel_delay_count = 0u;
        g_gtc_acceleration_ignition_retard = 0u;
        return;
    }

    delay = Calibration_Scalar_J7_085_chislo_tsiklov_d_k_uoz_na_razgone[0];
    if (g_gtc_accel_delay_count < delay) {
        ++g_gtc_accel_delay_count;
    }
    if (g_gtc_accel_delay_count < delay) {
        g_gtc_acceleration_ignition_retard = 0u;
        return;
    }

    if (speed_rpm_index >= Map_J7_088_koeffitsient_dinamicheskoy_korrektsii_razgona_COUNT) {
        speed_rpm_index = Map_J7_088_koeffitsient_dinamicheskoy_korrektsii_razgona_COUNT - 1u;
    }
    coefficient = Map_J7_088_koeffitsient_dinamicheskoy_korrektsii_razgona[
        speed_rpm_index];
    rpm_delta = (uint8_t)(rpm_delta
        - Calibration_Scalar_J7_087_statsionarnost_po_oborotam[0]);
    scaled_delta = (uint16_t)rpm_delta << 3;
    correction = (uint16_t)((scaled_delta >> 8) * coefficient)
        + (uint16_t)(((uint16_t)(uint8_t)scaled_delta * coefficient) >> 8);
    maximum = Calibration_Scalar_J7_090_maksimalnoe_zapazdyvanie_po_d_k_uoz_na_razgone[0];
    if (correction > maximum) {
        correction = maximum;
    }
    g_gtc_acceleration_ignition_retard = (uint8_t)correction;
}
