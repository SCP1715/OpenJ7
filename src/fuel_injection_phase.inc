void Fuel_Update_Injection_Phase(uint16_t f94a_rpm)
{
    uint8_t rpm_runtime;
    uint8_t gbc_runtime;
    uint8_t index;
    uint8_t rpm_byte;
    uint8_t map_value;
    uint8_t phase;
    uint8_t rpm_correction;
    uint16_t rpm_product;
    uint8_t minimum;
    uint8_t maximum;
#if defined(OPENJ7_INJECTION_CONVENTION_EOI)
    uint8_t injection_phase_shift;
    uint16_t phase_rpm;
    uint32_t pulse_rpm_product;
#endif
    rpm_runtime = Calibration_Rpm_Runtime(f94a_rpm);
    gbc_runtime = g_gtc_gbc_coordinate;
    index = (uint8_t)(((gbc_runtime + 8u) & 0xF0u)
        | (((rpm_runtime + 8u) & 0xF0u) >> 4));
    rpm_byte = Calibration_Rpm_Quantize_6(f94a_rpm);
    rpm_product = (uint16_t)rpm_byte
        * (uint8_t)Calibration_Scalar_J7_198_korrektsiya_zaderzhki_fazy_pri_10240_ob_min[0];
    if (Start_Is_Cranking() != 0u
            && Sensors_CTP_Phased_Start_Enabled() == 0u) {
        /* J7ESA code_43A4 загружает CODE[0x6061] в FF47 при старте. */
        map_value = (uint8_t)
            Calibration_Scalar_J7_020_faza_vpryska_na_puske[0];
    } else if (g_olt_capture_mode == 7u) {
        volatile OPENJ7_XDATA uint8_t *capture =
            (volatile OPENJ7_XDATA uint8_t *)0xFE00u;

        map_value = capture[index];
    } else {
        map_value = (uint8_t)Map_J7_195_faza_vpryska[index];
    }
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_injection_phase_base = map_value;
#endif

    /* F959 = FF47 + 60 - RPM_1 * 605E (high byte), затем wrap и clamp. */
    rpm_correction = (uint8_t)(rpm_product >> 8);
    phase = (uint8_t)(map_value + 60u);
    if (phase < rpm_correction) {
        phase = (uint8_t)(phase - rpm_correction + 120u);
    } else {
        phase = (uint8_t)(phase - rpm_correction);
    }
    phase = phase < 11u ? (uint8_t)(phase + 109u)
        : (uint8_t)(phase - 11u);
    minimum = (uint8_t)Calibration_Scalar_J7_196_minimalnaya_faza_vpryska[0];
    maximum = (uint8_t)Calibration_Scalar_J7_197_maksimalnaya_faza_vpryska[0];
    if (phase < minimum) {
        phase = minimum;
    } else if (phase > maximum) {
        phase = maximum;
    }
#if defined(OPENJ7_INJECTION_CONVENTION_EOI)
    {
        /*
         * Ширина Compare задана в тиках Timer2. Переводим её в номинальные
         * микросекунды и вычитаем число шестиградусных делений из EOI.
         * RPM ограничен профилем, поэтому произведение помещается в uint32_t.
         */
        /* 0xFFFF * максимум RPM * 6 помещается в uint32_t. */
        phase_rpm = f94a_rpm > OPENJ7_RPM_SCALE_MAX
            ? (uint16_t)OPENJ7_RPM_SCALE_MAX : f94a_rpm;
        phase_rpm = (uint16_t)(phase_rpm * 6u);
        pulse_rpm_product = (uint32_t)g_injector_pulse_ticks * phase_rpm;
        phase_rpm = (uint16_t)(pulse_rpm_product / 1000000UL);
        while (phase_rpm >= 120u) {
            phase_rpm = (uint16_t)(phase_rpm - 120u);
        }
        injection_phase_shift = (uint8_t)phase_rpm;

        phase = phase >= injection_phase_shift
            ? (uint8_t)(phase - injection_phase_shift)
            : (uint8_t)(phase + 120u - injection_phase_shift);
    }
#endif
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_injection_phase_target = phase;
#endif
    Sensors_Update_Phase_Scheduler(phase);
#if defined(ROTARY_ENGINE)
    publish_rotary_fuel();
#endif
}
