#define OPENJ7_TEST_EEPROM_TRANSPORT 1
#include "eeprom_24lc04.h"

#include "../src/eeprom_24lc04.c"

static OPENJ7_XDATA uint8_t memory[512];
static OPENJ7_XDATA uint8_t page[16];
#ifndef EEPROM24_TEST_STORAGE
#define EEPROM24_TEST_STORAGE
#endif
static EEPROM24_TEST_STORAGE uint16_t position;
static EEPROM24_TEST_STORAGE uint16_t calls;
static EEPROM24_TEST_STORAGE uint16_t nack_call;
static EEPROM24_TEST_STORAGE uint8_t state;
static EEPROM24_TEST_STORAGE uint8_t wrote;
static EEPROM24_TEST_STORAGE uint8_t timeout;
static EEPROM24_TEST_STORAGE uint8_t corruption;
static EEPROM24_TEST_STORAGE uint8_t expected_length;
static EEPROM24_TEST_STORAGE uint8_t received;
static EEPROM24_TEST_STORAGE uint8_t ack_error;

void EEPROM24_Test_Start(void) { state = 0u; }
void EEPROM24_Test_Stop(void) {}

uint8_t EEPROM24_Test_Send(uint8_t value)
{
    ++calls;
    if (calls == nack_call
            || (timeout != 0u && wrote != 0u && state == 0u)) {
        return 0u;
    }
    if (state == 0u) {
        if ((value & 1u) == 0u) {
            position = (uint16_t)(value & 2u) << 7;
            state = 1u;
        } else {
            /* Повреждение происходит между записью и read-back. */
            if (corruption != 0u) {
                memory[position + (corruption == 1u ? 0u : 3u)] ^= 1u;
                if (corruption == 3u) {
                    memory[position + 5u] ^= 1u;
                }
                corruption = 0u;
            }
            state = 3u;
        }
    } else if (state == 1u) {
        position = (uint16_t)((position & 0x100u) | value);
        state = 2u;
    } else {
        memory[position++] = value;
        wrote = 1u;
    }
    return 1u;
}

uint8_t EEPROM24_Test_Receive(uint8_t acknowledge)
{
    ++received;
    if (acknowledge != (received < expected_length ? 1u : 0u)) {
        ack_error = 1u;
    }
    return memory[position++];
}

static EEPROM24_Result write(uint16_t address, uint8_t length, uint8_t fault)
{
    calls = 0u;
    state = 0u;
    wrote = 0u;
    corruption = fault;
    received = 0u;
    expected_length = length;
    return EEPROM24_Write_Page_Verified(address, page, length);
}

#if !defined(OPENJ7_TEST_EEPROM_DRIVER_NO_MAIN)
int main(void)
{
    uint8_t index;
    uint8_t length;
    for (index = 0u; index < 16u; ++index) {
        page[index] = (uint8_t)(index * 17u + 3u);
    }
    for (length = 1u; length <= 16u; ++length) {
        if (write(0x1F0u, length, 0u) != EEPROM24_OK
                || ack_error != 0u || received != length) {
            return 1;
        }
        for (index = 0u; index < length; ++index) {
            if (memory[0x1F0u + index] != page[index]) {
                return 2;
            }
        }
    }
    if (write(0x103u, 13u, 0u) != EEPROM24_OK
            || write(0x103u, 14u, 0u) != EEPROM24_INVALID_ARGUMENT
            || write(512u, 1u, 0u) != EEPROM24_INVALID_ARGUMENT
            || write(0u, 0u, 0u) != EEPROM24_INVALID_ARGUMENT
            || EEPROM24_Write_Page_Verified(0u, 0, 1u)
                != EEPROM24_INVALID_ARGUMENT) {
        return 3;
    }
    if (write(0x20u, 16u, 1u) != EEPROM24_VERIFY_ERROR
            || write(0x20u, 16u, 2u) != EEPROM24_VERIFY_ERROR
            || write(0x20u, 16u, 3u) != EEPROM24_VERIFY_ERROR) {
        return 4;
    }
    nack_call = 1u;
    if (write(0u, 16u, 0u) != EEPROM24_NACK) {
        return 5;
    }
    nack_call = 2u;
    if (write(0u, 16u, 0u) != EEPROM24_NACK) {
        return 6;
    }
    nack_call = 7u;
    if (write(0u, 16u, 0u) != EEPROM24_NACK) {
        return 7;
    }
    nack_call = 20u;
    if (write(0u, 16u, 0u) != EEPROM24_NACK) {
        return 8;
    }
    nack_call = 19u;
    if (write(0u, 16u, 0u) != EEPROM24_OK) {
        return 9;
    }
    nack_call = 0u;
    timeout = 1u;
    if (write(0u, 16u, 0u) != EEPROM24_TIMEOUT || calls != 273u) {
        return 10;
    }
    timeout = 0u;
    wrote = 0u;
    expected_length = 1u;
    received = 0u;
    if (EEPROM24_Read_Byte(0x1F5u) != EEPROM24_OK
            || EEPROM24_Read_Value != page[5]
            || EEPROM24_Read_Byte(512u) != EEPROM24_INVALID_ARGUMENT) {
        return 11;
    }
    for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
        EEPROM24_Page[index] = (uint8_t)(31u + index);
    }
    received = 0u;
    ack_error = 0u;
    expected_length = EEPROM24_PAGE_SIZE;
    if (EEPROM24_Write_Full_Page(31u) != EEPROM24_OK
            || ack_error != 0u || received != EEPROM24_PAGE_SIZE) {
        return 12;
    }
    received = 0u;
    if (EEPROM24_Read_Page(31u) != EEPROM24_OK
            || EEPROM24_Read_Page(32u) != EEPROM24_INVALID_ARGUMENT
            || EEPROM24_Write_Full_Page(32u) != EEPROM24_INVALID_ARGUMENT
            || ack_error != 0u || received != EEPROM24_PAGE_SIZE) {
        return 13;
    }
    for (index = 0u; index < EEPROM24_PAGE_SIZE; ++index) {
        if (EEPROM24_Page[index] != (uint8_t)(31u + index)
                || memory[0x1F0u + index] != EEPROM24_Page[index]) {
            return 14;
        }
    }
    return 0;
}
#endif
