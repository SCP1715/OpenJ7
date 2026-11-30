#include "calibration.h"

/* Неравномерная шкала проверяет обе ветви округления и переносы адресов. */
static OPENJ7_CODE_CONST const uint8_t points[256] = {
    11u, 84u, 157u, 230u, 47u, 120u, 193u, 10u, 83u, 156u, 229u, 46u, 119u, 192u, 9u, 82u,
    155u, 228u, 45u, 118u, 191u, 8u, 81u, 154u, 227u, 44u, 117u, 190u, 7u, 80u, 153u, 226u,
    43u, 116u, 189u, 6u, 79u, 152u, 225u, 42u, 115u, 188u, 5u, 78u, 151u, 224u, 41u, 114u,
    187u, 4u, 77u, 150u, 223u, 40u, 113u, 186u, 3u, 76u, 149u, 222u, 39u, 112u, 185u, 2u,
    75u, 148u, 221u, 38u, 111u, 184u, 1u, 74u, 147u, 220u, 37u, 110u, 183u, 0u, 73u, 146u,
    219u, 36u, 109u, 182u, 255u, 72u, 145u, 218u, 35u, 108u, 181u, 254u, 71u, 144u, 217u, 34u,
    107u, 180u, 253u, 70u, 143u, 216u, 33u, 106u, 179u, 252u, 69u, 142u, 215u, 32u, 105u, 178u,
    251u, 68u, 141u, 214u, 31u, 104u, 177u, 250u, 67u, 140u, 213u, 30u, 103u, 176u, 249u, 66u,
    139u, 212u, 29u, 102u, 175u, 248u, 65u, 138u, 211u, 28u, 101u, 174u, 247u, 64u, 137u, 210u,
    27u, 100u, 173u, 246u, 63u, 136u, 209u, 26u, 99u, 172u, 245u, 62u, 135u, 208u, 25u, 98u,
    171u, 244u, 61u, 134u, 207u, 24u, 97u, 170u, 243u, 60u, 133u, 206u, 23u, 96u, 169u, 242u,
    59u, 132u, 205u, 22u, 95u, 168u, 241u, 58u, 131u, 204u, 21u, 94u, 167u, 240u, 57u, 130u,
    203u, 20u, 93u, 166u, 239u, 56u, 129u, 202u, 19u, 92u, 165u, 238u, 55u, 128u, 201u, 18u,
    91u, 164u, 237u, 54u, 127u, 200u, 17u, 90u, 163u, 236u, 53u, 126u, 199u, 16u, 89u, 162u,
    235u, 52u, 125u, 198u, 15u, 88u, 161u, 234u, 51u, 124u, 197u, 14u, 87u, 160u, 233u, 50u,
    123u, 196u, 13u, 86u, 159u, 232u, 49u, 122u, 195u, 12u, 85u, 158u, 231u, 48u, 121u, 194u,
};

static uint16_t random_state = 0xACE1u;

static uint16_t next_random(void)
{
    random_state = (uint16_t)((random_state >> 1)
        ^ ((random_state & 1u) != 0u ? 0xB400u : 0u));
    return random_state;
}

static uint8_t reference_linear(uint8_t count, uint8_t index,
    uint8_t fraction, uint8_t OPENJ7_IDATA *result)
{
    uint8_t base;
    uint8_t next;
    uint16_t product;

    if (count == 0u || index >= count
            || (fraction != 0u && (uint16_t)index + 1u >= count)) {
        return 0u;
    }
    base = points[index];
    if (fraction == 0u) {
        *result = base;
        return 1u;
    }
    next = points[index + 1u];
    if (next >= base) {
        product = (uint16_t)((uint16_t)(next - base) * fraction + 128u);
        *result = (uint8_t)(base + (product >> 8));
    } else {
        product = (uint16_t)(base - next) * fraction;
        *result = (uint8_t)(base - (product >> 8));
    }
    return 1u;
}

int main(void)
{
    uint16_t iteration;
    uint16_t value;
    uint8_t factor;
    uint8_t count;
    uint8_t index;
    uint8_t fraction;
    uint8_t actual;
    uint8_t expected;
    uint8_t actual_status;
    uint8_t expected_status;
    int32_t signed_product;
    int16_t signed_expected;

    for (iteration = 0u; iteration < 4096u; ++iteration) {
        value = next_random();
        factor = (uint8_t)next_random();
        if (Calibration_Multiply_U16_Q8(value, factor)
                != (uint16_t)(((uint32_t)value * factor) >> 8)) {
            return 1;
        }
        signed_product = (int32_t)(int16_t)value * factor;
        signed_expected = signed_product < 0
            ? (int16_t)(-(((-signed_product) + 255L) >> 8))
            : (int16_t)(signed_product >> 8);
        if (Calibration_Signed_Q8_Step((int16_t)value, factor)
                != signed_expected) {
            return 2;
        }
        count = (uint8_t)next_random();
        index = (uint8_t)next_random();
        fraction = (uint8_t)next_random();
        actual = 0xA5u;
        expected = 0xA5u;
        expected_status = reference_linear(count, index, fraction, &expected);
        actual_status = Calibration_Linear_Sample(points,
            count, index, fraction, &actual);
        if (actual_status != expected_status || actual != expected) {
            return 3;
        }
    }
    for (iteration = 0u; iteration < 256u; ++iteration) {
        factor = (uint8_t)iteration;
        if (Calibration_Multiply_U16_Q8(0xFFFFu, factor)
                    != (uint16_t)(((uint32_t)0xFFFFu * factor) >> 8)
                || Calibration_Multiply_U16_Q8(0u, factor) != 0u
                || Calibration_Signed_Q8_Step(-32768, factor)
                    != (int16_t)(-(int16_t)((uint16_t)factor << 7))) {
            return 4;
        }
        actual = 0xA5u;
        expected = points[factor];
        actual_status = Calibration_Linear_Sample(points, 255u,
            factor, 0u, &actual);
        if (factor == 255u) {
            if (actual_status != 0u || actual != 0xA5u) {
                return 5;
            }
        } else if (actual_status != 1u || actual != expected) {
            return 6;
        }
    }
    actual = 0xA5u;
    if (Calibration_Linear_Sample(0, 2u, 0u, 1u, &actual) != 0u
            || actual != 0xA5u
            || Calibration_Linear_Sample(points, 2u, 0u, 1u, 0) != 0u) {
        return 7;
    }
    return 0;
}
