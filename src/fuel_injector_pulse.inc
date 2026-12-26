static uint16_t fuel_apply_static_injector_scale(uint16_t request);

static uint16_t fuel_apply_injector_correction(uint16_t request,
    uint8_t factor)
{
    uint16_t value = Calibration_Multiply_U16_Q8(
        request, (uint8_t)(factor ^ 0x80u));

    if ((factor & 0x80u) != 0u) {
        value = (uint16_t)(value + request);
        if (value < request) {
            return 0xFFFFu;
        }
    }
    return value;
}

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG) && !defined(ROTARY_ENGINE)
static OPENJ7_XDATA uint8_t fuel_voltage_addition;
#endif
static uint8_t fuel_sample_injector_pressure(void)
{
    uint8_t value = 0u;
    /* A071 выбирает координату коэффициента времени впрыска в A051. */
    (void)Calibration_Map16_Sample(Map_Injector_Pressure_Surface_16x16,
        injector_inputs.rpm_q4, injector_inputs.gbc_q4, &value);
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_injector_a071_value = value;
#endif
    return value;
}

static uint8_t calculate_injector_pulse(void)
{
    uint8_t inj_calc_idle_correction;
    uint8_t inj_calc_voltage_addition;
    uint16_t inj_calc_minimum_time;
    uint16_t inj_calc_value;
    uint16_t inj_calc_input_request;
    uint8_t pressure;
    uint8_t inj_calc_factor_weight;
    uint16_t inj_calc_weighted;
    uint8_t inj_calc_factor_index;
    uint8_t inj_calc_next_factor;

    if (g_injector_inputs_valid == 0u) {
        return 0u;
    }

    /* A071 задаёт координату следующего lookup коэффициента A051. */
    pressure = fuel_sample_injector_pressure();

    inj_calc_input_request = injector_inputs.request_before_static_scale;
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG) && !defined(OPENJ7_INJECTION_PULSE_ONLY)
    if (inj_calc_input_request != 0u) {
        /* code_20B0..20C5: RAM_2A.0 = FF53.0 only when
         * Hardware.5 && (Options.7 || RAM_2A.7); otherwise it is set. */
        if (Sensors_CTP_Has_Phase_Input() != 0u
                && (Sensors_CTP_Phased_Start_Enabled() != 0u
                    || Start_Is_DRT_Warmup_Expired() != 0u)) {
            drt_fixed_weight_mode = g_sensor_drt_phase_reference;
        } else {
            drt_fixed_weight_mode = 1u;
        }
    }
#endif
    if (injector_inputs.paired_mode != 0u) {
        /* В парном режиме один запрос делится между двумя событиями. */
        inj_calc_input_request >>= 1;
    }
    inj_calc_input_request = fuel_apply_injector_correction(
        inj_calc_input_request,
        Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska[0]);
    if (g_idle_mode_active != 0u) {
        if (Calibration_Map16_Sample(
                Map_J7_033_nachalnaya_korrektsiya_vremeni_vpryska_khkh,
                injector_inputs.rpm_q4, injector_inputs.gbc_q4,
                &inj_calc_idle_correction) == 0u) {
            inj_calc_idle_correction = 0x80u;
        }
        if (inj_calc_idle_correction < 0x0Fu) {
            inj_calc_idle_correction = 0x0Fu;
        } else if (inj_calc_idle_correction > 0xF0u) {
            inj_calc_idle_correction = 0xF0u;
        }
        inj_calc_input_request = fuel_apply_injector_correction(
            inj_calc_input_request, inj_calc_idle_correction);
    }

    /* Поле 324 занимает оба байта 0x5F24–0x5F25, как в J7ESA. */
    inj_calc_value = fuel_apply_static_injector_scale(
        inj_calc_input_request);
    g_injector_static_scaled_value = inj_calc_value;

    inj_calc_factor_index = pressure >> 3;
    inj_calc_factor_weight = pressure & 7u;
    inj_calc_next_factor = inj_calc_factor_index
            == Map_Injector_Time_Correction_32_COUNT - 1u
        ? Map_Injector_Pressure_Surface_16x16[0]
        : Map_Injector_Time_Correction_32[inj_calc_factor_index + 1u];
    inj_calc_weighted = (uint16_t)((uint16_t)(uint8_t)(8u - inj_calc_factor_weight)
            * Map_Injector_Time_Correction_32[inj_calc_factor_index]
        + (uint16_t)inj_calc_factor_weight * inj_calc_next_factor);
    inj_calc_value = Calibration_Multiply_U16_Q8(inj_calc_value,
        (uint8_t)(inj_calc_weighted >> 3));

    inj_calc_factor_index = (uint8_t)(injector_inputs.voltage_q4 >> 4);
    if (Calibration_Linear_Sample(Map_Injector_Voltage_Correction_16,
            Map_Injector_Voltage_Correction_16_COUNT,
            inj_calc_factor_index,
            (uint8_t)((injector_inputs.voltage_q4 & 0x0Fu) << 4),
            &inj_calc_voltage_addition) == 0u) {
        return 0u;
    }
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG) && !defined(ROTARY_ENGINE)
    fuel_voltage_addition = inj_calc_voltage_addition;
#endif
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_injector_voltage_addition = inj_calc_voltage_addition;
#endif
#if defined(ROTARY_ENGINE)
    rotary_half_time = (uint16_t)((inj_calc_value >> 1)
        + (inj_calc_value & 1u) + inj_calc_voltage_addition);
#endif
    inj_calc_value = (uint16_t)(inj_calc_value
        + inj_calc_voltage_addition);
    if (injector_inputs.paired_mode != 0u) {
        inj_calc_value = (uint16_t)(inj_calc_value +
            Calibration_Injector_Paired_Addition[0]);
    }

    inj_calc_minimum_time = (uint16_t)(
        (uint16_t)Calibration_Injector_Minimum_Time_Bytes[0]
        | ((uint16_t)Calibration_Injector_Minimum_Time_Bytes[1] << 8));
    if (inj_calc_value < inj_calc_minimum_time) {
        inj_calc_value = inj_calc_minimum_time;
    }
#if defined(ROTARY_ENGINE)
    if (rotary_half_time < inj_calc_minimum_time) {
        rotary_half_time = inj_calc_minimum_time;
    }
#endif
    if (injector_inputs.injector_disabled != 0u) {
        inj_calc_value = 0u;
    }
    if (inj_calc_value > 0xBFFFu) {
        inj_calc_value = 0xBFFFu;
    }

    g_injector_final_value = inj_calc_value;
    if (inj_calc_value == 0u) {
        g_injector_pulse_ticks = 0u;
        g_injector_deadline = 0u;
        return 1u;
    }

#if defined(ROTARY_ENGINE)
    g_injector_pulse_ticks = rotary_injector_ticks(inj_calc_value);
#else
    /* floor(4*P/3) равно P + floor(P/3); cast сохраняет modulo 2^16. */
    g_injector_pulse_ticks = (uint16_t)(inj_calc_value
        + inj_calc_value / 3u);
#endif
    g_injector_deadline = (uint16_t)(HAL_Timer2_Get()
        + g_injector_pulse_ticks);
    return 1u;
}
