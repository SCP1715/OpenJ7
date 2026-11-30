#ifndef OPENJ7_EEPROM_24LC04_H
#define OPENJ7_EEPROM_24LC04_H

#include "common.h"

#define EEPROM24_CAPACITY 512u
#define EEPROM24_PAGE_SIZE 16u

typedef enum {
    EEPROM24_OK = 0,
    EEPROM24_INVALID_ARGUMENT,
    EEPROM24_NACK,
    EEPROM24_TIMEOUT,
    EEPROM24_VERIFY_ERROR
} EEPROM24_Result;

void EEPROM24_Init(void);
extern OPENJ7_XDATA uint8_t EEPROM24_Read_Value;
EEPROM24_Result EEPROM24_Read_Byte(uint16_t address);
EEPROM24_Result EEPROM24_Write_Page_Verified(uint16_t address,
    const volatile OPENJ7_XDATA uint8_t *data, uint8_t length);

#endif /* OPENJ7_EEPROM_24LC04_H */
