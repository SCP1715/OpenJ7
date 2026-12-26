#include "openj7/calibration_ram_c509.h"
#include "openj7/calibration_ram_grid.h"
#include "openj7/c509_interrupt.h"
#include "openj7/ccu_compare_c509.h"
#include "openj7/ccu_event_schedule.h"
#include "openj7/int6_phase_recovery.h"
#include "openj7/int6_phase_recovery_c509.h"
#include "openj7/int6_event_counter.h"
#include "openj7/int6_event_counter_c509.h"
#include "openj7/int6_phase_compare_c509.h"
#include "openj7/int6_cmu_event_c509.h"
#include "openj7/int6_event_runtime.h"
#include "openj7/int6_event_runtime_c509.h"
#include "openj7/int6_runtime_context.h"
#include "openj7/int6_runtime_context_c509.h"
#include "openj7/int6_common_state.h"
#include "openj7/int6_common_state_c509.h"
#include "openj7/int6_capture_window.h"
#include "openj7/int6_cc1_capture.h"
#include "openj7/int6_cc1_capture_c509.h"
#include "openj7/int6_ignition_slot.h"
#include "openj7/int6_ignition_slot_c509.h"
#include "openj7/int6_knock_sample.h"
#include "openj7/int6_knock_sample_c509.h"
#include "openj7/timer0_event.h"
#include "openj7/timer0_event_c509.h"

#if !defined(__SDCC_mcs51)
#error "This runtime smoke test requires SDCC MCS-51"
#endif

__sfr __at (0xB1) OPENJ7_TEST_SYSCON;
__sfr __at (0x89) OPENJ7_TEST_TMOD;
__sfr __at (0x88) OPENJ7_TEST_TCON;
__sfr __at (0x81) OPENJ7_TEST_SP;
__sfr __at (0xE8) OPENJ7_TEST_P4;
__sfr __at (0xE6) OPENJ7_TEST_CML5;
__sfr __at (0xE7) OPENJ7_TEST_CMH5;
__sfr __at (0xE4) OPENJ7_TEST_CML4;
__sfr __at (0xE5) OPENJ7_TEST_CMH4;
__sfr __at (0xF2) OPENJ7_TEST_CML6;
__sfr __at (0xF3) OPENJ7_TEST_CMH6;
__sfr __at (0x8A) OPENJ7_TEST_TL0;
__sfr __at (0x8C) OPENJ7_TEST_TH0;
__sfr __at (0xF6) OPENJ7_TEST_CMEN;
__sfr __at (0x90) OPENJ7_TEST_P1;
__sfr __at (0xC0) OPENJ7_TEST_IRCON;
__sfr __at (0xC1) OPENJ7_TEST_CCEN;
__sfr __at (0xC6) OPENJ7_TEST_CCL3;
__sfr __at (0xC7) OPENJ7_TEST_CCH3;
__sfr __at (0xD8) OPENJ7_TEST_ADCON0;
__sfr __at (0xD9) OPENJ7_TEST_ADDATH;
__sfr __at (0xDA) OPENJ7_TEST_ADDATL;
__sfr __at (0xDC) OPENJ7_TEST_ADCON1;
__sbit __at (0xAF) OPENJ7_TEST_EAL;
__sbit __at (0x95) OPENJ7_TEST_P1_5;
__sbit __at (0x8C) OPENJ7_TEST_TR0;
__idata __at (0x80) volatile uint8_t OPENJ7_TEST_IDATA_STACK_GUARD[0x80];
__idata __at (0x1F) volatile uint8_t OPENJ7_TEST_BANK3_R7;
__idata __at (0x28) volatile uint8_t OPENJ7_TEST_FLAGS_28;
__idata __at (0x4C) volatile uint8_t OPENJ7_TEST_START_INDEX;
__idata __at (0x4D) volatile uint8_t OPENJ7_TEST_KNOCK_BASE;
__idata __at (0x72) volatile uint8_t OPENJ7_TEST_STOP_INDEX;
__idata __at (0x74) volatile uint8_t OPENJ7_TEST_CAPTURE_LOW;
__idata __at (0x75) volatile uint8_t OPENJ7_TEST_CAPTURE_HIGH;
__idata __at (0x10) volatile uint8_t OPENJ7_TEST_IGNITION_DEST[8];
__idata __at (0x27) volatile uint8_t OPENJ7_TEST_FLAGS_27;
__idata __at (0x2A) volatile uint8_t OPENJ7_TEST_FLAGS_2A;
__idata __at (0x40) volatile uint8_t OPENJ7_TEST_ROTATION_COUNTER;
__idata __at (0x42) volatile uint8_t OPENJ7_TEST_PREVIOUS_EVENT;
__idata __at (0x43) volatile uint8_t OPENJ7_TEST_IGNITION_ROTATION;
__idata __at (0x59) volatile uint8_t OPENJ7_TEST_LAUNCH_OFFSET;
__idata __at (0x7D) volatile uint8_t OPENJ7_TEST_RAM_7D;
__idata __at (0x05) volatile uint8_t OPENJ7_TEST_PHASE;
__idata __at (0x22) volatile uint8_t OPENJ7_TEST_FLAGS_22;
__idata __at (0x25) volatile uint8_t OPENJ7_TEST_FLAGS_25;
__idata __at (0x26) volatile uint8_t OPENJ7_TEST_FLAGS_26;
__idata __at (0x30) volatile uint8_t OPENJ7_TEST_RAM_30;
__idata __at (0x31) volatile uint8_t OPENJ7_TEST_RAM_31;
__idata __at (0x32) volatile uint8_t OPENJ7_TEST_RAM_32;
__idata __at (0x33) volatile uint8_t OPENJ7_TEST_RAM_33;
__idata __at (0x34) volatile uint8_t OPENJ7_TEST_RAM_34;
__idata __at (0x35) volatile uint8_t OPENJ7_TEST_RAM_35;
__idata __at (0x3C) volatile uint8_t OPENJ7_TEST_RAM_3C;
__idata __at (0x3D) volatile uint8_t OPENJ7_TEST_RAM_3D;
__idata __at (0x3E) volatile uint8_t OPENJ7_TEST_RAM_3E;
__idata __at (0x3F) volatile uint8_t OPENJ7_TEST_RAM_3F;
__idata __at (0x41) volatile uint8_t OPENJ7_TEST_RAM_41;
__idata __at (0x56) volatile uint8_t OPENJ7_TEST_RAM_56;
__idata __at (0x68) volatile uint8_t OPENJ7_TEST_RAM_68;
__idata __at (0x7F) volatile uint8_t OPENJ7_TEST_RAM_7F;
__idata __at (0x90) volatile uint8_t OPENJ7_TEST_RAM_90;
__idata __at (0x80) volatile uint8_t OPENJ7_TEST_IGNITION_LOOKUP[16];

static const uint8_t defaults[4] = {3U, 6U, 9U, 12U};
static __xdata openj7_calibration_map map = {
    2U, 4U, defaults, 0UL, 0, 0, 0U, 0U, 0U
};
#define OPENJ7_BYTE_ROW(value) value, value, value, value, value, value, value, value, value, value, value, value, value, value, value, value
#define OPENJ7_BYTE_MAP(value) OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value), OPENJ7_BYTE_ROW(value)
static const uint8_t cycle_primary_map_defaults[256] = {
    OPENJ7_BYTE_MAP(1U)
};
static const uint8_t cycle_secondary_map_defaults[256] = {
    OPENJ7_BYTE_MAP(2U)
};
static const uint8_t cycle_curve_defaults[256] = {
    OPENJ7_BYTE_MAP(255U)
};
#undef OPENJ7_BYTE_MAP
#undef OPENJ7_BYTE_ROW
__xdata __at (0xF990) static openj7_calibration_map cycle_maps[3];
static __xdata openj7_calibration_bank bank;
static __xdata openj7_calibration_segment segment;
static __xdata openj7_cycle_fill_request cycle_fill_request;
static __xdata openj7_cycle_fill_result cycle_fill_result;
static __xdata openj7_cycle_fill_inputs cycle_fill_sensor_input = {
    0U, 0x80U, 0x34U, 0xC0U, 0x48U
};
static __xdata openj7_cycle_fill_lookup cycle_fill_lookup;
static __xdata openj7_cycle_fill_samples cycle_fill_code_values;
static __xdata openj7_cycle_fill_coordinates cycle_fill_coordinates;
static __xdata uint8_t patch = 42U;
static __xdata uint8_t readback;
static __xdata uint16_t generation;
static __xdata openj7_int6_phase_state phase_state;
static __xdata openj7_int6_phase_entry phase_entry;
static __xdata openj7_int6_phase_entry_result phase_entry_result;
static __xdata openj7_int6_phase_interval_result phase_interval_result;
static __xdata openj7_int6_phase_decision phase_decision;
static __xdata openj7_int6_phase_machine_result phase_machine_result;
static __xdata openj7_int6_event_counter_result event_counter_result;
static __xdata openj7_int6_common_state common_state = {
    0U, 3U, 0x08U, 0U, 0U,
    0x11U, 0x22U, 0x33U, 0U, 0U, 0U,
    3U, 1U, 5U, 7U, 2U, 0U, 0x44U, 0U
};
static __xdata openj7_int6_common_state common_state_result;
static __xdata openj7_int6_capture_window_result capture_window_result;
static __xdata openj7_int6_cc1_capture_result cc1_capture_result;
static __xdata openj7_int6_ignition_slot_result ignition_slot_result;
static __xdata openj7_int6_ignition_slot_input ignition_slot_input;
static __xdata openj7_int6_knock_sample_result knock_sample_result;
static const uint8_t ignition_lookup_values[4] = {
    0x30U, 0x11U, 0x3BU, 0x22U
};
static const uint8_t ccu_event_indices[4] = {
    0x21U, 0x32U, 0x43U, 0x54U
};
static const uint8_t ccu_event_fractions[4] = {
    0x80U, 0x40U, 0x20U, 0x10U
};
static __xdata openj7_ccu_event_plan ccu_event_plan_result;
__xdata __at (0xFA00) openj7_int6_event_runtime_input
    int6_event_runtime_input;
__xdata __at (0xFA22) openj7_int6_event_runtime_result
    int6_event_runtime_result;
__xdata __at (0xFB00) static openj7_int6_runtime_context
    int6_runtime_context;
typedef char openj7_int6_runtime_context_fits_before_ring[
    sizeof(int6_runtime_context) <= 0x500U ? 1 : -1];
static __xdata openj7_int6_common_state int6_common_state_seed;
static __xdata uint8_t compare_sfr_state_ok;
static __xdata uint8_t phase_recovery_sfr_state_ok;
static __xdata uint8_t phase_recovery_mapped_state_restored;

__xdata __at (0xF9CF) volatile uint8_t openj7_c509_ram_runtime_result;
__xdata __at (0xF9F8) volatile uint8_t openj7_cycle_fill_ram_runtime_result;
__xdata __at (0xF9F9) volatile uint8_t openj7_cycle_fill_ram_status;
__xdata __at (0xF9FA) volatile uint8_t openj7_cycle_fill_ram_value_low;
__xdata __at (0xF9FB) volatile uint8_t openj7_cycle_fill_ram_value_high;
__xdata __at (0xF9D0) volatile uint8_t openj7_timer_smoke_result;
__xdata __at (0xF9D1) volatile uint8_t openj7_c509_int6_probe_count;
__xdata __at (0xF9D2) volatile uint8_t openj7_phase_recovery_result;
__xdata __at (0xF9D3) volatile uint8_t openj7_phase_sfr_test;
__xdata __at (0xF9D4) volatile uint8_t openj7_compare_sfr_test;
__xdata __at (0xF9D5) volatile uint8_t openj7_idata_stack_guard_ok;
__xdata __at (0xF9D6) volatile uint8_t openj7_idata_stack_highwater;
__xdata __at (0xF9D7) volatile uint8_t openj7_cc1_capture_sfr_test;
__xdata __at (0xF9D8) volatile uint8_t openj7_int6_vector_smoke_result;
__xdata __at (0xF9D9) volatile uint8_t openj7_int6_runtime_test_ok;
__xdata __at (0xF9EE) volatile uint8_t openj7_int6_runtime_test_stage;
__xdata __at (0xF9DA) volatile uint8_t openj7_main_stack_mark;
__xdata __at (0xF9DB) volatile uint8_t openj7_cycle_fill_coordinates_stack_mark;
__xdata __at (0xF9DC) volatile uint8_t openj7_cycle_fill_ram_stack_mark;
__xdata __at (0xF9DD) volatile uint8_t OPENJ7_TEST_CC1_XRAM_RING[14];
__xdata __at (0xF9EB) volatile uint8_t OPENJ7_TEST_CC1_XRAM_POINTER;
__xdata __at (0xF9EC) volatile uint8_t openj7_cycle_fill_sp_before;
__xdata __at (0xF9ED) volatile uint8_t openj7_cycle_fill_sp_after;
/* Значение SP должно пережить вызовы функций, использующих R7. */
__xdata __at (0xF9EF) static volatile uint8_t openj7_test_saved_sp;
static __xdata volatile uint8_t openj7_int6_probe_saved_r7;
static __xdata volatile uint8_t initialized_xdata_probe = 0xA5U;

static void openj7_c509_int6_probe_step(void) __using(3)
{
    uint8_t phase_ok;

    /* Сохраняем регистр через XDATA, чтобы тест не расходовал стек ISR. */
    openj7_int6_probe_saved_r7 = OPENJ7_TEST_BANK3_R7;
    ++openj7_c509_int6_probe_count;
    phase_ok = (uint8_t)(
        openj7_int6_phase_step(&phase_entry, 100U, 0U, 0U,
            &phase_machine_result) != 0U
        && phase_machine_result.transition
            == OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE
        && phase_machine_result.decision.entry.phase == 1U
        && phase_machine_result.previous_compare == 1U);
    OPENJ7_TEST_CCEN = 0xFFU;
    OPENJ7_TEST_P1 = 0U;
    OPENJ7_TEST_CCL3 = 0x10U;
    OPENJ7_TEST_CCH3 = 0x20U;
    OPENJ7_TEST_IRCON = 0xFFU;
    OPENJ7_TEST_EAL = 1;
    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_CMEN = 0xFFU;
    openj7_int6_vector_smoke_result = (uint8_t)(phase_ok != 0U
        && openj7_int6_event_counter_follow_phase(&phase_machine_result,
            0x38U, 0U, 0U, &event_counter_result) != 0U
        && event_counter_result.route == OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        && event_counter_result.event_slot == 0x39U
        && event_counter_result.dispatch_index == 0x1BU
        && event_counter_result.compare_enable_clear_mask == 0xC0U
        && event_counter_result.compare_enable_set_mask == 0x80U
        && event_counter_result.port1_set_mask == 0x08U
        && event_counter_result.clear_ircon0_5 != 0U
        && event_counter_result.add_interval_to_compare != 0U
        && openj7_int6_event_counter_apply_c509(&event_counter_result,
            100U) != 0U
        && OPENJ7_TEST_CCEN == 0xBFU
        && OPENJ7_TEST_P1 == 0x08U
        && OPENJ7_TEST_CCL3 == 0x74U
        && OPENJ7_TEST_CCH3 == 0x20U
        && OPENJ7_TEST_IRCON == 0xDFU
        && OPENJ7_TEST_EAL != 0U
        && openj7_int6_phase_compare_c509_apply(0x1234U, 0x5678U)
            != 0U
        && OPENJ7_TEST_SYSCON == 0U
        && OPENJ7_TEST_CMEN == 0xFFU
        && OPENJ7_TEST_CML6 == 0x34U
        && OPENJ7_TEST_CMH6 == 0x12U
        && OPENJ7_TEST_CML5 == 0x78U
        && OPENJ7_TEST_CMH5 == 0x56U
        && (OPENJ7_TEST_P4 & 0x60U) == 0x60U
        && OPENJ7_TEST_EAL != 0U);

    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_EAL = 1;
    OPENJ7_TEST_CMEN = 0xA5U;
    OPENJ7_TEST_P4 = 0x05U;
    openj7_int6_vector_smoke_result = (uint8_t)(
        openj7_int6_event_counter_step(OPENJ7_INT6_EVENT_MODE_COMPARE,
            0x3AU, 0U, 0U, 0U, 0U, 0U, 0U,
            &event_counter_result) != 0U
        && event_counter_result.route == OPENJ7_INT6_EVENT_ROUTE_RESYNC
        && openj7_int6_event_counter_apply_c509(&event_counter_result,
            0U) != 0U
        && OPENJ7_TEST_CMEN == 0xF5U
        && OPENJ7_TEST_P4 == 0xF5U
        && OPENJ7_TEST_SYSCON == 0U
        && OPENJ7_TEST_EAL != 0U
        && openj7_int6_event_counter_step(
            OPENJ7_INT6_EVENT_MODE_PHASE_FOUR_INIT, 0x38U, 7U, 2U, 4U,
            0U, 0U, 0U, &event_counter_result) != 0U
        && event_counter_result.route == OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT
        && openj7_int6_event_counter_apply_c509(&event_counter_result,
            0U) != 0U
        && OPENJ7_TEST_CMEN == 0xF5U
        && OPENJ7_TEST_P4 == 0xF5U);

    OPENJ7_TEST_SYSCON = 0x10U;
    OPENJ7_TEST_EAL = 0;
    OPENJ7_TEST_CMEN = 0xA5U;
    OPENJ7_TEST_P4 = 0x05U;
    openj7_int6_vector_smoke_result = (uint8_t)(
        openj7_int6_vector_smoke_result != 0U
        && openj7_int6_event_counter_step(OPENJ7_INT6_EVENT_MODE_COMPARE,
            0x3AU, 0U, 0U, 0U, 0U, 0U, 0U,
            &event_counter_result) != 0U
        && openj7_int6_event_counter_apply_c509(&event_counter_result,
            0U) != 0U
        && OPENJ7_TEST_CMEN == 0xF5U
        && OPENJ7_TEST_P4 == 0xF5U
        && OPENJ7_TEST_SYSCON == 0x10U
        && OPENJ7_TEST_EAL == 0U);

    OPENJ7_TEST_SYSCON = 0x10U;
    OPENJ7_TEST_EAL = 0;
    if (openj7_int6_phase_compare_c509_apply(0xABCDU, 0xEF01U) == 0U
        || OPENJ7_TEST_SYSCON != 0x10U || OPENJ7_TEST_EAL != 0U) {
        openj7_int6_vector_smoke_result = 0U;
    }
    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_EAL = 1;
    int6_event_runtime_input.phase_entry.current_compare = 100U;
    int6_event_runtime_input.phase_entry.previous_compare = 0U;
    int6_event_runtime_input.phase_entry.phase = 0U;
    int6_event_runtime_input.phase_entry.flags_26 = 0U;
    int6_event_runtime_input.phase_entry.shared_path_active = 0U;
    int6_event_runtime_input.phase_entry.phase_gate_active = 1U;
    int6_event_runtime_input.interval = 100U;
    int6_event_runtime_input.flags_25 = 0U;
    int6_event_runtime_input.flags_27 = 0U;
    int6_event_runtime_input.event_slot = 0x38U;
    int6_event_runtime_input.dispatch_index = 0U;
    int6_event_runtime_input.rotation_counter = 0U;
    int6_event_runtime_input.flags_22 = 0U;
    int6_event_runtime_input.hardware_5 = 0U;
    int6_event_runtime_input.port1 = 0U;
    int6_event_runtime_input.event_indices[0] = 0x1BU;
    int6_event_runtime_input.event_indices[1] = 0xFFU;
    int6_event_runtime_input.event_indices[2] = 0xFFU;
    int6_event_runtime_input.event_indices[3] = 0xFFU;
    int6_event_runtime_input.event_fractions[0] = 0x80U;
    int6_event_runtime_input.event_fractions[1] = 0U;
    int6_event_runtime_input.event_fractions[2] = 0U;
    int6_event_runtime_input.event_fractions[3] = 0U;
    int6_event_runtime_input.output_mode = 3U;
    int6_event_runtime_input.option_0d_5 = 0U;
    int6_event_runtime_input.flag_2a_2 = 0U;
    int6_event_runtime_input.flag_68 = 1U;
    int6_event_runtime_input.base_count = 0x1000U;
    int6_event_runtime_input.event_interval = 0x0200U;
    OPENJ7_TEST_CCEN = 0xFFU;
    OPENJ7_TEST_P1 = 0U;
    OPENJ7_TEST_CCL3 = 0U;
    OPENJ7_TEST_CCH3 = 0x10U;
    OPENJ7_TEST_IRCON = 0xFFU;
    OPENJ7_TEST_CMEN = 0U;
    OPENJ7_TEST_P4 = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[0] = 0x1BU;
    OPENJ7_TEST_IGNITION_DEST[1] = 0x80U;
    OPENJ7_TEST_IGNITION_DEST[2] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[3] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[4] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[5] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[6] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[7] = 0xFFU;
    openj7_int6_runtime_test_ok = (uint8_t)(
        openj7_int6_event_runtime_step(&int6_event_runtime_input,
            &int6_event_runtime_result) != 0U
        && int6_event_runtime_result.has_ccu_plan != 0U
        && int6_event_runtime_result.ccu_plan.action_count == 1U
        && int6_event_runtime_result.ccu_plan.actions[0]
            .writes[0].compare_value == 0x1200U
        && openj7_int6_event_runtime_apply_prefix_c509(
            &int6_event_runtime_result, 0x0200U) != 0U
        && OPENJ7_TEST_CCEN == 0xBFU
        && OPENJ7_TEST_P1 == 0x08U
        && OPENJ7_TEST_CCL3 == 0U
        && OPENJ7_TEST_CCH3 == 0x12U
        && OPENJ7_TEST_IRCON == 0xDFU
        && OPENJ7_TEST_CMEN == 0U
        && OPENJ7_TEST_P4 == 0xFFU
        && openj7_int6_event_runtime_apply_schedule_c509(
            &int6_event_runtime_result) != 0U
        && OPENJ7_TEST_CMEN == 0x10U
        && OPENJ7_TEST_CML4 == 0U
        && OPENJ7_TEST_CMH4 == 0x12U
        && OPENJ7_TEST_P4 == 0xEFU
        && OPENJ7_TEST_EAL != 0U);

    int6_event_runtime_input.event_slot = 0x3AU;
    OPENJ7_TEST_SYSCON = 0x10U;
    OPENJ7_TEST_EAL = 0;
    OPENJ7_TEST_CMEN = 0xA5U;
    OPENJ7_TEST_P4 = 0x05U;
    openj7_int6_runtime_test_ok = (uint8_t)(
        openj7_int6_runtime_test_ok != 0U
        && openj7_int6_event_runtime_step(&int6_event_runtime_input,
            &int6_event_runtime_result) != 0U
        && int6_event_runtime_result.counter.route
            == OPENJ7_INT6_EVENT_ROUTE_RESYNC
        && int6_event_runtime_result.has_ccu_plan == 0U
        && openj7_int6_event_runtime_apply_c509(
            &int6_event_runtime_result, 0U) != 0U
        && OPENJ7_TEST_CMEN == 0xF5U
        && OPENJ7_TEST_P4 == 0xF5U
        && OPENJ7_TEST_SYSCON == 0x10U
        && OPENJ7_TEST_EAL == 0U);

    int6_event_runtime_input.phase_entry.previous_compare = 0U;
    int6_event_runtime_input.phase_entry.phase = 0U;
    int6_event_runtime_input.phase_entry.flags_26 = 0U;
    int6_event_runtime_input.phase_entry.phase_gate_active = 1U;
    int6_event_runtime_input.flags_25 = 0U;
    int6_event_runtime_input.flags_27 = 0U;
    int6_event_runtime_input.event_slot = 0x38U;
    int6_event_runtime_input.dispatch_index = 0U;
    int6_event_runtime_input.rotation_counter = 0U;
    OPENJ7_TEST_SYSCON = 0U;
    /* The software LCALL emulates INT6 entry, where global interrupts are off. */
    OPENJ7_TEST_EAL = 0;
    OPENJ7_TEST_CCEN = 0xFFU;
    OPENJ7_TEST_P1 = 0U;
    OPENJ7_TEST_CCL3 = 100U;
    OPENJ7_TEST_CCH3 = 0U;
    OPENJ7_TEST_IRCON = 0xFFU;
    OPENJ7_TEST_CMEN = 0U;
    OPENJ7_TEST_P4 = 0xFFU;
    OPENJ7_TEST_FLAGS_28 = 0x80U;
    OPENJ7_TEST_FLAGS_27 = 0U;
    OPENJ7_TEST_FLAGS_2A = 0U;
    OPENJ7_TEST_ROTATION_COUNTER = 0U;
    OPENJ7_TEST_PHASE = 0U;
    OPENJ7_TEST_FLAGS_22 = 0U;
    OPENJ7_TEST_FLAGS_25 = 0U;
    OPENJ7_TEST_FLAGS_26 = 0U;
    OPENJ7_TEST_RAM_30 = 0U;
    OPENJ7_TEST_RAM_31 = 0U;
    OPENJ7_TEST_RAM_32 = 0U;
    OPENJ7_TEST_RAM_33 = 0U;
    OPENJ7_TEST_RAM_34 = 0U;
    OPENJ7_TEST_RAM_35 = 0U;
    OPENJ7_TEST_RAM_3C = 0U;
    OPENJ7_TEST_RAM_3D = 0U;
    OPENJ7_TEST_RAM_3E = 0U;
    OPENJ7_TEST_RAM_3F = 0U;
    OPENJ7_TEST_RAM_41 = 0U;
    OPENJ7_TEST_RAM_56 = 0U;
    OPENJ7_TEST_RAM_68 = 1U;
    OPENJ7_TEST_RAM_7F = 0U;
    int6_event_runtime_input.event_slot = 5U;
    int6_event_runtime_input.dispatch_index = 0U;
    openj7_int6_runtime_test_stage = 0x10U;
    if (openj7_int6_runtime_test_ok != 0U
        && openj7_int6_runtime_context_init(&int6_runtime_context,
            &int6_event_runtime_input) != 0U) {
        openj7_int6_runtime_test_stage = 0x11U;
        if (openj7_int6_runtime_context_configure_common(
                &int6_runtime_context, &int6_common_state_seed, 0U,
                0xB0U, 0U, 1U) != 0U) {
            openj7_int6_runtime_test_stage = 0x12U;
            if (openj7_int6_runtime_context_configure_knock_adc(
                    &int6_runtime_context, 1U) != 0U) {
                /* Копирование common-состояния использует банк 0, где
                 * IDATA 0x05 совпадает с R5; задаём фазу после настройки. */
                OPENJ7_TEST_PHASE = 0U;
                openj7_int6_runtime_test_stage = 0x13U;
                if (openj7_int6_runtime_context_service_c509(
                        &int6_runtime_context) != 0U) {
                    openj7_int6_runtime_test_stage = 0x14U;
                    openj7_int6_runtime_test_ok = (uint8_t)(
                        int6_runtime_context.state.phase_entry
                            .previous_compare == 100U
                        && int6_runtime_context.state.phase_entry.phase == 1U
                        && int6_runtime_context.state.event_slot == 6U
                        && int6_runtime_context.state.dispatch_index == 6U
                        && int6_runtime_context.pending == 0U
                        && OPENJ7_TEST_EAL == 0U);
                    if (openj7_int6_runtime_test_ok != 0U) {
                        openj7_int6_runtime_test_stage = 0x15U;
                    }
                }
            }
        }
    }

    int6_runtime_context.state.phase_entry.phase_gate_active = 0U;
    OPENJ7_TEST_SYSCON = 0x10U;
    OPENJ7_TEST_EAL = 0;
    OPENJ7_TEST_CMEN = 0xA5U;
    OPENJ7_TEST_P4 = 0x05U;
    openj7_int6_runtime_test_ok = (uint8_t)(
        openj7_int6_runtime_test_ok != 0U
        && openj7_int6_runtime_context_service_c509(&int6_runtime_context)
            != 0U
        && int6_runtime_context.state.phase_entry.phase == 0U
        && int6_runtime_context.state.phase_entry.previous_compare == 100U
        && int6_runtime_context.state.phase_entry.flags_26 == 0x20U
        && OPENJ7_TEST_CMEN == 0xF5U
        && OPENJ7_TEST_P4 == 0xF5U
        && OPENJ7_TEST_SYSCON == 0x10U
        && OPENJ7_TEST_EAL == 0U);
    if (openj7_int6_runtime_test_ok != 0U) {
        openj7_int6_runtime_test_stage = 0x15U;
    }

    OPENJ7_TEST_BANK3_R7 = openj7_int6_probe_saved_r7;
    ++OPENJ7_TEST_BANK3_R7;
}

void openj7_c509_int6_probe(void) OPENJ7_INT6_ISR
{
    openj7_c509_int6_probe_step();
}

int main(void)
{
    openj7_calibration_status status;
    uint8_t start_actions;
    uint8_t capture_actions;
    uint8_t start_output;
    uint8_t idata_index;
    uint8_t cycle_fill_direct_ok;

    openj7_main_stack_mark = 0xFFU;
    openj7_cycle_fill_coordinates_stack_mark = 0xFFU;
    openj7_cycle_fill_ram_stack_mark = 0xFFU;
    openj7_cycle_fill_sp_before = 0xFFU;
    openj7_cycle_fill_sp_after = 0xFFU;
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        OPENJ7_TEST_IDATA_STACK_GUARD[idata_index] =
            (uint8_t)(idata_index ^ 0x5AU);
    }

    compare_sfr_state_ok = (uint8_t)(
        openj7_ccu_compare_c509_program(3U, 0x1234U) == 0U
        && OPENJ7_TEST_SYSCON == 0U && OPENJ7_TEST_EAL == 0U);
    if (compare_sfr_state_ok != 0U
        && openj7_ccu_compare_c509_program(4U, 0x1234U) != 0U
        && OPENJ7_TEST_SYSCON == 0U && OPENJ7_TEST_EAL == 0U) {
        OPENJ7_TEST_SYSCON |= 0x10U;
        OPENJ7_TEST_EAL = 1;
        if (openj7_ccu_compare_c509_program(5U, 0x5678U) != 0U
            && OPENJ7_TEST_SYSCON == 0x10U && OPENJ7_TEST_EAL != 0U) {
            compare_sfr_state_ok = 1U;
        } else {
            compare_sfr_state_ok = 0U;
        }
        OPENJ7_TEST_EAL = 0;
        OPENJ7_TEST_SYSCON &= (uint8_t)~0x10U;
    } else {
        compare_sfr_state_ok = 0U;
    }

    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_EAL = 0;
    phase_state.phase = 4U;
    phase_state.flags_26 = 0xFFU;
    OPENJ7_TEST_CMEN = 0x05U;
    OPENJ7_TEST_P4 = 0x0FU;
    phase_recovery_sfr_state_ok = openj7_int6_recover_phase_c509(
        &phase_state);
    phase_recovery_sfr_state_ok = (uint8_t)(
        phase_recovery_sfr_state_ok != 0U
        && phase_state.phase == 0U && phase_state.flags_26 == 0xF3U
        && phase_state.compare_enable == 0xF5U
        && phase_state.port4_latch == 0xFFU
        && OPENJ7_TEST_CMEN == 0xF5U
        && OPENJ7_TEST_P4 == 0xFFU
        && OPENJ7_TEST_SYSCON == 0U && OPENJ7_TEST_EAL == 0U);

    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_CMEN = 0x0AU;
    OPENJ7_TEST_P4 = 0x0AU;
    phase_state.phase = 0xAAU;
    phase_state.flags_26 = 0x0CU;
    OPENJ7_TEST_SYSCON = 0x10U;
    OPENJ7_TEST_EAL = 1;
    phase_recovery_sfr_state_ok = (uint8_t)(
        phase_recovery_sfr_state_ok != 0U
        && openj7_int6_recover_phase_c509(&phase_state) != 0U);
    phase_recovery_mapped_state_restored = (uint8_t)(
        OPENJ7_TEST_SYSCON == 0x10U && OPENJ7_TEST_EAL != 0U);
    OPENJ7_TEST_SYSCON = 0U;
    phase_recovery_sfr_state_ok = (uint8_t)(phase_recovery_sfr_state_ok != 0U
        && phase_recovery_mapped_state_restored != 0U
        && phase_state.phase == 0U && phase_state.flags_26 == 0x20U
        && phase_state.compare_enable == 0xFAU
        && phase_state.port4_latch == 0xFAU
        && OPENJ7_TEST_CMEN == 0xFAU
        && OPENJ7_TEST_P4 == 0xFAU && OPENJ7_TEST_EAL != 0U);
    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_EAL = 0;
    openj7_phase_sfr_test = phase_recovery_sfr_state_ok;
    openj7_compare_sfr_test = compare_sfr_state_ok;

    status = (OPENJ7_TEST_SYSCON == 0U && OPENJ7_TEST_EAL == 0U
        && initialized_xdata_probe == 0xA5U)
        ? OPENJ7_CALIBRATION_OK : OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    if (status == OPENJ7_CALIBRATION_OK) {
        status = openj7_calibration_ram_c509_init(&bank, &map, 1U);
    }
    if (status == OPENJ7_CALIBRATION_OK) {
        status = openj7_calibration_capture(&bank, map.id);
    }
    if (status == OPENJ7_CALIBRATION_OK && OPENJ7_TEST_EAL == 0U) {
        OPENJ7_TEST_EAL = 1;
        status = openj7_calibration_write(&bank, map.id, 2U, &patch, 1U,
            &generation);
    } else {
        status = OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    segment.offset = 2U;
    segment.length = 1U;
    segment.destination = &readback;
    if (status == OPENJ7_CALIBRATION_OK && OPENJ7_TEST_EAL != 0U) {
        status = openj7_calibration_readv(&bank, map.id, &segment, 1U,
            &generation);
    } else {
        status = OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    openj7_c509_ram_runtime_result = (uint8_t)(
        status == OPENJ7_CALIBRATION_OK
        && OPENJ7_TEST_EAL != 0U
        && readback == patch
        && defaults[2] == 9U
        && generation == 1U);

    cycle_maps[0].id = 0x76EFU;
    cycle_maps[0].size = 256U;
    cycle_maps[0].nonvolatile_defaults = cycle_primary_map_defaults;
    cycle_maps[0].nonvolatile_address = 0UL;
    cycle_maps[0].read_nonvolatile = 0;
    cycle_maps[0].read_context = 0;
    cycle_maps[1].id = 0x75EFU;
    cycle_maps[1].size = 256U;
    cycle_maps[1].nonvolatile_defaults = cycle_secondary_map_defaults;
    cycle_maps[1].nonvolatile_address = 0UL;
    cycle_maps[1].read_nonvolatile = 0;
    cycle_maps[1].read_context = 0;
    cycle_maps[2].id = 0x63ACU;
    cycle_maps[2].size = 256U;
    cycle_maps[2].nonvolatile_defaults = cycle_curve_defaults;
    cycle_maps[2].nonvolatile_address = 0UL;
    cycle_maps[2].read_nonvolatile = 0;
    cycle_maps[2].read_context = 0;
    status = openj7_calibration_ram_c509_init(&bank, cycle_maps, 3U);
    if (status == OPENJ7_CALIBRATION_OK) {
        status = openj7_calibration_capture(&bank, 0x76EFU);
    }
    if (status == OPENJ7_CALIBRATION_OK) {
        status = openj7_calibration_capture(&bank, 0x75EFU);
    }
    if (status == OPENJ7_CALIBRATION_OK) {
        status = openj7_calibration_capture(&bank, 0x63ACU);
    }
    cycle_fill_request.primary_map_id = 0x76EFU;
    cycle_fill_request.secondary_map_id = 0x75EFU;
    cycle_fill_request.correction_curve_id = 0x63ACU;
    cycle_fill_request.packed_load_coordinate = 0x23U;
    cycle_fill_request.mode_gate_set = 0U;
    cycle_fill_request.multiplier = 0U;
    cycle_fill_request.correction_curve_index = 0x40U;
    cycle_fill_request.correction_curve_fraction = 0x80U;
    cycle_fill_request.table_control_byte = 0U;
    cycle_fill_request.state_slot_a = 0U;
    cycle_fill_request.state_slot_b = 0U;
    cycle_fill_request.state_slot_c_low = 0U;
    cycle_fill_request.state_slot_c_high = 0U;
    cycle_fill_result.cycle_fill = 0U;
    cycle_fill_result.generation_76ef = 0U;
    cycle_fill_result.generation_75ef = 0U;
    cycle_fill_result.generation_curve = 0U;
    if (status == OPENJ7_CALIBRATION_OK) {
        status = (openj7_calibration_status)
            openj7_calibration_ram_cycle_fill_calculate(&bank,
                &cycle_fill_request, &cycle_fill_result);
    }
    cycle_fill_direct_ok = (uint8_t)(
        status == OPENJ7_CALIBRATION_OK
        && cycle_fill_result.cycle_fill == 71U);
    openj7_cycle_fill_sp_before = OPENJ7_TEST_SP;
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        OPENJ7_TEST_IDATA_STACK_GUARD[idata_index] =
            (uint8_t)(idata_index ^ 0x5AU);
    }
    if (status == OPENJ7_CALIBRATION_OK) {
        if (openj7_cycle_fill_coordinates_from_inputs(&cycle_fill_sensor_input,
                &cycle_fill_lookup) == OPENJ7_CALIBRATION_OK
            && cycle_fill_lookup.load_index == 0x39U) {
            openj7_main_stack_mark = 0x7FU;
            for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
                if (OPENJ7_TEST_IDATA_STACK_GUARD[idata_index]
                    != (uint8_t)(idata_index ^ 0x5AU)) {
                    openj7_main_stack_mark = (uint8_t)(0x80U + idata_index);
                }
            }
            for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
                OPENJ7_TEST_IDATA_STACK_GUARD[idata_index] =
                    (uint8_t)(idata_index ^ 0x5AU);
            }
            cycle_fill_code_values.curve_lower = 0x39U;
            cycle_fill_code_values.curve_upper = 0x39U;
            cycle_fill_code_values.packed_load_coordinate = 0x23U;
            status = (openj7_calibration_status)
                openj7_cycle_fill_coordinates_from_samples(&cycle_fill_lookup,
                    &cycle_fill_code_values, &cycle_fill_coordinates);
        } else {
            status = OPENJ7_CALIBRATION_INVALID_ARGUMENT;
        }
        openj7_cycle_fill_coordinates_stack_mark = 0x7FU;
        for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
            if (OPENJ7_TEST_IDATA_STACK_GUARD[idata_index]
                != (uint8_t)(idata_index ^ 0x5AU)) {
                openj7_cycle_fill_coordinates_stack_mark =
                    (uint8_t)(0x80U + idata_index);
            }
        }
        for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
            OPENJ7_TEST_IDATA_STACK_GUARD[idata_index] =
                (uint8_t)(idata_index ^ 0x5AU);
        }
        if (status == OPENJ7_CALIBRATION_OK) {
            cycle_fill_request.packed_load_coordinate =
                cycle_fill_coordinates.packed_load_coordinate;
            cycle_fill_request.correction_curve_index =
                cycle_fill_coordinates.curve_index;
            cycle_fill_request.correction_curve_fraction =
                cycle_fill_coordinates.curve_fraction;
            status = (openj7_calibration_status)
                openj7_calibration_ram_cycle_fill_calculate(&bank,
                    &cycle_fill_request, &cycle_fill_result);
        }
    }
    openj7_cycle_fill_ram_stack_mark = 0x7FU;
    openj7_cycle_fill_sp_after = OPENJ7_TEST_SP;
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        if (OPENJ7_TEST_IDATA_STACK_GUARD[idata_index]
            != (uint8_t)(idata_index ^ 0x5AU)) {
            openj7_cycle_fill_ram_stack_mark =
                (uint8_t)(0x80U + idata_index);
        }
    }
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        OPENJ7_TEST_IDATA_STACK_GUARD[idata_index] =
            (uint8_t)(idata_index ^ 0x5AU);
    }
    openj7_cycle_fill_ram_status = (uint8_t)status;
    openj7_cycle_fill_ram_value_low =
        (uint8_t)cycle_fill_result.cycle_fill;
    openj7_cycle_fill_ram_value_high =
        (uint8_t)(cycle_fill_result.cycle_fill >> 8U);
    openj7_cycle_fill_ram_runtime_result = (uint8_t)(
        cycle_fill_direct_ok != 0U
        && status == OPENJ7_CALIBRATION_OK
        && cycle_fill_result.cycle_fill == 71U
        && cycle_fill_result.generation_76ef == 0U
        && cycle_fill_result.generation_75ef == 0U
        && cycle_fill_result.generation_curve == 0U);

    openj7_timer0_event_c509_initialize();
    phase_state.phase = 4U;
    phase_state.flags_26 = 0xFFU;
    phase_state.compare_enable = 0x05U;
    phase_state.port4_latch = 0x0FU;
    openj7_phase_recovery_result = openj7_int6_recover_phase(&phase_state);
    phase_entry.current_compare = 1U;
    phase_entry.previous_compare = 0xFFFFU;
    phase_entry.phase = 0U;
    phase_entry.flags_26 = 0x0CU;
    phase_entry.shared_path_active = 0U;
    phase_entry.phase_gate_active = 1U;
    openj7_timer_smoke_result = 1U;
    OPENJ7_TEST_FLAGS_28 = 0x80U;
    OPENJ7_TEST_P1_5 = 1;
    OPENJ7_TEST_START_INDEX = 0x12U;
    OPENJ7_TEST_STOP_INDEX = 0x27U;
    start_actions = openj7_timer0_event_c509_dispatch(0x12U, 0);
    start_output = OPENJ7_TEST_P1_5 != 0;
    OPENJ7_TEST_TL0 = 0x34U;
    OPENJ7_TEST_TH0 = 0x12U;
    capture_actions = openj7_timer0_event_c509_dispatch(0x27U,
        &generation);
    openj7_timer_smoke_result = (uint8_t)(
        openj7_timer_smoke_result != 0U
        && OPENJ7_TEST_TMOD == 0x15U
        && start_actions == OPENJ7_TIMER0_EVENT_START
        && start_output != 0U
        && capture_actions == OPENJ7_TIMER0_EVENT_CAPTURE
        && OPENJ7_TEST_P1_5 != 0
        && OPENJ7_TEST_TR0 == 0U
        && OPENJ7_TEST_CAPTURE_LOW == 0x34U
        && OPENJ7_TEST_CAPTURE_HIGH == 0x12U
        && compare_sfr_state_ok != 0U
        && phase_recovery_sfr_state_ok != 0U
        && compare_sfr_state_ok != 0U
        && generation == 0x1234U
        && openj7_phase_recovery_result == 1U
        && phase_state.phase == 0U
        && phase_state.flags_26 == 0xF3U
        && phase_state.compare_enable == 0xF5U
        && phase_state.port4_latch == 0xFFU
        && openj7_int6_phase_entry_select(&phase_entry,
            &phase_entry_result) != 0U
        && phase_entry_result.path == OPENJ7_INT6_PHASE_PATH_ADVANCE
        && phase_entry_result.compare_delta == 2U
        && phase_entry_result.previous_compare == 1U
        && phase_entry_result.phase == 1U
        && phase_entry_result.flags_26 == 0x2CU
        && openj7_int6_phase_interval_select(2U, 150U, 100U,
            &phase_interval_result.action,
            &phase_interval_result.phase) != 0U
        && phase_interval_result.action
            == OPENJ7_INT6_PHASE_INTERVAL_SET_THREE
        && phase_interval_result.phase == 3U
        && openj7_int6_phase_interval_select(4U, 50U, 100U,
            &phase_interval_result.action,
            &phase_interval_result.phase) != 0U
        && phase_interval_result.action
            == OPENJ7_INT6_PHASE_INTERVAL_FOUR_TRACK
        && phase_interval_result.phase == 4U
        && openj7_int6_phase_decision_select(&phase_entry, 100U,
            &phase_decision) != 0U
        && phase_decision.entry.path
            == OPENJ7_INT6_PHASE_PATH_ADVANCE
        && phase_decision.entry.phase == 1U
        && phase_decision.interval_action
            == OPENJ7_INT6_PHASE_INTERVAL_INVALID
        && openj7_int6_phase_step(&phase_entry, 100U, 0U, 0U,
            &phase_machine_result) != 0U
        && phase_machine_result.transition
            == OPENJ7_INT6_PHASE_TRANSITION_SCHEDULE
        && phase_machine_result.decision.entry.phase == 1U
        && phase_machine_result.previous_compare == 1U
        && phase_machine_result.flags_26 == 0x2CU);

    phase_machine_result.transition =
        OPENJ7_INT6_PHASE_TRANSITION_PHASE_FOUR_COMPARE;
    phase_machine_result.decision.entry.phase = 4U;
    phase_machine_result.flags_27 = 0x04U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_counter_follow_phase(&phase_machine_result,
            0x38U, 0U, 1U, &event_counter_result) != 0U
        && event_counter_result.route == OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        && event_counter_result.event_slot == 0x39U
        && event_counter_result.dispatch_index == 0x1BU
        && event_counter_result.flags_27 == 0x0AU);

    OPENJ7_TEST_CCEN = 0xFFU;
    OPENJ7_TEST_P1 = 0U;
    OPENJ7_TEST_CCL3 = 0xFFU;
    OPENJ7_TEST_CCH3 = 0x10U;
    OPENJ7_TEST_IRCON = 0xFFU;
    OPENJ7_TEST_EAL = 1;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_counter_apply_c509(&event_counter_result,
            0x0102U) != 0U
        && OPENJ7_TEST_CCEN == 0xBFU
        && OPENJ7_TEST_P1 == 0x08U
        && OPENJ7_TEST_CCL3 == 0x01U
        && OPENJ7_TEST_CCH3 == 0x12U
        && OPENJ7_TEST_IRCON == 0xDFU
        && OPENJ7_TEST_EAL != 0U);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_counter_reset_input(1U, 0x04U, 0U, 1U,
            2U, &event_counter_result) != 0U
        && (event_counter_result.flags_22 & 0x10U) != 0U
        && event_counter_result.rotation_counter == 2U);
    OPENJ7_TEST_TCON = 0x40U;
    OPENJ7_TEST_EAL = 1;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_common_state_step_c509(&common_state,
            &common_state_result) != 0U
        && common_state_result.flags_26 == 0x38U
        && common_state_result.ram_34 == 0x11U
        && common_state_result.ram_41 == 1U
        && common_state_result.ram_3C == 5U
        && OPENJ7_TEST_TCON == 0x42U
        && OPENJ7_TEST_EAL != 0U);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_capture_window_step(0x34U, 0x12U, 0xA0U, 1U, 4U,
            &capture_window_result) != 0U
        && capture_window_result.previous_compare_low == 0x34U
        && capture_window_result.previous_compare_high == 0x12U
        && capture_window_result.flags_26 == 0xA4U
        && capture_window_result.window_index == 1U);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_cc1_capture_plan(0U, 0x04U, 0x1000U, 0x0FFFU,
            0xBCU, &cc1_capture_result) != 0U
        && cc1_capture_result.compare_delta == 1U
        && cc1_capture_result.ring_pointer == 0xB0U
        && cc1_capture_result.internal_ring_address == 0xB0U
        && cc1_capture_result.internal_pointer_address == 0xBEU
        && cc1_capture_result.ring_address == 0xF9DDU
        && cc1_capture_result.ring_pointer_address == 0xF9EBU
        && cc1_capture_result.flags_28_set_mask == 0x40U);
    OPENJ7_TEST_FLAGS_28 = 0U;
    openj7_cc1_capture_sfr_test = (uint8_t)(
        openj7_timer_smoke_result != 0U
        && openj7_int6_cc1_capture_apply_c509(&cc1_capture_result) != 0U
        && OPENJ7_TEST_CC1_XRAM_RING[0] == 1U
        && OPENJ7_TEST_CC1_XRAM_RING[1] == 0U
        && OPENJ7_TEST_CC1_XRAM_POINTER == 0xB0U
        && OPENJ7_TEST_FLAGS_28 == 0x40U
        && OPENJ7_TEST_EAL != 0U);
    OPENJ7_TEST_CCL3 = 0x20U;
    OPENJ7_TEST_CCH3 = 0x10U;
    openj7_cc1_capture_sfr_test = (uint8_t)(
        openj7_cc1_capture_sfr_test != 0U
        && openj7_int6_cc1_capture_live_c509(0U, 0x04U, 0x1010U,
            0xB0U, &cc1_capture_result) != 0U
        && cc1_capture_result.compare_delta == 0x0010U
        && cc1_capture_result.ring_pointer == 0xB2U
        && OPENJ7_TEST_CC1_XRAM_RING[2] == 0x10U
        && OPENJ7_TEST_CC1_XRAM_RING[3] == 0U
        && OPENJ7_TEST_CC1_XRAM_POINTER == 0xB2U);
    cc1_capture_result.internal_ring_address = 0xBEU;
    openj7_cc1_capture_sfr_test = (uint8_t)(openj7_cc1_capture_sfr_test != 0U
        && openj7_int6_cc1_capture_apply_c509(&cc1_capture_result) == 0U
        && OPENJ7_TEST_CC1_XRAM_RING[0] == 1U);
    cc1_capture_result.internal_ring_address = 0xB0U;
    cc1_capture_result.ring_pointer = 0xB0U;
    cc1_capture_result.ring_address = 0xF9DDU;
    cc1_capture_result.data_low = 1U;
    cc1_capture_result.data_high = 0U;
    OPENJ7_TEST_EAL = 0U;
    openj7_cc1_capture_sfr_test = (uint8_t)(openj7_cc1_capture_sfr_test != 0U
        && openj7_int6_cc1_capture_apply_c509(&cc1_capture_result) != 0U
        && OPENJ7_TEST_CC1_XRAM_RING[0] == 1U
        && OPENJ7_TEST_EAL == 0U);
    ignition_slot_input.lookup_values[0] = ignition_lookup_values[0];
    ignition_slot_input.lookup_values[1] = ignition_lookup_values[1];
    ignition_slot_input.lookup_values[2] = ignition_lookup_values[2];
    ignition_slot_input.lookup_values[3] = ignition_lookup_values[3];
    ignition_slot_input.event_index = 8U;
    ignition_slot_input.previous_event_index = 3U;
    ignition_slot_input.rotation_counter = 1U;
    ignition_slot_input.ram_90 = 0U;
    ignition_slot_input.ram_7D = 5U;
    ignition_slot_input.flags_27 = 0x20U;
    ignition_slot_input.flags_2A = 0xA1U;
    ignition_slot_input.flags_28 = 0x20U;
    ignition_slot_input.timer_control = 0x40U;
    ignition_slot_input.launch_offset = 0x20U;
    ignition_slot_input.lookup_values_valid = 1U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_ignition_slot_step(&ignition_slot_input,
            &ignition_slot_result) != 0U
        && ignition_slot_result.ram_42 == 0x13U
        && ignition_slot_result.lookup_address == 0x8CU
        && ignition_slot_result.destination_base == 0x10U
        && ignition_slot_result.ignition_values[0] == 0x30U
        && ignition_slot_result.ignition_values[3] == 0x22U);
    OPENJ7_TEST_FLAGS_27 = 0x60U;
    OPENJ7_TEST_FLAGS_28 = 0x20U;
    OPENJ7_TEST_FLAGS_2A = 0xA1U;
    OPENJ7_TEST_ROTATION_COUNTER = 1U;
    OPENJ7_TEST_PREVIOUS_EVENT = 3U;
    OPENJ7_TEST_IGNITION_ROTATION = 0U;
    OPENJ7_TEST_RAM_7D = 5U;
    OPENJ7_TEST_LAUNCH_OFFSET = 0x20U;
    OPENJ7_TEST_TCON = 0x40U;
    OPENJ7_TEST_IGNITION_LOOKUP[0x0CU] = 0x30U;
    OPENJ7_TEST_IGNITION_LOOKUP[0x0DU] = 0x11U;
    OPENJ7_TEST_IGNITION_LOOKUP[0x0EU] = 0x3BU;
    OPENJ7_TEST_IGNITION_LOOKUP[0x0FU] = 0x22U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_ignition_slot_apply_c509(8U) != 0U
        && OPENJ7_TEST_PREVIOUS_EVENT == 0x13U
        && OPENJ7_TEST_IGNITION_ROTATION == 1U
        && OPENJ7_TEST_FLAGS_2A == 0xA5U
        && OPENJ7_TEST_FLAGS_28 == 0x24U
        && OPENJ7_TEST_TCON == 0x42U
        && OPENJ7_TEST_IGNITION_DEST[0] == 0x14U
        && OPENJ7_TEST_IGNITION_DEST[1] == 0x11U
        && OPENJ7_TEST_IGNITION_DEST[2] == 0x1FU
        && OPENJ7_TEST_IGNITION_DEST[3] == 0x22U);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_knock_sample_step(6U, 1U, 0x20U, 0x44U,
            0x80U, 0x10U, 0U, &knock_sample_result) != 0U
        && knock_sample_result.adc_started != 0U
        && knock_sample_result.flags_28 == 0x28U
        && knock_sample_result.adc_channel == 7U
        && knock_sample_result.knock_low == 0x70U
        && knock_sample_result.carry_out == 0U);
    OPENJ7_TEST_ADCON0 = 0U;
    OPENJ7_TEST_ADDATH = 0x80U;
    OPENJ7_TEST_ADCON1 = 0U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_knock_sample_c509(6U, 1U, 0x20U, 0x44U,
            0x10U, 100U, &knock_sample_result) != 0U
        && OPENJ7_TEST_ADCON1 == 0x07U
        && OPENJ7_TEST_ADDATL == 0U
        && knock_sample_result.adc_started != 0U
        && knock_sample_result.flags_28 == 0x28U
        && knock_sample_result.adc_channel == 7U
        && knock_sample_result.knock_low == 0x70U
        && knock_sample_result.carry_out == 0U);
    OPENJ7_TEST_ADCON0 = 0x10U;
    OPENJ7_TEST_ADCON1 = 0x55U;
    knock_sample_result.knock_low = 0xA5U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_knock_sample_c509(6U, 1U, 0x20U, 0x44U,
            0x10U, 100U, &knock_sample_result) == 0U
        && OPENJ7_TEST_ADCON1 == 0x07U
        && OPENJ7_TEST_ADDATL == 0U
        && knock_sample_result.knock_low == 0xA5U);
    openj7_test_saved_sp = OPENJ7_TEST_SP;
    /* Match the OpenJ7 stack boundary for this isolated route-state fixture. */
    OPENJ7_TEST_SP = 0x90U;
    OPENJ7_TEST_FLAGS_28 = 0x80U;
    OPENJ7_TEST_P1_5 = 0U;
    OPENJ7_TEST_START_INDEX = 0x12U;
    OPENJ7_TEST_STOP_INDEX = 0x27U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_route_c509_dispatch(0x12U, 100U, 0)
            == OPENJ7_INT6_ROUTE_P1_5_KNOCK
        && OPENJ7_TEST_P1_5 != 0U
        && OPENJ7_TEST_TR0 == 0U);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_route_c509_dispatch(0x27U, 100U, 0)
            == OPENJ7_INT6_ROUTE_P1_5_KNOCK
        && OPENJ7_TEST_P1_5 == 0U
        && OPENJ7_TEST_TR0 == 0U);
    OPENJ7_TEST_ADCON0 = 0U;
    OPENJ7_TEST_ADDATH = 0x80U;
    OPENJ7_TEST_ADCON1 = 0U;
    OPENJ7_TEST_FLAGS_28 = 0x80U;
    OPENJ7_TEST_CAPTURE_LOW = 0x44U;
    OPENJ7_TEST_CAPTURE_HIGH = 0xA5U;
    OPENJ7_TEST_KNOCK_BASE = 0x10U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_route_c509_dispatch(6U, 100U, 0)
            == OPENJ7_INT6_ROUTE_P1_5_KNOCK
        && OPENJ7_TEST_ADCON1 == 0x07U
        && OPENJ7_TEST_ADDATL == 0U
        && OPENJ7_TEST_FLAGS_28 == 0x88U
        && OPENJ7_TEST_CAPTURE_LOW == 0x70U
        && OPENJ7_TEST_CAPTURE_HIGH == 0U);
    OPENJ7_TEST_FLAGS_28 = 0U;
    OPENJ7_TEST_P1_5 = 1U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_route_c509_dispatch(0x12U, 100U, 0)
            == OPENJ7_INT6_ROUTE_TIMER0
        && OPENJ7_TEST_TR0 != 0U
        && OPENJ7_TEST_P1_5 != 0U);
    OPENJ7_TEST_TL0 = 0x78U;
    OPENJ7_TEST_TH0 = 0x56U;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_event_route_c509_dispatch(0x27U, 100U,
            &generation) == OPENJ7_INT6_ROUTE_TIMER0
        && OPENJ7_TEST_TR0 == 0U
        && OPENJ7_TEST_P1_5 != 0U
        && generation == 0x5678U);
    OPENJ7_TEST_SP = openj7_test_saved_sp;
    OPENJ7_TEST_P4 = 0xFFU;
    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_EAL = 1;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_ccu_event_plan_build(0x21U, ccu_event_indices, 3U,
            0U, 0U, 1U, 0x1000U, 0x1234U, ccu_event_fractions,
            &ccu_event_plan_result) != 0U
        && ccu_event_plan_result.action_count == 1U
        && ccu_event_plan_result.actions[0].writes[0].channel == 4U
        && openj7_ccu_compare_c509_apply_plan(&ccu_event_plan_result) != 0U
        && OPENJ7_TEST_P4 == 0xEFU
        && OPENJ7_TEST_EAL != 0U && OPENJ7_TEST_SYSCON == 0U);
    OPENJ7_TEST_CMEN = 0xFFU;
    OPENJ7_TEST_P4 = 0xFFU;
    OPENJ7_TEST_SYSCON = 0U;
    OPENJ7_TEST_EAL = 1;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_int6_cmu_event_apply_c509(&ccu_event_plan_result) != 0U
        && OPENJ7_TEST_CMEN == 0xFFU
        && OPENJ7_TEST_CMH4 == 0x22U
        && OPENJ7_TEST_CML4 == 0x34U
        && OPENJ7_TEST_P4 == 0xEFU
        && OPENJ7_TEST_SYSCON == 0U
        && OPENJ7_TEST_EAL != 0U);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_ccu_event_plan_build(0x32U, ccu_event_indices, 0U,
            0U, 0U, 0U, 0x1000U, 0x1234U, ccu_event_fractions,
            &ccu_event_plan_result) != 0U
        && openj7_ccu_compare_c509_apply_plan(&ccu_event_plan_result) != 0U
        && OPENJ7_TEST_P4 == 0xFFU
        && OPENJ7_TEST_EAL != 0U && OPENJ7_TEST_SYSCON == 0U);
    OPENJ7_TEST_P4 = 0xFFU;
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_ccu_event_plan_build(0x43U, ccu_event_indices, 2U,
            1U, 0U, 1U, 0x1000U, 0x1234U, ccu_event_fractions,
            &ccu_event_plan_result) != 0U
        && ccu_event_plan_result.action_count == 1U
        && ccu_event_plan_result.actions[0].write_count == 1U
        && ccu_event_plan_result.actions[0].writes[0].channel == 5U
        && ccu_event_plan_result.actions[0].port4_clear_mask == 0x20U
        && openj7_ccu_compare_c509_apply_plan(&ccu_event_plan_result) != 0U
        && OPENJ7_TEST_P4 == 0xDFU);
    openj7_timer_smoke_result = (uint8_t)(openj7_timer_smoke_result != 0U
        && openj7_ccu_event_plan_build(0x43U, ccu_event_indices, 0U,
            1U, 0U, 0U, 0x1000U, 0x1234U, ccu_event_fractions,
            &ccu_event_plan_result) != 0U
        && ccu_event_plan_result.action_count == 0U);
    openj7_idata_stack_highwater = 0x7FU;
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        if (OPENJ7_TEST_IDATA_STACK_GUARD[idata_index]
            != (uint8_t)(idata_index ^ 0x5AU)) {
            openj7_idata_stack_highwater = (uint8_t)(0x80U + idata_index);
        }
    }
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        OPENJ7_TEST_IDATA_STACK_GUARD[idata_index] =
            (uint8_t)(idata_index ^ 0x5AU);
    }
    openj7_idata_stack_highwater = 0x7FU;
    OPENJ7_TEST_IGNITION_DEST[0] = 0x1BU;
    OPENJ7_TEST_IGNITION_DEST[1] = 0x80U;
    OPENJ7_TEST_IGNITION_DEST[2] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[3] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[4] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[5] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[6] = 0xFFU;
    OPENJ7_TEST_IGNITION_DEST[7] = 0xFFU;
    OPENJ7_TEST_ADCON0 = 0U;
    OPENJ7_TEST_ADDATH = 0x50U;
    OPENJ7_TEST_ADCON1 = 0U;
    OPENJ7_TEST_BANK3_R7 = 0x55U;
    openj7_c509_int6_probe_count = 0U;
    openj7_int6_vector_smoke_result = 0U;
    openj7_test_saved_sp = OPENJ7_TEST_SP;
    /* Стек ISR должен начинаться выше фиксированных тестовых регистров IDATA. */
    OPENJ7_TEST_SP = 0x90U;
    __asm
        lcall 0x006b
    __endasm;
    OPENJ7_TEST_SP = openj7_test_saved_sp;
    openj7_int6_vector_smoke_result = (uint8_t)(
        openj7_c509_int6_probe_count == 1U
        && openj7_int6_vector_smoke_result != 0U
        && OPENJ7_TEST_BANK3_R7 == 0x56U);
    openj7_idata_stack_highwater = 0x7FU;
    for (idata_index = 0U; idata_index < 0x80U; ++idata_index) {
        if (OPENJ7_TEST_IDATA_STACK_GUARD[idata_index]
            != (uint8_t)(idata_index ^ 0x5AU)) {
            openj7_idata_stack_highwater = (uint8_t)(0x80U + idata_index);
        }
    }
    openj7_idata_stack_guard_ok =
        (uint8_t)(openj7_idata_stack_highwater <= 0xEFU);
    OPENJ7_TEST_SYSCON = 0U;
    return (openj7_c509_ram_runtime_result != 0U
        && openj7_cycle_fill_ram_runtime_result != 0U
        && openj7_timer_smoke_result != 0U
        && openj7_idata_stack_guard_ok != 0U
        && openj7_int6_vector_smoke_result != 0U) ? 0 : 1;
}

