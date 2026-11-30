#ifndef OPENJ7_FLASH_M29F200_H
#define OPENJ7_FLASH_M29F200_H

#include "common.h"

typedef uint8_t (*M29F200_Read_Byte)(uint32_t address);
typedef void (*M29F200_Write_Byte)(uint32_t address, uint8_t value);

typedef struct {
    M29F200_Read_Byte read_byte;
    M29F200_Write_Byte write_byte;
} M29F200_Bus;

typedef enum {
    M29F200_OK = 0,
    M29F200_INVALID_ARGUMENT,
    M29F200_TIMEOUT,
    M29F200_PROGRAM_ERROR,
    M29F200_ERASE_ERROR,
    M29F200_VERIFY_ERROR,
    M29F200_PROTECTED_BLOCK
} M29F200_Result;

#define M29F200_BLOCK_COUNT 7u
#define M29F200_CAPACITY_BYTES 0x40000UL

uint8_t M29F200_Get_Block_Info(uint8_t block,
    uint32_t OPENJ7_XDATA *start, uint32_t OPENJ7_XDATA *size);
void M29F200_Reset(const volatile OPENJ7_XDATA M29F200_Bus *bus);
M29F200_Result M29F200_Read_ID(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint8_t OPENJ7_XDATA *manufacturer,
    uint8_t OPENJ7_XDATA *device);
M29F200_Result M29F200_Program_Byte(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint32_t address, uint8_t value, uint16_t poll_limit);
M29F200_Result M29F200_Erase_Block(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint8_t block, uint16_t poll_limit);

#endif /* OPENJ7_FLASH_M29F200_H */
