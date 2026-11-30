import unittest


class PageRangeEquivalenceTest(unittest.TestCase):
    def test_every_16bit_address_and_length(self):
        for address in range(65536):
            for length in range(256):
                common = (0 < length <= 16 and address < 512
                          and (address & 15) + length <= 16)
                original = common and length <= 512 - address
                if common != original:
                    self.fail((address, length))


if __name__ == '__main__':
    unittest.main()
