#include "openj7/int6_runtime_context_c509.h"

#if !defined(__SDCC_mcs51)
#error "This runtime smoke test requires SDCC MCS-51"
#endif

__sfr __at (0xB1) TEST_SYSCON;
__sfr __at (0x81) TEST_SP;
__sfr __at (0x88) TEST_TCON;
__sfr __at (0x90) TEST_P1;
__sfr __at (0xC0) TEST_IRCON;
__sfr __at (0xC1) TEST_CCEN;
__sfr __at (0xC6) TEST_CCL3;
__sfr __at (0xC7) TEST_CCH3;
__sfr __at (0xE4) TEST_CML4;
__sfr __at (0xE5) TEST_CMH4;
__sfr __at (0xE8) TEST_P4;
__sfr __at (0xF6) TEST_CMEN;
__sbit __at (0xAF) TEST_EAL;

__idata __at (0x10) volatile uint8_t test_ignition_slots[8];
__idata __at (0x80) volatile uint8_t test_ignition_lookup[16];

extern __idata volatile uint8_t OPENJ7_INT6_RAM_27;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_28;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_2A;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_40;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_42;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_43;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_59;
extern __idata volatile uint8_t OPENJ7_INT6_RAM_7D;

static __xdata openj7_int6_runtime_context runtime_context;
static __xdata openj7_int6_event_runtime_input initial_input;
static __xdata openj7_int6_common_state common_seed;
static __xdata uint8_t test_index;
static __xdata uint8_t guards_intact;
static __xdata uint8_t run_ok;
__idata __at (0xF0) volatile uint8_t test_stack_guard[16];
__xdata __at (0xF9F0) volatile uint8_t test_result[3];

void main(void)
{
    for (test_index = 0U; test_index < 16U; ++test_index) {
        test_stack_guard[test_index] = 0xA5U;
    }
    OPENJ7_INT6_RAM_27 = 0x60U;
    OPENJ7_INT6_RAM_28 = 0x20U;
    OPENJ7_INT6_RAM_2A = 0xA1U;
    OPENJ7_INT6_RAM_40 = 1U;
    OPENJ7_INT6_RAM_42 = 3U;
    OPENJ7_INT6_RAM_43 = 0U;
    OPENJ7_INT6_RAM_59 = 0x20U;
    OPENJ7_INT6_RAM_7D = 5U;
    test_ignition_lookup[0x0CU] = 0x30U;
    test_ignition_lookup[0x0DU] = 0x11U;
    test_ignition_lookup[0x0EU] = 0x3BU;
    test_ignition_lookup[0x0FU] = 0x22U;
    test_ignition_slots[4] = 0xA4U;
    test_ignition_slots[5] = 0xA5U;
    test_ignition_slots[6] = 0xA6U;
    test_ignition_slots[7] = 0xA7U;

    initial_input.phase_entry.current_compare = 100U;
    initial_input.phase_entry.previous_compare = 0U;
    initial_input.phase_entry.phase = 0U;
    initial_input.phase_entry.flags_26 = 0U;
    initial_input.phase_entry.shared_path_active = 0U;
    initial_input.phase_entry.phase_gate_active = 1U;
    initial_input.interval = 100U;
    initial_input.flags_25 = 0U;
    initial_input.flags_27 = 0U;
    initial_input.event_slot = 7U;
    initial_input.dispatch_index = 0U;
    initial_input.rotation_counter = 0U;
    initial_input.flags_22 = 0U;
    initial_input.hardware_5 = 0U;
    initial_input.port1 = 0U;
    initial_input.event_indices[0] = 0xFFU;
    initial_input.event_indices[1] = 0xFFU;
    initial_input.event_indices[2] = 0xFFU;
    initial_input.event_indices[3] = 0xFFU;
    initial_input.event_fractions[0] = 0U;
    initial_input.event_fractions[1] = 0U;
    initial_input.event_fractions[2] = 0U;
    initial_input.event_fractions[3] = 0U;
    initial_input.output_mode = 3U;
    initial_input.option_0d_5 = 0U;
    initial_input.flag_2a_2 = 0U;
    initial_input.flag_68 = 1U;
    initial_input.base_count = 0x1000U;
    initial_input.event_interval = 0x0200U;

    common_seed.r5 = 0U;
    common_seed.r7 = 0U;
    common_seed.flags_26 = 0U;
    common_seed.flags_28 = 0U;
    common_seed.timer_control = 0U;
    common_seed.ram_30 = 0U;
    common_seed.ram_31 = 0U;
    common_seed.ram_32 = 0U;
    common_seed.ram_33 = 0U;
    common_seed.ram_34 = 0U;
    common_seed.ram_35 = 0U;
    common_seed.ram_3C = 0U;
    common_seed.ram_3D = 0U;
    common_seed.ram_3E = 0U;
    common_seed.ram_3F = 0U;
    common_seed.ram_40 = 0U;
    common_seed.ram_41 = 0U;
    common_seed.ram_56 = 0U;
    common_seed.ram_7F = 0U;

    TEST_SYSCON = 0U;
    TEST_EAL = 1U;
    TEST_TCON = 0x40U;
    TEST_P1 = 0U;
    TEST_P4 = 0xFFU;
    TEST_CCEN = 0xFFU;
    TEST_CCL3 = 100U;
    TEST_CCH3 = 0U;
    TEST_IRCON = 0xFFU;
    TEST_CMEN = 0U;
    TEST_CML4 = 0U;
    TEST_CMH4 = 0U;

    run_ok = (uint8_t)(
        openj7_int6_runtime_context_init(&runtime_context,
            &initial_input) != 0U
        && openj7_int6_runtime_context_configure_common(&runtime_context,
            &common_seed, 0U, 0xB0U, 0U, 1U) != 0U
        && openj7_int6_runtime_context_service_c509(&runtime_context) != 0U
        && runtime_context.pending == 0U
        && runtime_context.state.event_slot == 8U
        && runtime_context.state.dispatch_index == 8U
        && runtime_context.pending_result.has_ccu_plan != 0U
        && runtime_context.pending_result.ccu_plan.action_count == 0U
        && test_ignition_slots[0] == 0x14U
        && test_ignition_slots[1] == 0x11U
        && test_ignition_slots[2] == 0x1FU
        && test_ignition_slots[3] == 0x22U
        && test_ignition_slots[4] == 0xA4U
        && test_ignition_slots[5] == 0xA5U
        && test_ignition_slots[6] == 0xA6U
        && test_ignition_slots[7] == 0xA7U
        && runtime_context.pending_input.event_indices[0] == 0x14U
        && runtime_context.pending_input.event_fractions[0] == 0x11U
        && runtime_context.pending_input.event_indices[1] == 0x1FU
        && runtime_context.pending_input.event_fractions[1] == 0x22U
        && TEST_TCON == 0x42U
        && TEST_EAL != 0U);
    test_result[0] = run_ok;
    test_result[2] = TEST_SP;
    guards_intact = 1U;
    for (test_index = 0U; test_index < 16U; ++test_index) {
        if (test_stack_guard[test_index] != 0xA5U) {
            guards_intact = 0U;
        }
    }
    test_result[1] = guards_intact;
}
