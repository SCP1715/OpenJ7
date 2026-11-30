import tempfile
import unittest
from pathlib import Path

from calibration_export_common import (
    CALIBRATION_LINKER_ALIASES,
    load_linked_addresses,
)


def item(record_index, symbol, address, size_bytes):
    return {
        "record_index": record_index,
        "symbol": symbol,
        "address": address,
        "size_bytes": size_bytes,
        "c_type": "uint8_t",
    }


def write_linker_fixture(root, records):
    symbols_path = root / "calibration_data.sym"
    map_path = root / "firmware.map"
    linkable = [row for row in records
                if row["record_index"] not in CALIBRATION_LINKER_ALIASES]
    symbol_lines = []
    map_lines = []
    for index, row in enumerate(linkable):
        offset = index * 4
        symbol_lines.append(f" 1 _{row['symbol']} {offset:04X} GR")
        map_lines.append(
            f"C: {0xC000 + offset:08X} _{row['symbol']} calibration_data")
    symbols_path.write_text("\n".join(symbol_lines), encoding="cp1252")
    map_path.write_text("\n".join(map_lines), encoding="cp1252")
    return map_path, symbols_path


class CalibrationExportAliasTests(unittest.TestCase):
    def test_resolves_macro_aliases_to_physical_symbols(self):
        targets = {
            203: item(203, "Calibration_Scalar_J7_203", "0x605C", 1),
            246: item(246, "Map_J7_246", "0x7AC7", 256),
            240: item(240, "Map_J7_240", "0x9BC7", 256),
            254: item(254, "Map_J7_254", "0x63D3", 256),
            135: item(135, "Map_J7_135", "0x8508", 39),
        }
        alias_sizes = {208: 1, 255: 160, 256: 256, 267: 256,
                       276: 256, 302: 1, 315: 256, 316: 256, 334: 39}
        records = list(targets.values())
        for alias_index, target_index in CALIBRATION_LINKER_ALIASES.items():
            target = targets[target_index]
            records.append(item(alias_index, f"Alias_{alias_index}",
                                target["address"], alias_sizes[alias_index]))

        for index in range(10):
            records.append(item(900 + index, f"Direct_{index}",
                                f"0x{0xA000 + index:04X}", 1))

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            map_path, symbols_path = write_linker_fixture(root, records)

            addresses = load_linked_addresses(map_path, symbols_path, records)

        self.assertEqual(set(CALIBRATION_LINKER_ALIASES), {
            208, 255, 256, 267, 276, 302, 315, 316, 334,
        })
        for alias_index, target_index in CALIBRATION_LINKER_ALIASES.items():
            alias = next(row for row in records
                         if row["record_index"] == alias_index)
            target = targets[target_index]
            self.assertEqual(addresses[alias["symbol"]],
                             addresses[target["symbol"]])

    def test_rejects_alias_with_different_source_address(self):
        records = [item(203, "Calibration_Scalar_J7_203", "0x605C", 1),
                   item(208, "Alias_208", "0x605D", 1)]
        for index in range(10):
            records.append(item(900 + index, f"Direct_{index}",
                                f"0x{0xA000 + index:04X}", 1))

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            map_path, symbols_path = write_linker_fixture(root, records)

            with self.assertRaisesRegex(ValueError, "Alias 208 несовместим"):
                load_linked_addresses(map_path, symbols_path, records)


if __name__ == "__main__":
    unittest.main()
