import itertools
import random
import unittest


def asm_mean(values):
    # Побайтовая модель ADD/RRC/ADDC из DIAG_DD, включая переносы.
    def add(a, b, carry=0):
        result = a + b + carry
        return result & 255, result >> 8

    def rrc(a, carry):
        return (a >> 1) | (carry << 7), a & 1

    a, carry = add(values[0], values[1])
    b, carry = rrc(a, carry)
    a, carry = rrc(values[2], carry)
    a, carry = add(a & 127, b, carry)
    b, carry = rrc(a, carry)
    a, carry = rrc(values[3], carry)
    a, carry = rrc(a, carry)
    a, _ = add(a & 63, b, carry)
    return a


def c_mean(values):
    mean = (values[0] + values[1]) >> 1
    mean = (mean + ((values[2] + 1) >> 1)) >> 1
    return mean + ((values[3] + 2) >> 2)


class KnockDiagnosticRoundingTest(unittest.TestCase):
    def test_c_expression_matches_instruction_carries(self):
        boundaries = (0, 1, 2, 3, 7, 8, 127, 128, 254, 255)
        for values in itertools.product(boundaries, repeat=4):
            self.assertEqual(c_mean(values), asm_mean(values), values)
        random_source = random.Random(67)
        for _ in range(10000):
            values = tuple(random_source.randrange(256) for _ in range(4))
            self.assertEqual(c_mean(values), asm_mean(values), values)

    def test_not_an_arithmetic_average(self):
        values = (0, 0, 0, 2)
        self.assertEqual(asm_mean(values), 1)
        self.assertNotEqual(asm_mean(values), sum(values) // 4)


if __name__ == '__main__':
    unittest.main()
