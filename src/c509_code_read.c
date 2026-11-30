#include "openj7/c509_code_read.h"

uint8_t openj7_c509_code_read_cells(void *context, uint16_t base_address,
    const uint16_t *offsets, uint8_t count, uint8_t *values)
    OPENJ7_CODE_REENTRANT
{
#if defined(__C51__)
#define OPENJ7_CODE code
    const uint8_t OPENJ7_CODE *source;
#elif defined(__SDCC_mcs51)
#define OPENJ7_CODE __code
    const uint8_t OPENJ7_CODE *source;
#else
    (void)context;
    (void)base_address;
    (void)offsets;
    (void)count;
    (void)values;
    return 0U;
#endif

#if defined(__C51__) || defined(__SDCC_mcs51)
    uint8_t i;

    if (context != 0 || offsets == 0 || values == 0 || count == 0U
        || count > 4U) {
        return 0U;
    }
    for (i = 0U; i < count; ++i) {
        uint32_t address = (uint32_t)base_address + offsets[i];

        if (address > 0xFFFFUL) {
            return 0U;
        }
    }
    for (i = 0U; i < count; ++i) {
        uint16_t address = (uint16_t)(base_address + offsets[i]);

#if defined(__C51__)
        source = (const uint8_t code *)address;
#else
        source = (__code const uint8_t *)address;
#endif
        values[i] = *source;
    }
    return 1U;
#endif
}

uint8_t openj7_c509_code_read_source(
    const openj7_calibration_source_read_request *request)
    OPENJ7_REENTRANT
{
#if defined(__C51__)
#define OPENJ7_CODE code
    const uint8_t OPENJ7_CODE *source;
#elif defined(__SDCC_mcs51)
#define OPENJ7_CODE __code
    const uint8_t OPENJ7_CODE *source;
#endif

    uint16_t i;
    uint32_t end;

    if (request == 0 || request->context != 0
        || request->destination == 0 || request->length == 0U
        || request->address >= 0x10000UL) {
        return 0U;
    }
    end = request->address + request->length;
    if (end > 0x10000UL) {
        return 0U;
    }

#if defined(__C51__) || defined(__SDCC_mcs51)
#if defined(__C51__)
    source = (const uint8_t code *)(uint16_t)request->address;
#else
    source = (__code const uint8_t *)(uint16_t)request->address;
#endif
    for (i = 0U; i < request->length; ++i) {
        request->destination[i] = source[i];
    }
    return 1U;
#else
    (void)i;
    (void)end;
    return 0U;
#endif
}
