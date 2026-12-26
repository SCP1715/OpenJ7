#include "calibration.h"
#include "calibration_data.h"

/* Выборы и пределы пока остаются интеграционными заглушками Stage 4. */
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_DEBUG)
uint8_t Calibration_Mock_RpmCoordinate(uint16_t crank_interval)
{
    /* Это только проекция для компиляционных mock-тестов, не шкала RPM.
     * TODO: Stage 4 — связать захват таймера с подтверждённой координатой.
     */
    return (uint8_t)((crank_interval >> 8) & 0xF0u);
}

uint8_t Calibration_Mock_ThrottleCoordinate(uint8_t adc_code)
{
    /* TODO: Stage 4 — заменить реальной таблицей квантования .j7. */
    return (uint8_t)(adc_code & 0xF0u);
}

uint8_t Calibration_Mock_PressureCoordinate(uint8_t adc_code)
{
    /* TODO: Stage 4 — заменить реальной таблицей квантования .j7. */
    return (uint8_t)(adc_code & 0xF0u);
}

uint8_t Calibration_Mock_TemperatureIndex(uint8_t adc_code)
{
    /* Индекс подходит только к тестовой 16-точечной заглушке. */
    return (uint8_t)(adc_code >> 4);
}
#endif

#if defined(OPENJ7_LARGE_PCN_MAPS) || defined(OPENJ7_TEST_ALL) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_EEPROM) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_DEBUG)
#if defined(OPENJ7_LARGE_PCN_MAPS)
static uint8_t Calibration_Map_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t width, uint8_t height, uint8_t x_index, uint8_t x_fraction,
    uint8_t y_index, uint8_t y_fraction,
    uint16_t OPENJ7_IDATA *result)
{
    uint16_t base;
    uint16_t weighted_sum;
    uint8_t weight_00;
    uint8_t weight_10;
    uint8_t weight_01;
    uint8_t weight_11;

    if (cells == 0 || x_index >= width || y_index >= height) {
        return 0u;
    }

    base = (uint16_t)((uint16_t)y_index * width + x_index);

    /* Keep the portable reader inside the supplied surface extent. */
    if ((x_fraction != 0u && (uint8_t)(x_index + 1u) >= width)
        || (y_fraction != 0u && (uint8_t)(y_index + 1u) >= height)) {
        return 0u;
    }

    if (x_fraction == 0u && y_fraction == 0u) {
        *result = (uint16_t)((uint16_t)cells[base] << 8);
        return 1u;
    }

    /* Быстрый путь ниже обрабатывает коэффициент 16*16. В остальных случаях
     * вес каждого угла помещается в байт, поэтому точная Q4-сумма обходится
     * без широких умножений на 8051.
     */
    weight_00 = (uint8_t)((uint16_t)(16u - x_fraction)
        * (uint16_t)(16u - y_fraction));
    weighted_sum = (uint16_t)((uint16_t)cells[base] * weight_00);

    if (x_fraction != 0u) {
        weight_10 = (uint8_t)((uint16_t)x_fraction
            * (uint16_t)(16u - y_fraction));
        weighted_sum = (uint16_t)(weighted_sum
            + (uint16_t)((uint16_t)cells[base + 1u] * weight_10));
    }
    if (y_fraction != 0u) {
        weight_01 = (uint8_t)((uint16_t)(16u - x_fraction)
            * (uint16_t)y_fraction);
        weighted_sum = (uint16_t)(weighted_sum
            + (uint16_t)((uint16_t)cells[base + width] * weight_01));
        if (x_fraction != 0u) {
            weight_11 = (uint8_t)((uint16_t)x_fraction
                * (uint16_t)y_fraction);
            weighted_sum = (uint16_t)(weighted_sum
                + (uint16_t)((uint16_t)cells[base + width + 1u]
                    * weight_11));
        }
    }

    *result = weighted_sum;
    return 1u;
}
#else
/* В обычной прошивке все поверхности имеют размер 16×16; фиксированная
 * геометрия убирает из горячего пути перемножение координат на ширину.
 */
static uint8_t Calibration_Map_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_q4, uint8_t y_q4, uint16_t OPENJ7_IDATA *result)
{
    uint8_t x_index = (uint8_t)(x_q4 >> 4);
    uint8_t y_index = (uint8_t)(y_q4 >> 4);
    uint8_t x_fraction = (uint8_t)(x_q4 & 0x0Fu);
    uint8_t y_fraction = (uint8_t)(y_q4 & 0x0Fu);
    uint8_t base = (uint8_t)((y_index << 4) + x_index);
    uint16_t weighted_sum;
    uint8_t weight;

    if (cells == 0 || (x_index == 0x0Fu && x_fraction != 0u)
            || (y_index == 0x0Fu && y_fraction != 0u)) {
        return 0u;
    }

    if (x_fraction == 0u && y_fraction == 0u) {
        *result = (uint16_t)((uint16_t)cells[base] << 8);
        return 1u;
    }

    weight = (uint8_t)((uint16_t)(16u - x_fraction)
        * (uint16_t)(16u - y_fraction));
    weighted_sum = (uint16_t)((uint16_t)cells[base] * weight);
    if (x_fraction != 0u) {
        weight = (uint8_t)((uint16_t)x_fraction
            * (uint16_t)(16u - y_fraction));
        weighted_sum = (uint16_t)(weighted_sum
            + (uint16_t)((uint16_t)cells[base + 1u] * weight));
    }
    if (y_fraction != 0u) {
        weight = (uint8_t)((uint16_t)(16u - x_fraction)
            * (uint16_t)y_fraction);
        weighted_sum = (uint16_t)(weighted_sum
            + (uint16_t)((uint16_t)cells[base + 16u] * weight));
        if (x_fraction != 0u) {
            weight = (uint8_t)((uint16_t)x_fraction
                * (uint16_t)y_fraction);
            weighted_sum = (uint16_t)(weighted_sum
                + (uint16_t)((uint16_t)cells[base + 17u] * weight));
        }
    }

    *result = weighted_sum;
    return 1u;
}
#endif
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_EEPROM) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_DEBUG)
uint8_t Calibration_Map16_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_q4, uint8_t y_q4, uint16_t OPENJ7_IDATA *result)
{
#if defined(OPENJ7_LARGE_PCN_MAPS)
    return Calibration_Map_WeightedSum(cells, 16u, 16u,
        (uint8_t)(x_q4 >> 4), (uint8_t)(x_q4 & 0x0Fu),
        (uint8_t)(y_q4 >> 4), (uint8_t)(y_q4 & 0x0Fu), result);
#else
    return Calibration_Map_WeightedSum(cells, x_q4, y_q4, result);
#endif
}

#if defined(OPENJ7_LARGE_PCN_MAPS)
uint8_t Calibration_Map32x16_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_q4, uint16_t OPENJ7_IDATA *result)
{
    return Calibration_Map_WeightedSum(cells, 32u, 16u,
        (uint8_t)((x_packed & 0xF8u) >> 3),
        (uint8_t)((x_packed & 0x07u) << 1),
        (uint8_t)(y_q4 >> 4), (uint8_t)(y_q4 & 0x0Fu), result);
}

uint8_t Calibration_Map32x32_WeightedSum(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_packed, uint16_t OPENJ7_IDATA *result)
{
    return Calibration_Map_WeightedSum(cells, 32u, 32u,
        (uint8_t)((x_packed & 0xF8u) >> 3),
        (uint8_t)((x_packed & 0x07u) << 1),
        (uint8_t)((y_packed & 0xF8u) >> 3),
        (uint8_t)((y_packed & 0x07u) << 1), result);
}
#endif
#endif

#if defined(OPENJ7_LARGE_PCN_MAPS)
uint8_t Calibration_Map32x16_Sample(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_q4, uint8_t OPENJ7_IDATA *result)
{
    uint16_t weighted_sum;

    if (result == 0 || !Calibration_Map_WeightedSum(cells, 32u, 16u,
            (uint8_t)((x_packed & 0xF8u) >> 3),
            (uint8_t)((x_packed & 0x07u) << 1),
            (uint8_t)(y_q4 >> 4), (uint8_t)(y_q4 & 0x0Fu),
            &weighted_sum)) {
        return 0u;
    }
    *result = (uint8_t)(weighted_sum >> 8);
    return 1u;
}

uint8_t Calibration_Map32x32_Sample(Calibration_Map_Ptr cells,
    uint8_t x_packed, uint8_t y_packed, uint8_t OPENJ7_IDATA *result)
{
    uint16_t weighted_sum;

    if (result == 0 || !Calibration_Map_WeightedSum(cells, 32u, 32u,
            (uint8_t)((x_packed & 0xF8u) >> 3),
            (uint8_t)((x_packed & 0x07u) << 1),
            (uint8_t)((y_packed & 0xF8u) >> 3),
            (uint8_t)((y_packed & 0x07u) << 1), &weighted_sum)) {
        return 0u;
    }
    *result = (uint8_t)(weighted_sum >> 8);
    return 1u;
}
#endif

#if defined(__SDCC_STACK_AUTO)
uint8_t Calibration_Linear_Sample(Calibration_Map_Ptr cells, uint8_t count,
    uint8_t index, uint8_t fraction, uint8_t OPENJ7_IDATA *result) __naked
{
    /* ABI SDCC small/stack-auto: DPTR — CODE, остальные аргументы под RET.
     * Сохраняем R0/R4..R7, в том числе при --callee-saves этого reader. */
    __asm
        push ar0
        push ar4
        push ar5
        push ar6
        push ar7
        mov a,sp
        add a,#-7
        mov r0,a
        mov ar5,@r0
        dec r0
        mov ar6,@r0
        dec r0
        mov ar7,@r0
        dec r0
        mov a,@r0
        jz 00190$
        mov a,dpl
        orl a,dph
        jz 00190$
        mov a,r6
        clr c
        subb a,r5
        jnc 00190$
        mov a,r7
        jz 00110$
        mov a,r6
        inc a
        clr c
        subb a,r5
        jnc 00190$
00110$:
        mov a,r6
        add a,dpl
        mov dpl,a
        clr a
        addc a,dph
        mov dph,a
        clr a
        movc a,@a+dptr
        mov r4,a
        mov a,r7
        jz 00130$
        inc dptr
        clr a
        movc a,@a+dptr
        clr c
        subb a,r4
        jnc 00120$
        cpl a
        inc a
        mov b,r7
        mul ab
        mov a,r4
        clr c
        subb a,b
        sjmp 00140$
00120$:
        mov b,r7
        mul ab
        add a,#0x80
        mov a,r4
        addc a,b
        sjmp 00140$
00130$:
        mov a,r4
00140$:
        mov ar0,@r0
        mov @r0,a
        mov dpl,#1
        sjmp 00199$
00190$:
        mov dpl,#0
00199$:
        pop ar7
        pop ar6
        pop ar5
        pop ar4
        pop ar0
        ret
    __endasm;
}
#else
uint8_t Calibration_Linear_Sample(Calibration_Map_Ptr cells, uint8_t count,
    uint8_t index, uint8_t fraction, uint8_t OPENJ7_IDATA *result)
{
    uint8_t base;
    uint8_t next;
    uint8_t difference;
    uint16_t product;

    if (cells == 0 || result == 0 || count == 0u || index >= count
        || (fraction != 0u && index + 1u >= count)) {
        return 0u;
    }

    base = cells[index];
    if (fraction == 0u) {
        *result = base;
        return 1u;
    }

    next = cells[index + 1u];
    if (next >= base) {
        difference = (uint8_t)(next - base);
        product = (uint16_t)((uint16_t)difference * fraction + 128u);
        *result = (uint8_t)(base + (uint8_t)(product >> 8));
    } else {
        difference = (uint8_t)(base - next);
        product = (uint16_t)((uint16_t)difference * fraction);
        *result = (uint8_t)(base - (uint8_t)(product >> 8));
    }
    return 1u;
}
#endif

OPENJ7_BIT Calibration_Throttle_Quantize(uint8_t raw,
    uint8_t OPENJ7_IDATA *result)
{
    if (result == 0 || raw >= Map_Throttle_Quantizer_101_COUNT) {
        return 0u;
    }
    *result = Map_Throttle_Quantizer_101[raw];
    return 1u;
}

uint8_t Calibration_Rpm_Runtime(uint16_t rpm)
{
    uint16_t remainder;
    uint8_t scaled_rpm = 0u;
    uint8_t bit = 8u;

    if (rpm > OPENJ7_RPM_SCALE_MAX) {
        rpm = (uint16_t)OPENJ7_RPM_SCALE_MAX;
    }
    /* Делим rpm*256 на MAX_RPM двоичным шагом; остаток позволяет точно
     * получить floor(rpm*255/MAX_RPM), не используя 32-битную арифметику. */
    remainder = rpm;
    do {
        scaled_rpm <<= 1;
        remainder <<= 1;
        if (remainder >= OPENJ7_RPM_SCALE_MAX) {
            remainder = (uint16_t)(remainder - OPENJ7_RPM_SCALE_MAX);
            scaled_rpm |= 1u;
        }
    } while (--bit != 0u);
    if (remainder < rpm) {
        --scaled_rpm;
    }
    return Map_Rpm_Quantizer_256[(uint8_t)scaled_rpm];
}

uint8_t Calibration_Rpm_Runtime32(uint16_t rpm)
{
    return Calibration_Rpm_Q4_To_Runtime32(Calibration_Rpm_Runtime(rpm));
}

uint8_t Calibration_Rpm_Quantize_6(uint16_t rpm)
{
    return rpm > 1532u ? 0xFFu : (uint8_t)((rpm + 3u) / 6u);
}

uint8_t Calibration_Blend_Q8(uint8_t current, uint8_t target,
    uint8_t weight)
{
    uint8_t difference;
    uint16_t product;

    if (target >= current) {
        difference = (uint8_t)(target - current);
        product = (uint16_t)difference * weight;
        return (uint8_t)(current + (uint8_t)(product >> 8));
    }

    difference = (uint8_t)(current - target);
    product = (uint16_t)difference * weight;
    return (uint8_t)(current - (uint8_t)(product >> 8));
}

int16_t Calibration_Signed_Q8_Step(int16_t difference,
    uint8_t coefficient)
{
    uint16_t scaled = Calibration_Multiply_U16_Q8(
        (uint16_t)difference, coefficient);

    /* Для отрицательного word unsigned-произведение содержит лишние
     * 65536*coefficient; после Q8-сдвига вычитаем 256*coefficient. */
    if (difference < 0) {
        scaled = (uint16_t)(scaled - ((uint16_t)coefficient << 8));
    }
    return (int16_t)scaled;
}

#if defined(__SDCC_STACK_AUTO)
uint16_t Calibration_Multiply_U16_Q8(uint16_t value, uint8_t factor) __naked
{
    /* Два MUL AB дают тот же младший word от (value*factor)>>8.
     * R0 сохраняется; остальные регистры R1..R7 не затрагиваются. */
    __asm
        push ar0
        mov a,sp
        add a,#-3
        mov r0,a
        mov b,@r0
        mov a,dpl
        mul ab
        push b
        mov b,@r0
        mov a,dph
        mul ab
        pop dpl
        add a,dpl
        mov dpl,a
        mov a,b
        addc a,#0
        mov dph,a
        pop ar0
        ret
    __endasm;
}
#else
uint16_t Calibration_Multiply_U16_Q8(uint16_t value, uint8_t factor)
{
    uint16_t high_product = (uint16_t)(value >> 8) * factor;
    uint16_t low_product = (uint16_t)(value & 0x00FFu) * factor;

    return (uint16_t)(high_product + (low_product >> 8));
}
#endif

OPENJ7_BIT Calibration_Map16_Sample(Calibration_Map_Ptr cells, uint8_t x_q4,
    uint8_t y_q4, uint8_t OPENJ7_IDATA *result)
{
#if defined(OPENJ7_LARGE_PCN_MAPS)
    uint16_t weighted_sum;

    if (result == 0 || !Calibration_Map_WeightedSum(cells,
            16u, 16u, (uint8_t)(x_q4 >> 4), (uint8_t)(x_q4 & 0x0Fu),
            (uint8_t)(y_q4 >> 4), (uint8_t)(y_q4 & 0x0Fu),
            &weighted_sum)) {
        return 0u;
    }

    *result = (uint8_t)(weighted_sum >> 8);
    return 1u;
#else
    uint8_t x_fraction = (uint8_t)(x_q4 & 0x0Fu);
    uint8_t y_fraction = (uint8_t)(y_q4 & 0x0Fu);
    uint8_t base = (uint8_t)((y_q4 & 0xF0u) + (x_q4 >> 4));
    uint8_t weight;
    uint16_t weighted_sum;

    /* 0xF0 — последняя точка. Ненулевая дробь требует соседа. */
    if (!result || !cells || x_q4 > 0xF0u || y_q4 > 0xF0u) {
        return 0u;
    }
    cells += base;
    if (x_fraction == 0u && y_fraction == 0u) {
        *result = cells[0];
        return 1u;
    }

    weight = (uint8_t)((uint16_t)(16u - x_fraction)
        * (uint16_t)(16u - y_fraction));
    weighted_sum = (uint16_t)((uint16_t)cells[0] * weight);
    if (x_fraction != 0u) {
        weight = (uint8_t)((uint16_t)x_fraction
            * (uint16_t)(16u - y_fraction));
        weighted_sum = (uint16_t)(weighted_sum
            + (uint16_t)((uint16_t)cells[1u] * weight));
    }
    if (y_fraction != 0u) {
        weight = (uint8_t)((uint16_t)(16u - x_fraction)
            * (uint16_t)y_fraction);
        weighted_sum = (uint16_t)(weighted_sum
            + (uint16_t)((uint16_t)cells[16u] * weight));
        if (x_fraction != 0u) {
            weight = (uint8_t)((uint16_t)x_fraction
                * (uint16_t)y_fraction);
            weighted_sum = (uint16_t)(weighted_sum
                + (uint16_t)((uint16_t)cells[17u] * weight));
        }
    }

    *result = (uint8_t)(weighted_sum >> 8);
    return 1u;
#endif
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
uint16_t Test_Interpolate(uint8_t map_index_x, uint8_t map_index_y)
{
    uint8_t result;

    if (map_index_x >= 16u || map_index_y >= 16u
        || !Calibration_Map16_Sample(Calibration_BCN_Throttle,
            (uint8_t)(map_index_x << 4), (uint8_t)(map_index_y << 4),
            &result)) {
        return 0xFFFFu;
    }

    return (uint16_t)result;
}

uint16_t Test_Interpolate_Q4(uint8_t x_q4, uint8_t y_q4)
{
    uint16_t weighted_sum;

    if (!Calibration_Map16_WeightedSum(Calibration_BCN_Throttle, x_q4,
            y_q4, &weighted_sum)) {
        return 0xFFFFu;
    }

    return weighted_sum;
}
#endif

/* Pass the CODE base in DPTR before adding the index, including page-aligned curves. */
uint16_t Calibration_Read_U16(Calibration_Map_U16_Ptr cells, uint8_t index)
{
    return cells[index];
}

uint8_t Calibration_Read_Curve(Calibration_Map_Ptr cells, uint8_t index)
{
    return cells[index];
}

uint16_t Calibration_MulDiv_U16(uint16_t value, uint16_t factor, uint16_t divisor)
{
    uint32_t result = ((uint32_t)value * factor) / divisor;
    return result > 0xFFFFUL ? 0xFFFFu : (uint16_t)result;
}
