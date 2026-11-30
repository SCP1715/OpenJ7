#include "diagnostics.h"
#include "eeprom_24lc04.h"
#include "lambda.h"
#include "knock.h"

/* Модель микросхемы сохраняет формат и порядок операций реального store. */
static OPENJ7_XDATA uint8_t memory[EEPROM24_CAPACITY];
static OPENJ7_XDATA uint8_t knock_values[48];
static OPENJ7_XDATA uint16_t fail_address = 0xFFFFu;
static OPENJ7_XDATA uint16_t writes;
OPENJ7_XDATA uint8_t EEPROM24_Read_Value;
OPENJ7_XDATA OpenJ7_DTC_Entry g_dtc_list[OPENJ7_DTC_CAPACITY];
OPENJ7_XDATA int8_t g_lambda_learning_table[256];
OPENJ7_XDATA uint8_t g_lambda_learning_dirty;
OPENJ7_BIT g_dtc_eeprom_dirty;

uint16_t Diagnostics_DTC_Code_For_EEPROM_Index(uint8_t index)
{
    return (uint16_t)(0x200u + index);
}

void Diagnostics_Clear_All_DTCs(void)
{
    uint8_t slot;
    for (slot = 0u; slot < OPENJ7_DTC_CAPACITY; ++slot) {
        g_dtc_list[slot].code = Diagnostics_DTC_Code_For_EEPROM_Index(slot);
        g_dtc_list[slot].status = 0u;
    }
}

void Diagnostics_Load_EEPROM_DTC(uint8_t slot, uint8_t status, uint8_t age)
{
    g_dtc_list[slot].status = status;
    g_dtc_list[slot].age = age;
}

void Lambda_Reset_Learning(void) {}
void Knock_Reset_Learning(void) {}
void Knock_Clear_Learning_Dirty(void) {}
uint8_t Knock_Get_Learning_Value(uint8_t index) { return knock_values[index]; }
void Knock_Load_Learning_Value(uint8_t index, uint8_t value)
{
    knock_values[index] = value;
}

EEPROM24_Result EEPROM24_Read_Byte(uint16_t address)
{
    if (address == fail_address) {
        return EEPROM24_NACK;
    }
    EEPROM24_Read_Value = memory[address];
    return EEPROM24_OK;
}

EEPROM24_Result EEPROM24_Write_Page_Verified(uint16_t address,
    const volatile OPENJ7_XDATA uint8_t *data, uint8_t length)
{
    uint8_t index;
    if (address == fail_address) {
        return EEPROM24_NACK;
    }
    for (index = 0u; index < length; ++index) {
        memory[address + index] = data[index];
    }
    ++writes;
    return EEPROM24_OK;
}

/* Включение реализации проверяет private-пути без тестовых API в production. */
#include "../src/eeprom_store.c"

int main(void)
{
    uint16_t index;
    uint16_t expected;
    uint16_t before;
    uint16_t crc;
    uint8_t bit;
    uint16_t seed = 0xACE1u;
    uint8_t value;

    writes = 0u;
    g_eeprom_store_error = 0u;
    for (index = 0u; index < 4096u; ++index) {
        seed = (uint16_t)((seed >> 1)
            ^ ((seed & 1u) != 0u ? 0xB400u : 0u));
        value = (uint8_t)(seed ^ index);
        crc = (uint16_t)(seed ^ ((uint16_t)value << 8));
        for (bit = 0u; bit < 8u; ++bit) {
            crc = (crc & 0x8000u) != 0u
                ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
        }
        if (eeprom_store_crc_step(seed, value) != crc) {
            return 13;
        }
    }
    for (index = 0u; index < 512u; ++index) {
        memory[index] = 0xFFu;
    }
    Diagnostics_Clear_All_DTCs();
    for (index = 0u; index < 69u; ++index) {
        g_dtc_list[index].status = (uint8_t)(index % 3u);
    }
    for (index = 0u; index < 256u; ++index) {
        g_lambda_learning_table[index] = (int8_t)(index ^ 0xA5u);
    }
    for (index = 0u; index < 48u; ++index) {
        knock_values[index] = (uint8_t)(index * 7u + 3u);
    }
    if (EEPROMStore_Commit_All() != 1u || writes != 34u
            || memory[3] != EEPROM_STORE_FLAG_VALID) {
        return 1;
    }
    for (index = 0u; index < 256u; ++index) {
        if (memory[0x50u + index] != (uint8_t)(index ^ 0xA5u)) {
            return 2;
        }
    }
    /* Регрессия: каждый байт трёх страниц, включая индексы 15 и 16. */
    for (index = 0u; index < 48u; ++index) {
        if (memory[0x150u + index] != (uint8_t)(index * 7u + 3u)) {
            return 3;
        }
    }
    for (index = 0x180u; index < 512u; ++index) {
        if (memory[index] != 0u) {
            return 4;
        }
    }
    /* CRC сверяется независимым исходным побитовым алгоритмом. */
    crc = 0xFFFFu;
    for (index = 0u; index < 512u; ++index) {
        crc ^= (uint16_t)((index == 4u || index == 5u)
            ? 0u : memory[index]) << 8;
        for (bit = 0u; bit < 8u; ++bit) {
            crc = (crc & 0x8000u) != 0u
                ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
        }
    }
    expected = (uint16_t)memory[4] | ((uint16_t)memory[5] << 8);
    if (crc != expected || EEPROMStore_Load_All() != 1u) {
        return 5;
    }
    for (index = 0u; index < 69u; ++index) {
        if (g_dtc_list[index].status != (uint8_t)(index % 3u)) {
            return 6;
        }
    }
    /* Повторный commit не трогает зарезервированный хвост валидного снимка. */
    memory[0x180u] = 0xA7u;
    eeprom_store_crc();
    memory[4] = (uint8_t)eeprom_store_actual;
    memory[5] = (uint8_t)(eeprom_store_actual >> 8);
    before = writes;
    if (EEPROMStore_Commit_All() != 1u || writes - before != 26u
            || memory[0x180u] != 0xA7u) {
        return 7;
    }
    /* Ошибка посередине записи оставляет DIRTY, не подтверждает снимок. */
    fail_address = 0x160u;
    if (EEPROMStore_Commit_All() != 0u || g_eeprom_store_error == 0u
            || memory[3] != EEPROM_STORE_FLAG_DIRTY) {
        return 8;
    }
    fail_address = 0xFFFFu;
    if (EEPROMStore_Load_All() != 0u
            || EEPROMStore_Commit_All() != 1u) {
        return 9;
    }
    memory[0x170u] ^= 1u;
    if (EEPROMStore_Load_All() != 0u || g_eeprom_store_error == 0u) {
        return 10;
    }
    if (EEPROMStore_Clear_Adaptations() != 1u || memory[3] != 0u) {
        return 11;
    }
    for (index = 0x50u; index < 512u; ++index) {
        if (memory[index] != 0xFFu) {
            return 12;
        }
    }
    return 0;
}
