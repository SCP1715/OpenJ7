#include "openj7/int6_ignition_slot_c509.h"
#include "openj7/c509_idata_symbols.h"

#include "openj7/int6_ignition_slot.h"

#if defined(__C51__)
#include <REG509.H>
typedef volatile unsigned char idata *openj7_int6_idata_ptr;
static xdata openj7_int6_ignition_slot_input ignition_slot_input;
static xdata openj7_int6_ignition_slot_result ignition_slot_result;
volatile unsigned char idata OPENJ7_INT6_RAM_27 _at_ 0x27;
volatile unsigned char idata OPENJ7_INT6_RAM_2A _at_ 0x2A;
volatile unsigned char idata OPENJ7_INT6_RAM_40 _at_ 0x40;
volatile unsigned char idata OPENJ7_INT6_RAM_42 _at_ 0x42;
volatile unsigned char idata OPENJ7_INT6_RAM_43 _at_ 0x43;
volatile unsigned char idata OPENJ7_INT6_RAM_59 _at_ 0x59;
volatile unsigned char idata OPENJ7_INT6_RAM_7D _at_ 0x7D;
#elif defined(__SDCC_mcs51)
__sfr __at (0x88) TCON;
typedef volatile __idata uint8_t *openj7_int6_idata_ptr;
static __xdata openj7_int6_ignition_slot_input ignition_slot_input;
static __xdata openj7_int6_ignition_slot_result ignition_slot_result;
__idata __at (0x27) volatile uint8_t OPENJ7_INT6_RAM_27;
__idata __at (0x2A) volatile uint8_t OPENJ7_INT6_RAM_2A;
__idata __at (0x40) volatile uint8_t OPENJ7_INT6_RAM_40;
__idata __at (0x42) volatile uint8_t OPENJ7_INT6_RAM_42;
__idata __at (0x43) volatile uint8_t OPENJ7_INT6_RAM_43;
__idata __at (0x59) volatile uint8_t OPENJ7_INT6_RAM_59;
__idata __at (0x7D) volatile uint8_t OPENJ7_INT6_RAM_7D;
#else
#error "int6_ignition_slot_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_ignition_slot_apply_c509(uint8_t event_index)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t lookup_address;
    uint8_t index;
    const openj7_int6_idata_ptr ram_idata =
        (openj7_int6_idata_ptr)0U;

    if (event_index == 8U) {
        lookup_address = (uint8_t)(
            ((uint8_t)((OPENJ7_INT6_RAM_40 ^ 0x02U) << 2)
                | ((OPENJ7_INT6_RAM_40 ^ 0x02U) >> 6)) + 0x80U);
        for (index = 0U; index < 4U; ++index) {
            ignition_slot_input.lookup_values[index] =
                ram_idata[(uint8_t)(lookup_address + index)];
        }
        ignition_slot_input.lookup_values_valid = 1U;
    } else {
        ignition_slot_input.lookup_values_valid = 0U;
    }

    ignition_slot_input.event_index = event_index;
    ignition_slot_input.previous_event_index = OPENJ7_INT6_RAM_42;
    ignition_slot_input.rotation_counter = OPENJ7_INT6_RAM_40;
    ignition_slot_input.ram_90 = ram_idata[0x90U];
    ignition_slot_input.ram_7D = OPENJ7_INT6_RAM_7D;
    ignition_slot_input.flags_27 = OPENJ7_INT6_RAM_27;
    ignition_slot_input.flags_2A = OPENJ7_INT6_RAM_2A;
    ignition_slot_input.flags_28 = OPENJ7_INT6_FLAGS_BYTE;
    ignition_slot_input.timer_control = TCON;
    ignition_slot_input.launch_offset = OPENJ7_INT6_RAM_59;

    if (openj7_int6_ignition_slot_step(&ignition_slot_input,
            &ignition_slot_result) == 0U) {
        return 0U;
    }

    if (ignition_slot_result.ram_90_written != 0U) {
        ram_idata[0x90U] = ignition_slot_result.ram_90;
    }
    if (event_index == 8U) {
        uint8_t index;
        OPENJ7_INT6_RAM_42 = ignition_slot_result.ram_42;
        OPENJ7_INT6_RAM_43 = ignition_slot_result.ram_43;
        OPENJ7_INT6_RAM_2A = ignition_slot_result.flags_2A;
        OPENJ7_INT6_FLAGS_BYTE = ignition_slot_result.flags_28;
        if ((ignition_slot_result.timer_control & 0x02U) != 0U) {
            TCON |= 0x02U;
        }
        for (index = 0U; index < 4U; ++index) {
            ram_idata[(uint8_t)(
                ignition_slot_result.destination_base + index)] =
                ignition_slot_result.ignition_values[index];
        }
    }
    return 1U;
}

uint8_t openj7_int6_ignition_slot_read_scheduler_inputs_c509(
    OPENJ7_XDATA_POINTER(openj7_int6_event_runtime_input) input)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t index;
    const openj7_int6_idata_ptr ram_idata =
        (openj7_int6_idata_ptr)0U;

    if (input == 0) {
        return 0U;
    }
    for (index = 0U; index < 4U; ++index) {
        input->event_indices[index] =
            ram_idata[(uint8_t)(0x10U + (index * 2U))];
        input->event_fractions[index] =
            ram_idata[(uint8_t)(0x11U + (index * 2U))];
    }
    return 1U;
}
