"""Регрессионные проверки диапазонов читателей калибровок для CTP."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))

SPEC = importlib.util.spec_from_file_location(
    "calibration_reader_range_check",
    TOOLS / "test_calibration_reader_ranges.py",
)
assert SPEC is not None and SPEC.loader is not None
reader_check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader_check)


def _record_manifest() -> dict:
    records = [
        {
            "record_index": record_index,
            "address": f"0x{0x3000 + record_index:04X}",
            "symbol": f"CAL_{record_index}",
        }
        for record_index in (32, 48, 49, 95, 176, 332)
    ]
    return {"maps": records, "parameters": [
        {"record_index": k, "symbol": f"CAL_{k}", "address": hex(0x3000 + k)}
        for k in (336, 434, 463, 464, 465)
    ]}


def _mov_dptr(address: int) -> bytes:
    return bytes((0x90, address >> 8, address & 0xFF))


def _image(manifest: dict, out_of_range_record: int | None = None) -> bytes:
    image = bytearray(b"\x00" * 0x10000)
    image[0:3] = bytes((0x02, 0x0C, 0x00))  # reset -> 0x0C00
    base_by_record = {
        item["record_index"]: int(item["address"], 16)
        for item in manifest["maps"]
    }

    code = bytearray()
    for record_index, base in base_by_record.items():
        if record_index != out_of_range_record:
            code.extend(_mov_dptr(base))
    code.extend(b"\x02\x10\x00")
    params = b"".join(_mov_dptr(int(item["address"], 16)) + b"\xe4\x93"
                      for item in manifest["parameters"]) + b"\x22"
    image[0x1000:0x1000 + len(params)] = params
    image[0x0C00:0x0C00 + len(code)] = code

    if out_of_range_record is not None:
        # ADC vector reaches an otherwise out-of-window reader at 0x2000.
        image[0x0043:0x0046] = bytes((0x02, 0x20, 0x00))
        image[0x2000:0x2004] = _mov_dptr(base_by_record[out_of_range_record]) + b"\x22"
    return bytes(image)


class CalibrationReaderRangeContractTests(unittest.TestCase):
    def test_accepts_reachable_readers_inside_ctp_windows(self):
        manifest = _record_manifest()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image_path = directory / "valid.bin"
            manifest_path = directory / "manifest.json"
            image_path.write_bytes(_image(manifest))
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            report = reader_check.check_image(image_path, manifest_path)

        self.assertEqual(len(report), len(manifest["maps"]) + len(manifest["parameters"]))
        self.assertTrue(all("0x0C" in row for row in report[:len(manifest["maps"])]))

    def test_complete_standard_profile_and_custom_reader(self):
        manifest_path = ROOT / "docs/spec/_generated/calibration_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        items = [v for v in manifest["maps"] + manifest["parameters"] if not v.get("compile_flag")]
        bindings = [dict(source_record=v["record_index"], symbol=v["symbol"], address=v["address"])
                    for v in items]
        custom = [dict(symbol=v["symbol"], address=hex(0xFA00 + i * 8))
                  for i, v in enumerate(manifest["openj7_calibrations"])]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "fixed-layout.json").write_text('{"large_pcn_maps": false}', encoding="utf-8")
            (directory / "test.addresses.json").write_text(
                json.dumps(dict(bindings=bindings, custom_bindings=custom)), encoding="utf-8")
            image = bytearray(65536)
            image[:3] = bytes.fromhex("02 10 00")
            code = bytearray()
            for item in bindings + custom:
                base = int(item["address"], 16)
                code.extend(_mov_dptr(0xA358 if base == 0xFFFFFF96 else base) + b"\xe4\x93")
            code.append(0x22)
            image[0x1000:0x1000 + len(code)] = code
            path = directory / "test.bin"
            path.write_bytes(image)
            counts = {}
            reader_check.check_image(path, manifest_path, expected_count=425, counts=counts)
            self.assertEqual(counts["calibration_reader_count"], 425)
            self.assertEqual(counts["ctps1_axis_window_count"], 425)
            image[0x1000 + len(code) - 6] = 0x22
            path.write_bytes(image)
            with self.assertRaisesRegex(ValueError, "424/425"):
                reader_check.check_image(path, manifest_path, expected_count=425)

    def check_fixture(self, manifest, image):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (directory / "test.bin").write_bytes(image)
            return reader_check.check_image(directory / "test.bin", directory / "manifest.json")

    def test_missing_parameter_cannot_be_replaced_by_duplicate(self):
        manifest = _record_manifest()
        image = _image(manifest).replace(_mov_dptr(0x3000 + 465), _mov_dptr(0x3000 + 464))
        with self.assertRaisesRegex(ValueError, r"10/11.*\nJ7 465"):
            self.check_fixture(manifest, image)

    def test_previous_rc5_rejects_exactly_four_out_of_window(self):
        manifest = _record_manifest()
        image = bytearray(_image(manifest))
        image[0x1000:0x1003] = bytes.fromhex("02 6D 5C")
        for pc, k in ((0x6D5C, 463), (0x6D62, 464), (0x6D68, 465),
                      (0x7DFA, 336), (0x7E1F, 434)):
            image[pc:pc+3] = _mov_dptr(0x3000 + k)
        image[0x7E22:0x7E26] = _mov_dptr(0x3000 + 465) + b"\x22"
        image[0x6D6B:0x6D6E] = bytes.fromhex("02 7D FA")
        image[0x7DFD:0x7E00] = bytes.fromhex("02 7E 1F")
        image[0x43:0x46] = bytes.fromhex("02 33 D8")
        image[0x33D8:0x33DC] = _mov_dptr(0x3000 + 465) + b"\x22"
        with self.assertRaisesRegex(ValueError, "7/11") as error:
            self.check_fixture(manifest, image)
        self.assertEqual({line.split()[1] for line in str(error.exception).splitlines()[1:]},
                         {"336", "434", "463", "464"})

    def test_movx_write_does_not_count_as_code_reader(self):
        manifest = _record_manifest()
        image = bytearray(_image(manifest))
        image[0x1017] = 0xF0
        with self.assertRaisesRegex(ValueError, "J7 465"):
            self.check_fixture(manifest, image)

    def test_rejects_reachable_reader_outside_ctp_windows(self):
        manifest = _record_manifest()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            image_path = directory / "out-of-range.bin"
            manifest_path = directory / "manifest.json"
            image_path.write_bytes(_image(manifest, out_of_range_record=32))
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "вне окон Ctps1.dll"):
                reader_check.check_image(image_path, manifest_path)


if __name__ == "__main__":
    unittest.main()
