#ifndef OPENJ7_EEPROM_STORE_H
#define OPENJ7_EEPROM_STORE_H

#include "common.h"

#define OPENJ7_EEPROM_STORE_SIZE 512u
#define OPENJ7_EEPROM_HEADER_SIZE 16u
#define OPENJ7_EEPROM_DTC_OFFSET 0x10u
#define OPENJ7_EEPROM_DTC_SIZE 0x40u
#define OPENJ7_EEPROM_LAMBDA_OFFSET 0x50u
#define OPENJ7_EEPROM_LAMBDA_SIZE 0x100u
#define OPENJ7_EEPROM_KNOCK_OFFSET 0x150u
#define OPENJ7_EEPROM_KNOCK_SIZE 0xB0u

uint8_t EEPROMStore_Load_All(void);
uint8_t EEPROMStore_Begin_Commit(void);
uint8_t EEPROMStore_Service(void);
uint8_t EEPROMStore_Is_Busy(void);
uint8_t EEPROMStore_Commit_All(void);
uint8_t EEPROMStore_Commit_If_Dirty(void);
void EEPROMStore_Request_If_Dirty(void);
uint8_t EEPROMStore_Clear_Adaptations(void);
uint16_t EEPROMStore_CRC16_XRAM(uint16_t address, uint16_t length);
extern OPENJ7_BIT g_eeprom_store_error;
#if defined(OPENJ7_TEST_DTC_MASK)
void EEPROMStore_Test_Set_Error(uint8_t error);
#endif

#endif /* OPENJ7_EEPROM_STORE_H */
