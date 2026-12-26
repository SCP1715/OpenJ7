#ifndef OPENJ7_CALIBRATION_H
#define OPENJ7_CALIBRATION_H

#include "common.h"
#include "calibration_data.h"

#define OPENJ7_MAP16_CELL_COUNT 256u
#define OPENJ7_TEMPERATURE_POINT_COUNT 39u
#define OPENJ7_MAP32X16_CELL_COUNT 512u
#define OPENJ7_MAP32X32_CELL_COUNT 1024u

/* Карты размещены в CODE; узкий указатель исключает общий указатель памяти. */
typedef OPENJ7_CODE_CONST const uint8_t *Calibration_Map_Ptr;
typedef OPENJ7_CODE_CONST const uint16_t *Calibration_Map_U16_Ptr;

#if defined(OPENJ7_BENCH_CCU_OUTPUTS)
/* Только тестовые интервалы для проверки формы сигнала на стенде. */
#endif

/* Основные контуры используют 16×16-представления из закреплённого BIN. */
#define Calibration_BCN_Throttle Map_BCN_Throttle_16x16
#define Calibration_BCN_Pressure Map_BCN_Pressure_16x16
#define Calibration_Additive_Throttle Map_Additive_Throttle_16x16
#define Calibration_PCN_Throttle Map_PCN_Throttle_16x16
#define Calibration_PCN_Pressure Map_PCN_Pressure_16x16
#define Calibration_Fuel_Temperature_Q8 Map_Fuel_Temperature_Coolant_39
#define Calibration_Fuel_Temp_Throttle_Select \
    Map_Fuel_Temperature_Throttle_Select_16x16
#define Calibration_Fuel_Temp_Pressure_Select \
    Map_Fuel_Temperature_Pressure_Select_16x16
#define Calibration_Throttle_Quantizer Map_Throttle_Quantizer_101
#define Calibration_Fuel_Coolant_Correction \
    Map_Fuel_Coolant_Correction_39
#define Calibration_Fuel_Coolant_Charge_Correction \
    Map_Fuel_Coolant_Charge_Correction_39

/* Эти карты имеют signed-byte storage в .j7; текущая API читает raw byte. */
#define Calibration_Ignition_Throttle \
    ((Calibration_Map_Ptr)Map_Ignition_Throttle_16x16)
#define Calibration_Ignition_Pressure \
    ((Calibration_Map_Ptr)Map_Ignition_Pressure_16x16)
#define Calibration_Ignition_Emergency \
    ((Calibration_Map_Ptr)Map_Ignition_Emergency_16x16)
#define Calibration_Ignition_Temperature_Subtract \
    Map_Ignition_Temperature_Coolant_39

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_DEBUG)
uint8_t Calibration_Mock_RpmCoordinate(uint16_t crank_interval);
uint8_t Calibration_Mock_ThrottleCoordinate(uint8_t adc_code);
uint8_t Calibration_Mock_PressureCoordinate(uint8_t adc_code);
uint8_t Calibration_Mock_TemperatureIndex(uint8_t adc_code);
#endif

/* Возвращает 1 при допустимых координатах, 0 при ошибке границ. */
OPENJ7_BIT Calibration_Map16_Sample(Calibration_Map_Ptr cells, uint8_t x_q4,
    uint8_t y_q4, uint8_t OPENJ7_IDATA *result);
#if defined(OPENJ7_LARGE_PCN_MAPS)
uint8_t Calibration_Map32x16_Sample(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_q4, uint8_t OPENJ7_IDATA *result);
uint8_t Calibration_Map32x32_Sample(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_packed, uint8_t OPENJ7_IDATA *result);
#endif
uint8_t Calibration_Linear_Sample(Calibration_Map_Ptr cells, uint8_t count,
    uint8_t index, uint8_t fraction, uint8_t OPENJ7_IDATA *result);
#define Calibration_Read_U8(cells, index) ((cells)[index])
uint16_t Calibration_Read_U16(Calibration_Map_U16_Ptr cells, uint8_t index);
uint8_t Calibration_Read_Curve(Calibration_Map_Ptr cells, uint8_t index);
#if defined(OPENJ7_FIXED_LAYOUT)
/* В J7ESA два байта ДМРВ хранятся в отдельных физических плоскостях. */
uint16_t Calibration_Fixed_MAF_Read(uint8_t index);
#define Calibration_MAF_Read(index) Calibration_Fixed_MAF_Read(index)
#else
#define Calibration_MAF_Read(index) \
    Calibration_Read_U16(Map_J7_452_tarirovka_dmrv, (index))
#endif
OPENJ7_BIT Calibration_Throttle_Quantize(uint8_t raw,
    uint8_t OPENJ7_IDATA *result);
/* Масштаб порога 0x605C совпадает с соответствующим профилем J7ESA/сток. */
#if defined(OPENJ7_MAP_7650_RPM)
#define OPENJ7_RPM_SCALE_MAX 7650UL
#elif defined(OPENJ7_MAP_7470_RPM)
#define OPENJ7_RPM_SCALE_MAX 7470UL
#else
#define OPENJ7_RPM_SCALE_MAX 10200UL
#endif
#if defined(OPENJ7_MAP_7650_RPM) || defined(OPENJ7_MAP_7470_RPM)
#define OPENJ7_LIMIT_RPM_PER_COUNT 30u
#else
#define OPENJ7_LIMIT_RPM_PER_COUNT 40u
#endif
uint8_t Calibration_Rpm_Runtime(uint16_t rpm);
/* Из Q4-координаты получаем тот же индекс, что ADD #4; SWAP; RL; ANL #1Fh. */
#define Calibration_Rpm_Q4_To_Runtime32(q4) ((uint8_t)((uint8_t)((q4) + 4u) >> 3))
uint8_t Calibration_Rpm_Runtime32(uint16_t rpm);
uint8_t Calibration_Rpm_Quantize_6(uint16_t rpm);
uint8_t Calibration_Blend_Q8(uint8_t current, uint8_t target,
    uint8_t weight);
int16_t Calibration_Signed_Q8_Step(int16_t difference,
    uint8_t coefficient);
uint16_t Calibration_MulDiv_U16(uint16_t value, uint16_t factor, uint16_t divisor);
uint16_t Calibration_Multiply_U16_Q8(uint16_t value, uint8_t factor);

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_EEPROM) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_DEBUG)
uint8_t Calibration_Map16_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_q4, uint8_t y_q4, uint16_t OPENJ7_IDATA *result);
#if defined(OPENJ7_LARGE_PCN_MAPS)
uint8_t Calibration_Map32x16_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_q4, uint16_t OPENJ7_IDATA *result);
uint8_t Calibration_Map32x32_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_packed, uint16_t OPENJ7_IDATA *result);
#endif
#endif

/* Изолированные точки входа для сравнения математики reader. */
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
uint16_t Test_Interpolate(uint8_t map_index_x, uint8_t map_index_y);
uint16_t Test_Interpolate_Q4(uint8_t x_q4, uint8_t y_q4);
#endif

#endif /* OPENJ7_CALIBRATION_H */
