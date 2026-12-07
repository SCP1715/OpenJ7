#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "flash_m29f200.h"

static uint8_t request[37], erased_required_blocks;
static uint16_t flash_offset;
static uint8_t bank, scripted, script[8], script_len, script_pos;
static uint32_t reads, feeds, writes;
static uint32_t addresses[32];
static uint8_t operation_result;
static uint8_t flash_byte(uint32_t address) {
    return (uint8_t)(address * 7u + (address >> 8));
}
static void select_bank(uint8_t value) { bank = value; }
static void watchdog_feed(void) { ++feeds; }
static uint8_t flash_read(void) {
    ++reads;
    if (scripted) return script[script_pos++ % script_len];
    assert(bank < 2 && (bank || flash_offset >= 0x8000));
    return flash_byte(((uint32_t)bank << 16) | flash_offset);
}
static uint8_t flash_operation(uint8_t value, uint8_t byte, uint8_t erase) {
    (void)byte; (void)erase;
    assert(writes < 32);
    addresses[writes++] = ((uint32_t)value << 16) | flash_offset;
    return operation_result;
}
#include "olt_driver_logic.inc"

static void poll_case(const uint8_t *bytes, uint8_t count, uint8_t erase,
                      uint16_t limit, uint8_t expected, uint8_t result,
                      uint32_t expected_reads) {
    memcpy(script, bytes, count); script_len = count; script_pos = 0;
    reads = feeds = 0; scripted = 1;
    assert(flash_wait(expected, erase, limit) == result);
    assert(reads == expected_reads && feeds > 0);
}
static void address(uint32_t value) {
    request[1] = (uint8_t)(value >> 16);
    request[2] = (uint8_t)(value >> 8); request[3] = (uint8_t)value;
    writes = 0; operation_result = 0;
}
int main(void) {
    uint16_t crc = 0xFFFF, expected_crc = 0xFFFF;
    const uint8_t text[] = "123456789";
    uint32_t pos;
    for (pos = 0; pos < 9; ++pos) crc = crc_update(crc, text[pos]);
    assert(crc == 0x29B1);
    poll_case((uint8_t[]){0,0x20,0x80,0x80},4,0,2,0x80,M29F200_OK,4);
    poll_case((uint8_t[]){0,0x60,0x80,0xC0},4,0,2,0x80,M29F200_PROGRAM_ERROR,4);
    poll_case((uint8_t[]){8,0x28,0x88,0xC8},4,1,2,0x80,M29F200_ERASE_ERROR,4);
    poll_case((uint8_t[]){0,0x20,0,0},4,0,2,0x80,M29F200_PROGRAM_ERROR,4);
    poll_case((uint8_t[]){0,0x40},2,0,2,0x80,M29F200_TIMEOUT,4);
    poll_case((uint8_t[]){0,0},2,1,3,0x80,M29F200_TIMEOUT,6);
    scripted = 0; feeds = reads = 0;
    for (pos = 0x8000; pos < 0x20000; ++pos)
        expected_crc = crc_update(expected_crc, flash_byte(pos));
    assert(flash_image_crc() == expected_crc);
    assert(reads == 98304 && feeds == 3072);
    erased_required_blocks = 0;
    address(0x8000); assert(handle_request(PROGRAM_CMD,1) == M29F200_INVALID_ARGUMENT && !writes);
    assert(handle_request(ERASE_CMD,0) == 0 && erased_required_blocks == 1);
    address(0x10000); assert(handle_request(ERASE_CMD,0) == 0 && erased_required_blocks == 3);
    address(0x7FFF); assert(handle_request(PROGRAM_CMD,1) == M29F200_INVALID_ARGUMENT && !writes);
    address(0x20000); assert(handle_request(PROGRAM_CMD,1) == M29F200_INVALID_ARGUMENT && !writes);
    address(0x1FFFF); assert(handle_request(PROGRAM_CMD,2) == M29F200_INVALID_ARGUMENT && !writes);
    address(0x1FFE0); assert(handle_request(PROGRAM_CMD,32) == 0 && writes == 32);
    address(0xFFFF); assert(handle_request(PROGRAM_CMD,2) == 0 && writes == 2);
    assert(addresses[0] == 0xFFFF && addresses[1] == 0x10000);
    address(0x8000); operation_result = M29F200_TIMEOUT;
    assert(handle_request(PROGRAM_CMD,2) == M29F200_TIMEOUT && writes == 1);
    address(0); request[5] = expected_crc >> 8; request[6] = (uint8_t)expected_crc;
    assert(finish_request(2) == 0);
    erased_required_blocks = 1; assert(finish_request(2) == BAD_IMAGE_RANGE);
    erased_required_blocks = 3; request[6] ^= 1; assert(finish_request(2) == BAD_IMAGE_CRC);
    assert(finish_request(0) == M29F200_INVALID_ARGUMENT);
    address(1); assert(finish_request(2) == M29F200_INVALID_ARGUMENT);
    puts("Flash CRC, DQ5/DQ6, bounds, cross-bank, FINISH: PASS");
    return 0;
}
