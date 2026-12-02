/* Тест задаёт CODE-флаги явно: пустые ячейки uCsim не являются комплектацией.
 * ДСА включён для проверки 0501; production включает бит скорости в 0x51. */
#if defined(__SDCC) && !defined(OPENJ7_FIXED_LAYOUT)
__code __at (0xFFC8) const uint8_t DTC_Test_Hardware = 0x39u;
__code __at (0xFFCD) const uint8_t DTC_Test_Options = 0x51u;
#endif
