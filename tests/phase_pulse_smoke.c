#define OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS

#include "calibration.h"
#include "calibration_data.h"
#include "fuel.h"

OPENJ7_XDATA volatile Fuel_Injection_Inputs injector_inputs;
OPENJ7_BIT volatile g_injector_inputs_valid;
OPENJ7_BIT volatile g_idle_mode_active;
OPENJ7_XDATA volatile uint16_t g_injector_pulse_ticks;
OPENJ7_XDATA volatile uint16_t g_injector_deadline;
OPENJ7_XDATA volatile uint16_t g_injector_final_value;
OPENJ7_XDATA volatile uint16_t g_injector_static_scaled_value;
OPENJ7_XDATA volatile uint8_t g_injector_voltage_addition;
OPENJ7_XDATA volatile uint8_t g_injector_a071_value;
OPENJ7_XDATA volatile uint8_t g_injection_phase_base;
OPENJ7_XDATA volatile uint8_t g_injection_phase_target;

uint8_t g_gtc_gbc_coordinate;
OPENJ7_XDATA volatile uint8_t g_olt_capture_mode;

uint16_t HAL_Timer2_Get(void);
OPENJ7_BIT Sensors_CTP_Phased_Start_Enabled(void);
OPENJ7_BIT Start_Is_Cranking(void);
void Sensors_Update_Phase_Scheduler(uint8_t phase_target);

static uint8_t scheduled_phase;

#include "../src/fuel_injector_pulse.inc"
#include "../src/fuel_injector_static_scale.inc"
#include "../src/fuel_injection_phase.inc"

uint16_t HAL_Timer2_Get(void)
{
    return 0x1234u;
}

OPENJ7_BIT Sensors_CTP_Phased_Start_Enabled(void)
{
    return 1;
}

OPENJ7_BIT Start_Is_Cranking(void)
{
    return 0;
}

void Sensors_Update_Phase_Scheduler(uint8_t phase_target)
{
    scheduled_phase = phase_target;
}

static uint8_t run_pulse_case(uint16_t request, uint8_t rpm_q4,
    uint8_t gbc_q4, uint8_t paired, uint16_t expected_final,
    uint16_t expected_ticks)
{
    injector_inputs.request_before_static_scale = request;
    injector_inputs.rpm_q4 = rpm_q4;
    injector_inputs.gbc_q4 = gbc_q4;
    injector_inputs.voltage_q4 = 0x80u;
    injector_inputs.paired_mode = paired;
    injector_inputs.injector_disabled = 0u;
    g_injector_inputs_valid = 1u;
    g_idle_mode_active = 0u;

    if (calculate_injector_pulse() == 0u
            || g_injector_final_value != expected_final
            || g_injector_pulse_ticks != expected_ticks
            || g_injector_deadline != (uint16_t)(0x1234u + expected_ticks)) {
        return 0u;
    }
    return 1u;
}

#if !defined(__SDCC)
static uint8_t pulse_test_seen[256];
static uint8_t pulse_test_x[256];
static uint8_t pulse_test_y[256];

static uint8_t pulse_test_reference_map(uint8_t x_q4, uint8_t y_q4)
{
    uint8_t x_index = (uint8_t)(x_q4 >> 4);
    uint8_t y_index = (uint8_t)(y_q4 >> 4);
    uint8_t x_fraction = (uint8_t)(x_q4 & 0x0Fu);
    uint8_t y_fraction = (uint8_t)(y_q4 & 0x0Fu);
    uint16_t base = (uint16_t)y_index * 16u + x_index;
    uint32_t weighted = (uint32_t)
        Map_Injector_Pressure_Surface_16x16[base]
        * (16u - x_fraction) * (16u - y_fraction);

    if (x_fraction != 0u) {
        weighted += (uint32_t)
            Map_Injector_Pressure_Surface_16x16[base + 1u]
            * x_fraction * (16u - y_fraction);
    }
    if (y_fraction != 0u) {
        weighted += (uint32_t)
            Map_Injector_Pressure_Surface_16x16[base + 16u]
            * (16u - x_fraction) * y_fraction;
        if (x_fraction != 0u) {
            weighted += (uint32_t)
                Map_Injector_Pressure_Surface_16x16[base + 17u]
                * x_fraction * y_fraction;
        }
    }
    return (uint8_t)(weighted >> 8);
}

static uint8_t pulse_test_reference_voltage(uint8_t voltage_q4)
{
    uint8_t index = (uint8_t)(voltage_q4 >> 4);
    uint8_t fraction = (uint8_t)((voltage_q4 & 0x0Fu) << 4);
    uint8_t base = Map_Injector_Voltage_Correction_16[index];
    uint8_t next;
    uint32_t adjustment;

    if (fraction == 0u) {
        return base;
    }
    next = Map_Injector_Voltage_Correction_16[index + 1u];
    if (next >= base) {
        adjustment = ((uint32_t)(next - base) * fraction + 128u) >> 8;
        return (uint8_t)(base + adjustment);
    }
    adjustment = ((uint32_t)(base - next) * fraction) >> 8;
    return (uint8_t)(base - adjustment);
}

static uint16_t pulse_test_reference(uint16_t request, uint8_t a071,
    uint8_t voltage_q4, uint8_t paired, uint16_t *static_value,
    uint8_t *voltage_addition)
{
    uint16_t initial_factor =
        Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska[0];
    uint16_t static_coefficient =
        (uint16_t)Calibration_Injector_Static_Coefficient_Bytes[0]
        | ((uint16_t)Calibration_Injector_Static_Coefficient_Bytes[1] << 8);
    uint16_t minimum =
        (uint16_t)Calibration_Injector_Minimum_Time_Bytes[0]
        | ((uint16_t)Calibration_Injector_Minimum_Time_Bytes[1] << 8);
    uint16_t index = (uint16_t)(a071 >> 3);
    uint16_t weight = (uint16_t)((a071 & 0x07u) << 5);
    uint16_t next = index == 31u
        ? Map_Injector_Pressure_Surface_16x16[0]
        : Map_Injector_Time_Correction_32[index + 1u];
    uint32_t corrected;
    uint32_t weighted_factor =
        (uint32_t)(256u - weight) * Map_Injector_Time_Correction_32[index]
        + (uint32_t)weight * next;
    uint16_t factor = (uint16_t)(weighted_factor >> 8);
    uint16_t value;

    if (paired != 0u) {
        request >>= 1;
    }
    corrected = ((uint32_t)request * (uint8_t)(initial_factor ^ 0x80u)) >> 8;
    if ((initial_factor & 0x80u) != 0u) {
        corrected += request;
        if (corrected > 0xFFFFu) {
            corrected = 0xFFFFu;
        }
    }
    value = (uint16_t)(((uint32_t)corrected * static_coefficient) >> 16);
    *static_value = value;
    value = (uint16_t)(((uint32_t)value * factor) >> 8);
    *voltage_addition = pulse_test_reference_voltage(voltage_q4);
    value = (uint16_t)(value + *voltage_addition);
    if (paired != 0u) {
        value = (uint16_t)(value + Calibration_Injector_Paired_Addition[0]);
    }
    if (value < minimum) {
        value = minimum;
    }
    return value > 0xBFFFu ? 0xBFFFu : value;
}

static uint16_t pulse_test_request(uint8_t index)
{
    switch (index) {
    case 0u:
        return 0u;
    case 1u:
        return 1u;
    case 2u:
        return 127u;
    case 3u:
        return 628u;
    case 4u:
        return 5000u;
    case 5u:
        return 0x4000u;
    default:
        return 0xFFFFu;
    }
}

static uint8_t run_exhaustive_pulse_table(void)
{
    uint16_t x;
    uint16_t y;
    uint16_t voltage;
    uint16_t unique_count = 0u;
    uint16_t request_index;
    uint16_t raw_index;
    uint8_t paired;

    for (raw_index = 0u; raw_index < 256u; ++raw_index) {
        pulse_test_seen[raw_index] = 0u;
    }
    for (y = 0u; y <= 0xF0u; ++y) {
        for (x = 0u; x <= 0xF0u; ++x) {
            uint8_t expected = pulse_test_reference_map((uint8_t)x,
                (uint8_t)y);
            uint8_t actual = 0u;

            if (Calibration_Map16_Sample(Map_Injector_Pressure_Surface_16x16,
                    (uint8_t)x, (uint8_t)y, &actual) == 0u
                    || actual != expected) {
                return 1u;
            }
            if (pulse_test_seen[expected] == 0u) {
                pulse_test_seen[expected] = 1u;
                pulse_test_x[expected] = (uint8_t)x;
                pulse_test_y[expected] = (uint8_t)y;
                ++unique_count;
            }
        }
    }
    if (unique_count != 235u) {
        return 2u;
    }
    for (raw_index = 0u; raw_index <= 234u; ++raw_index) {
        if (pulse_test_seen[raw_index] == 0u) {
            return 2u;
        }
    }

    for (raw_index = 0u; raw_index < 256u; ++raw_index) {
        if (pulse_test_seen[raw_index] == 0u) {
            continue;
        }
        for (voltage = 0u; voltage <= 0xF0u; ++voltage) {
            for (paired = 0u; paired <= 1u; ++paired) {
                for (request_index = 0u; request_index < 7u; ++request_index) {
                    uint16_t request = pulse_test_request((uint8_t)request_index);
                    uint16_t expected_static;
                    uint8_t expected_voltage;
                    uint16_t expected_final = pulse_test_reference(request,
                        (uint8_t)raw_index, (uint8_t)voltage, paired,
                        &expected_static, &expected_voltage);
                    uint16_t expected_ticks = (uint16_t)(expected_final
                        + expected_final / 3u);

                    injector_inputs.request_before_static_scale = request;
                    injector_inputs.rpm_q4 = pulse_test_x[raw_index];
                    injector_inputs.gbc_q4 = pulse_test_y[raw_index];
                    injector_inputs.voltage_q4 = (uint8_t)voltage;
                    injector_inputs.paired_mode = paired;
                    injector_inputs.injector_disabled = 0u;
                    g_injector_inputs_valid = 1u;
                    g_idle_mode_active = 0u;
                    if (calculate_injector_pulse() == 0u
                            || g_injector_a071_value != (uint8_t)raw_index
                            || g_injector_static_scaled_value != expected_static
                            || g_injector_voltage_addition != expected_voltage
                            || g_injector_final_value != expected_final
                            || g_injector_pulse_ticks != expected_ticks
                            || g_injector_deadline
                                != (uint16_t)(0x1234u + expected_ticks)) {
                        return 3u;
                    }
                }
            }
        }
    }
    return 0u;
}
#endif

int main(void)
{
    uint8_t expected_phase;

    if (run_pulse_case(127u, 0u, 0xEFu, 0u, 160u, 213u) == 0u
            || run_pulse_case(127u, 0u, 0xEFu, 1u, 150u, 200u) == 0u
            || run_pulse_case(628u, 0x50u, 0x80u, 0u, 505u, 673u) == 0u
            || run_pulse_case(628u, 0x50u, 0x80u, 1u, 312u, 416u) == 0u
            || run_pulse_case(0x4000u, 0x57u, 0x86u, 0u,
                0x2CE5u, 15324u) == 0u
            || run_pulse_case(0x4000u, 0x57u, 0x86u, 1u,
                0x16AEu, 7741u) == 0u) {
        return 1;
    }

#if !defined(__SDCC)
    if (run_exhaustive_pulse_table() != 0u) {
        return 4;
    }
#endif

    if (run_pulse_case(628u, 0x50u, 0x80u, 0u, 505u, 673u) == 0u) {
        return 2;
    }
    g_gtc_gbc_coordinate = 0x80u;
    g_olt_capture_mode = 0u;
    g_injector_pulse_ticks = 0u;
    Fuel_Update_Injection_Phase(3000u);
    expected_phase = g_injection_phase_target;
    g_injector_pulse_ticks = 673u;
    Fuel_Update_Injection_Phase(3000u);
#if defined(OPENJ7_INJECTION_CONVENTION_EOI)
    expected_phase = expected_phase >= 12u
        ? (uint8_t)(expected_phase - 12u)
        : (uint8_t)(expected_phase + 108u);
#endif
    if (g_injection_phase_target != expected_phase
            || scheduled_phase != expected_phase) {
        return 3;
    }

    return 0;
}
