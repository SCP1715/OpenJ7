#ifndef OPENJ7_COMMON_H
#define OPENJ7_COMMON_H

#if defined(__SDCC)
#include <stdint.h>
#define OPENJ7_XDATA __xdata
#define OPENJ7_IDATA __idata
#define OPENJ7_BIT __bit
#define OPENJ7_CODE_CONST __code
#elif defined(__C51__)
#define OPENJ7_XDATA xdata
#define OPENJ7_IDATA idata
#define OPENJ7_BIT bit
#define OPENJ7_CODE_CONST code
#else
typedef unsigned char uint8_t;
typedef signed char int8_t;
typedef unsigned int uint16_t;
typedef signed int int16_t;
typedef unsigned long uint32_t;
typedef signed long int32_t;
#define OPENJ7_XDATA
#define OPENJ7_IDATA
#define OPENJ7_BIT uint8_t
#define OPENJ7_CODE_CONST
#endif

#define OPENJ7_VERSION_MAJOR 0
#define OPENJ7_VERSION_MINOR 1
#define OPENJ7_VERSION_PATCH 0
#define OPENJ7_ROM_BUDGET_BYTES 65536UL

/* Совместимые обёртки стенда не имеют вызывающих в адресной production.
 * Обычные библиотечные сборки и все тестовые режимы сохраняют прежний API. */
#if !defined(OPENJ7_FIXED_LAYOUT) || defined(OPENJ7_TEST_ALL) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG) \
    || defined(OPENJ7_TEST_OLT) || defined(OPENJ7_TEST_EEPROM) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_TEST_CUTOFF) \
    || defined(OPENJ7_TEST_PHASE) || defined(OPENJ7_TEST_PUMP) \
    || defined(OPENJ7_TEST_STACK_GUARD) || defined(OPENJ7_TEST_DTC_MASK)
#define OPENJ7_ENABLE_TEST_API 1
#endif

/* Число цилиндров задаётся только на этапе компиляции; в .j7 его нет. */
#if defined(ROTARY_ENGINE) && (defined(OPENJ7_8_CYLINDERS) \
    || !defined(OPENJ7_CCU_OUTPUTS) || !defined(OPENJ7_SCHEDULER_ENABLE))
#error ROTARY_ENGINE requires four channels and the CCU scheduler
#endif

#if defined(OPENJ7_8_CYLINDERS)
#define OPENJ7_CYLINDER_COUNT 8u
#else
#define OPENJ7_CYLINDER_COUNT 4u
#endif

/* Адресная сборка читает те же байты, которые редактирует исходная .j7. */
#if defined(OPENJ7_FIXED_LAYOUT)
#define OPENJ7_CTP_FLAG_6051_CODE_ADDRESS 0x6051u
#define OPENJ7_CTP_FLAG_6052_CODE_ADDRESS 0x6052u
#define OPENJ7_CTP_FLAG_60DE_CODE_ADDRESS 0x60DEu
#define OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS 0x5F00u
#define OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS 0x5F01u
#define OPENJ7_CTP_FLAG_5F02_CODE_ADDRESS 0x5F02u
#define OPENJ7_CTP_FLAG_5F03_CODE_ADDRESS 0x5F03u
#else
/* Старые диагностические сборки сохраняют прежнее расположение флагов. */
#define OPENJ7_CTP_FLAG_6051_CODE_ADDRESS 0xFFC8u
#define OPENJ7_CTP_FLAG_6052_CODE_ADDRESS 0xFFC9u
#define OPENJ7_CTP_FLAG_60DE_CODE_ADDRESS 0xFFCAu
#define OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS 0xFFCCu
#define OPENJ7_CTP_FLAG_5F02_CODE_ADDRESS 0xFFCDu
#define OPENJ7_CTP_FLAG_5F03_CODE_ADDRESS 0xFFCEu
#define OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS 0xFFCBu
#endif
#define OPENJ7_CTP_HAS_PHASE_INPUT_MASK 0x20u
#define OPENJ7_CTP_AIR_TEMP_SENSOR_MASK 0x10u
#define OPENJ7_CTP_PHASED_START_MASK 0x80u
#define OPENJ7_CTP_SYNC_MISFIRE_MASK 0x08u
#define OPENJ7_CTP_OVERREV_CYLINDER_CUT_MASK 0x10u
#define OPENJ7_CTP_LAUNCH_CYLINDER_CUT_MASK 0x80u
#define OPENJ7_CTP_COIL_PAIRED_MASK 0x02u
#define OPENJ7_CTP_HIP9011_MASK 0x80u
#define OPENJ7_CTP_EGT_SENSOR_MASK 0x20u
#define OPENJ7_CTP_OXYGEN_SENSOR_MASK 0x01u

#ifndef OPENJ7_DECEL_CUT_MIN_TWAT_CODE
#define OPENJ7_DECEL_CUT_MIN_TWAT_CODE 70u
#endif

/* Условная карта разъёмов только для подтверждённого профиля R11/124.
 * По docs/janvar72-board-evidence.md она не переносится на неизвестную плату.
 */
#if defined(BOARD_J72_ES_R11_124)
#define INJECTOR_1_PORT 4u
#define INJECTOR_1_PIN 2u
#define INJECTOR_2_PORT 4u
#define INJECTOR_2_PIN 1u
#define INJECTOR_3_PORT 4u
#define INJECTOR_3_PIN 0u
#define INJECTOR_4_PORT 4u
#define INJECTOR_4_PIN 3u
#define COIL_1_PORT 4u
#define COIL_1_PIN 4u
#define COIL_2_PORT 4u
#define COIL_2_PIN 5u
#define COIL_3_PORT 4u
#define COIL_3_PIN 6u
#define COIL_4_PORT 4u
#define COIL_4_PIN 7u
#define COIL_1_COMPARE_CHANNEL 4u
#define COIL_2_COMPARE_CHANNEL 5u
#define COIL_3_COMPARE_CHANNEL 6u
#define COIL_4_COMPARE_CHANNEL 7u
#endif

#if defined(OPENJ7_CCU_OUTPUTS) && \
    !defined(BOARD_J72_ES_R11_124)
#error OPENJ7_CCU_OUTPUTS requires BOARD_J72_ES_R11_124
#endif

/* Стендовая активная полярность; это не утверждение о штатной калибровке. */

/* Future platforms — Stage 5, not implemented */
/* #define TARGET_BOSCH_797 1 */
/* #define TARGET_J7_2P     1 */
/* #define TARGET_M73       1 */
/* #define TARGET_STM32     1 */

#if defined(__SDCC)
#define OPENJ7_COMPILER_SDCC 1
#elif defined(__C51__)
#define OPENJ7_COMPILER_KEIL_C51 1
#endif

/* Пока реализуется только базовая аппаратная цель J7_2. */
#if !defined(TARGET_J7_2) && !defined(TARGET_J7_2P) && \
    !defined(TARGET_M73) && !defined(TARGET_STM32)
#define TARGET_J7_2 1
#endif

#if (defined(TARGET_J7_2) + defined(TARGET_J7_2P) + \
     defined(TARGET_M73) + defined(TARGET_STM32)) > 1
#error Select exactly one TARGET_* platform
#endif

#if !defined(TARGET_J7_2)
#error Only TARGET_J7_2 is supported by this foundation
#endif

#if (defined(TRIGGER_60_2) + defined(TRIGGER_60_PLUS_2) \
        + defined(TRIGGER_36_1) + defined(TRIGGER_36_PLUS_1)) != 1
#error Select exactly one supported crank trigger profile
#endif

#if defined(TRIGGER_60_2) || defined(TRIGGER_60_PLUS_2)
/* PLUS-вариант сохраняет геометрию коленвала 60-2; дополнительные
 * фазовые метки не захватываются INT6 и остаются вне этой реализации. */
#define TRIGGER_TOTAL_TEETH 60u
#define TRIGGER_GAP_WIDTH 2u
#elif defined(TRIGGER_36_1) || defined(TRIGGER_36_PLUS_1)
/* PLUS-вариант сохраняет геометрию коленвала 36-1; см. ограничение выше. */
#define TRIGGER_TOTAL_TEETH 36u
#define TRIGGER_GAP_WIDTH 1u
#endif

#define TRIGGER_POSITIONS_PER_REV TRIGGER_TOTAL_TEETH
#define TRIGGER_POSITIONS_PER_720 (2u * TRIGGER_POSITIONS_PER_REV)

/* Компенсация сдвига фазы на одну логическую позицию; ноль — по умолчанию. */
#if defined(CRANK_EDGE_COMPENSATION)
#define CRANK_EDGE_SHIFT 1u
#else
#define CRANK_EDGE_SHIFT 0u
#endif

/* CC3 захватывает положительный фронт; положение репера задаётся
 * счётчиком логических позиций и калибровкой ВМТ, без инверсии входа. */

#if defined(REV_LIMIT_10K) && defined(REV_LIMIT_7K)
#error REV_LIMIT_10K and REV_LIMIT_7K are mutually exclusive
#endif

#if defined(INJECTION_PHASE_EOI) && defined(INJECTION_PHASE_SOI)
#error Select only one injection phase reference
#endif

/* EOI is the architecture default; this macro selects policy only. */
#if !defined(INJECTION_PHASE_EOI) && !defined(INJECTION_PHASE_SOI)
#define INJECTION_PHASE_EOI 1
#endif

#endif /* OPENJ7_COMMON_H */
