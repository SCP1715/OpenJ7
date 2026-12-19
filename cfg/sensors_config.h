#ifndef OPENJ7_SENSORS_CONFIG_H
#define OPENJ7_SENSORS_CONFIG_H

/* Селекторы соответствуют source-derived маршрутам C509-L.
 * Физическое назначение входов платы этой конфигурацией не подтверждается. */
#ifndef OPENJ7_ADC_SELECTOR_THROTTLE
#define OPENJ7_ADC_SELECTOR_THROTTLE 1u
#endif

#ifndef OPENJ7_ADC_SELECTOR_MAP
#define OPENJ7_ADC_SELECTOR_MAP 3u
#endif

/* J7ESA переключает ДАД на селектор 5 битом CODE[0x5F00].4. */
#ifndef OPENJ7_ADC_SELECTOR_MAP_ALT
#define OPENJ7_ADC_SELECTOR_MAP_ALT 5u
#endif

#ifndef OPENJ7_ADC_SELECTOR_COOLANT
#define OPENJ7_ADC_SELECTOR_COOLANT 4u
#endif

#ifndef OPENJ7_ADC_SELECTOR_VOLTAGE
#define OPENJ7_ADC_SELECTOR_VOLTAGE 0u
#endif

/* HIP9011 INTOUT заведен на P7.7 (сеть P77) по схеме J72_SE_R11.
 * J7ESA использует для этой выборки селектор AN7. */
#ifndef OPENJ7_ADC_SELECTOR_HIP
#define OPENJ7_ADC_SELECTOR_HIP 7u
#endif

/* J7ESA выбирает AN8 для ДТВ; R11/124 выводит AN8 на XP1.40.
 * Runtime-чтение дополнительно разрешает флаг CODE[0x6051].4. */
#ifndef OPENJ7_ADC_SELECTOR_AIR_TEMP
#define OPENJ7_ADC_SELECTOR_AIR_TEMP 8u
#endif

/* На схеме R11/124 AN0/XP1.13 подключён к клемме 15 через делитель;
 * ненулевой код AN0 служит признаком включённого зажигания. */
#ifndef OPENJ7_IGNITION_ON_RAW_MINIMUM
#define OPENJ7_IGNITION_ON_RAW_MINIMUM 1u
#endif

/* ШДК — внешний контроллер: в ЭБУ приходит его аналоговый выход.
 * В reference BIN CODE[0x5F03].0=0, поэтому выбран штатный запрос AN6.
 * Переопределение на AN2 нужно только для калибровки с установленным битом.
 * Наличие макроса включает source-gate CODE[0x5F00].3. */
#ifndef OPENJ7_WIDEBAND_ADC_REQUEST
#define OPENJ7_WIDEBAND_ADC_REQUEST 0x56u
#endif

#if OPENJ7_WIDEBAND_ADC_REQUEST != 0x52u && \
    OPENJ7_WIDEBAND_ADC_REQUEST != 0x56
#error Wideband ADC request must be 0x52 (AN2) or 0x56 (AN6)
#endif

/* HIP9011 включается runtime-битом CODE[0x5F00].7, не флагом компиляции. */

#if OPENJ7_ADC_SELECTOR_THROTTLE > 14u || \
    OPENJ7_ADC_SELECTOR_MAP > 14u || \
    OPENJ7_ADC_SELECTOR_MAP_ALT > 14u || \
    OPENJ7_ADC_SELECTOR_COOLANT > 14u || \
    OPENJ7_ADC_SELECTOR_VOLTAGE > 14u || \
    OPENJ7_ADC_SELECTOR_HIP > 14u
#error C509-L ADC selectors must be in the range 0..14
#endif

#if defined(OPENJ7_ADC_SELECTOR_AIR_TEMP) && \
    OPENJ7_ADC_SELECTOR_AIR_TEMP > 14u
#error C509-L IAT ADC selector must be in the range 0..14
#endif

#endif /* OPENJ7_SENSORS_CONFIG_H */
