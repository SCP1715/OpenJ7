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
/* Foreground: Read_Page заполняет буфер, Write_Full_Page пишет и проверяет его. */
extern OPENJ7_XDATA uint8_t EEPROM24_Page[EEPROM24_PAGE_SIZE];
EEPROM24_Result EEPROM24_Read_Page(uint8_t page);
EEPROM24_Result EEPROM24_Write_Full_Page(uint8_t page);
#if defined(OPENJ7_ENABLE_TEST_API) || defined(OPENJ7_TEST_EEPROM_TRANSPORT)
extern OPENJ7_XDATA uint8_t EEPROM24_Read_Value;
EEPROM24_Result EEPROM24_Read_Byte(uint16_t address);
EEPROM24_Result EEPROM24_Write_Page_Verified(uint16_t address,
    const volatile OPENJ7_XDATA uint8_t *data, uint8_t length);

#endif

#endif /* OPENJ7_EEPROM_24LC04_H */
