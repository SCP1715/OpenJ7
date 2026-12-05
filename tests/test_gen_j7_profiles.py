import hashlib
import json
import struct
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_j7 import (  # noqa: E402
    append_openj7_map,
    append_openj7_scalar,
    apply_calibration_address_aliases,
    clear_large_pcn_flags,
    export_excluded_record_indices,
    patch_configuration_flag_labels,
    remove_records,
    select_profile_items,
)
from gen_a2l import (  # noqa: E402
    a2l_storage,
    raw_limits,
    select_a2l_items,
)
from gen_calibration_fixed import fixed_flag_value  # noqa: E402
from build_ctp_rc2 import CODE_RESERVED_RANGES  # noqa: E402
from calibration_export_common import (  # noqa: E402
    EXCLUDED_CALIBRATION_RECORD_INDICES, FLAG_STORAGE_BASE,
    relocated_flag_addresses,
)


class GenJ7ProfileTest(unittest.TestCase):
    def test_small_pcn_profile_clears_both_large_map_selectors(self):
        self.assertEqual(fixed_flag_value(0x5F02, 0x41, False, False),
                         0x41)
        self.assertEqual(fixed_flag_value(0x5F02, 0x49, False, False),
                         0x41)
        self.assertEqual(fixed_flag_value(0x5F02, 0x59, True, False),
                         0x59)

    @staticmethod
    def _seed_template(record_type, payload_length):
        data = bytearray(b"CTM\x03\x01\x00" + bytes(16))
        record_start = len(data)
        data.extend(bytes([0xA5]) * (69 + payload_length))
        data[record_start] = 0
        data[record_start + 65] = 1
        data[record_start + 66] = record_type
        data[record_start + 67:record_start + 69] = payload_length.to_bytes(
            2, "little")
        return bytes(data), {
            "records": [{
                "index": 0,
                "type": record_type,
                "const_type": 0,
                "file_offset": f"0x{record_start:08X}",
                "payload_offset": f"0x{record_start + 69:08X}",
                "record_length": payload_length,
                "compare_id": "0x00000001",
            }],
        }

    def test_firing_order_custom_record_uses_identity_conversion(self):
        template, report = self._seed_template(1, 430)
        item = {
            "symbol": "Map_Firing_Order",
            "display_name": "Порядок работы цилиндров",
            "values": [1, 3, 4, 2],
            "size_bytes": 4,
            "level": 1,
            "x_units": "Цилиндр",
            "value_units": "Номер цилиндра",
        }

        output, _ = append_openj7_map(b"", template, report, item, 0xF000)
        payload_offset = 69
        conversion_offset = payload_offset + 380

        self.assertEqual(struct.unpack_from("<5d", output, conversion_offset),
                         (1.0, 0.0, 0.0, 1.0, 0.0))
        self.assertEqual(output[conversion_offset + 40:conversion_offset + 48],
                         bytes(8))
        self.assertEqual(struct.unpack_from("<H", output,
                                           payload_offset + 16 + 322 + 2)[0], 0)

    def test_sync_tooth_custom_scalar_uses_identity_conversion(self):
        template, report = self._seed_template(3, 101)
        item = {
            "symbol": "Sync_Crank_TDC_Tooth",
            "kind": "scalar",
            "c_type": "uint8_t",
            "size_bytes": 1,
            "values": [20],
            "display_name": "Зуб синхронизации ВМТ ДПКВ",
            "units": "зуб",
            "lower_limit": 1,
            "upper_limit": 60,
            "level": 1,
        }

        output, _ = append_openj7_scalar(b"", template, report, item, 0xF100)
        conversion_offset = 69 + 51

        self.assertEqual(struct.unpack_from("<5d", output, conversion_offset),
                         (1.0, 0.0, 0.0, 1.0, 0.0))
        self.assertEqual(output[conversion_offset + 40:conversion_offset + 48],
                         bytes(8))

    def test_injector_static_scalar_324_is_exported_as_uword(self):
        manifest_path = ROOT / "docs/spec/_generated/calibration_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        scalar = next(item for item in manifest["parameters"]
                      if item.get("record_index") == 324)
        fuel_source = (ROOT / "src/fuel.c").read_text(encoding="utf-8")

        self.assertEqual(scalar["address"], "0x00005F24")
        self.assertEqual(scalar["size_bytes"], 2)
        self.assertEqual(scalar["encoding"], "uint16-le")
        self.assertNotIn(324, EXCLUDED_CALIBRATION_RECORD_INDICES)
        self.assertEqual(a2l_storage(scalar), "UWORD")
        self.assertEqual(raw_limits(scalar), (0, 65535))
        self.assertIn("Calibration_Injector_Static_Coefficient_Bytes[0]",
                      fuel_source)
        self.assertIn("Calibration_Injector_Static_Coefficient_Bytes[1]",
                      fuel_source)

        fixed_exporter = (ROOT / "tools/gen_j7_fixed.py").read_text(
            encoding="utf-8")
        self.assertIn("items = manifest['maps'] + manifest['parameters']",
                      fixed_exporter)
        self.assertNotIn("UNUSED_TEMPLATE_CALIBRATION_ADDRESSES",
                         fixed_exporter)

    def test_unread_scalar_428_is_removed_from_exported_j7(self):
        excluded = export_excluded_record_indices([], set())
        self.assertIn(428, excluded)

        data = bytearray(b"CTM\x03\x01\x00" + bytes(16))
        start = len(data)
        name = "Время контроля 2 напряжения питания".encode("cp1251")
        payload_offset = start + 69
        data.extend(bytes([len(name)]))
        data.extend(name.ljust(64, b"\0"))
        data.extend(bytes([2, 3]))
        data.extend((1).to_bytes(2, "little"))
        data.extend(b"\0")
        report = {
            "records": [{
                "index": 428,
                "name": "Время контроля 2 напряжения питания",
                "file_offset": f"0x{start:08X}",
                "payload_offset": f"0x{payload_offset:08X}",
                "record_length": 1,
            }],
            "record_count": 1,
        }

        filtered, filtered_report, _ = remove_records(
            bytes(data), report, excluded)

        self.assertEqual(filtered, bytes(data[:22]))
        self.assertEqual(filtered_report["records"], [])
        self.assertEqual(filtered_report["record_count"], 0)

    def test_unread_scalar_428_address_is_available_to_code(self):
        self.assertFalse(any(start <= 0x5FE6 < end
                             for start, end in CODE_RESERVED_RANGES))

    def test_firing_order_manifest_uses_cylinder_numbers(self):
        manifest_path = ROOT / "docs/spec/_generated/calibration_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        firing_order = next(
            item for item in manifest["openj7_calibrations"]
            if item.get("symbol") == "Map_Firing_Order")

        self.assertEqual(firing_order["values_by_cylinder_count"]["4"],
                         [1, 3, 4, 2])
        self.assertEqual(firing_order["values_by_cylinder_count"]["8"],
                         [1, 8, 4, 3, 6, 5, 7, 2])

    def test_large_pcn_calibrations_follow_compile_profile(self):
        items = [
            {"symbol": "small", "record_index": 1},
            {"symbol": "large_a", "record_index": 2,
             "compile_flag": "OPENJ7_LARGE_PCN_MAPS"},
            {"symbol": "large_b", "record_index": 3,
             "compile_flag": "OPENJ7_LARGE_PCN_MAPS"},
        ]

        included, excluded = select_profile_items(items, set())
        self.assertEqual([item["symbol"] for item in included], ["small"])
        self.assertEqual([item["symbol"] for item in excluded],
                         ["large_a", "large_b"])

        included, excluded = select_profile_items(
            items, {"OPENJ7_LARGE_PCN_MAPS"})
        self.assertEqual([item["symbol"] for item in included],
                         ["small", "large_a", "large_b"])
        self.assertEqual(excluded, [])

    def test_record_removal_preserves_container_and_rebases_indices(self):
        data = bytearray(b"CTM\x03\x01\x00" + bytes(16))
        records = []
        for index, (name, kind, payload) in enumerate((
                ("keep-before", 0, b"folder"),
                ("omit", 1, b"compiled-out-map"),
                ("keep-after", 0, b"another-folder"))):
            start = len(data)
            encoded_name = name.encode("cp1251")
            payload_offset = start + 69
            data.extend(bytes([len(encoded_name)]))
            data.extend(encoded_name.ljust(64, b"\0"))
            data.extend(bytes([1, kind]))
            data.extend(len(payload).to_bytes(2, "little"))
            data.extend(payload)
            records.append({
                "index": index,
                "name": name,
                "file_offset": f"0x{start:08X}",
                "payload_offset": f"0x{payload_offset:08X}",
                "record_length": len(payload),
            })

        report = {"records": records, "record_count": len(records)}
        filtered, filtered_report, index_map = remove_records(
            bytes(data), report, {1})

        self.assertEqual(filtered[:22], bytes(data[:22]))
        self.assertEqual([item["name"] for item in filtered_report["records"]],
                         ["keep-before", "keep-after"])
        self.assertEqual(index_map, {0: 0, 2: 1})
        self.assertEqual(filtered_report["record_count"], 2)
        second = filtered_report["records"][1]
        self.assertEqual(int(second["file_offset"], 16),
                         int(filtered_report["records"][0]["file_offset"], 16)
                         + 69 + len(b"folder"))

    def test_record_removal_renames_ecusystems_root_folder_to_openj7(self):
        data = bytearray(b"CTM\x03\x01\x00" + bytes(16))
        records = []
        entries = (
            ("ecusystems.ru      ", 1, 0, b""),
            ("Идентификационные данные 1", 1, 5, b"identity"),
            ("Флаги комплектации", 1, 4, b"flags"),
        )
        for index, (name, level, kind, payload) in enumerate(entries):
            start = len(data)
            encoded_name = name.encode("cp1251")
            payload_offset = start + 69
            data.extend(bytes([len(encoded_name)]))
            data.extend(encoded_name.ljust(64, b"\0"))
            data.extend(bytes([level, kind]))
            data.extend(len(payload).to_bytes(2, "little"))
            data.extend(payload)
            records.append({
                "index": index,
                "name": name,
                "level": level,
                "type": kind,
                "file_offset": f"0x{start:08X}",
                "payload_offset": f"0x{payload_offset:08X}",
                "record_length": len(payload),
            })

        filtered, filtered_report, index_map = remove_records(
            bytes(data), {"records": records, "record_count": len(records)}, set())

        expected = bytearray(data)
        encoded_name = b"OpenJ7"
        expected[22] = len(encoded_name)
        expected[23:87] = encoded_name.ljust(64, b"\0")
        self.assertEqual(filtered, bytes(expected))
        self.assertEqual([item["name"] for item in filtered_report["records"]],
                         ["OpenJ7", entries[1][0], entries[2][0]])
        self.assertEqual(index_map, {0: 0, 1: 1, 2: 2})
        self.assertEqual(filtered_report["record_count"], 3)
        self.assertEqual(filtered_report["renamed_folders"], [{
            "index": 0, "old_name": entries[0][0], "new_name": "OpenJ7",
        }])

    def test_large_pcn_selector_bits_are_cleared_only_in_small_profile(self):
        image = bytearray(0x10000)
        flag_rebindings = [
            {"source_address": "0x5F02", "export_address": "0xFFC9"},
        ]
        image[0xFFC9] = 0xFF

        result = clear_large_pcn_flags(image, flag_rebindings, False)
        self.assertEqual(image[0xFFC9] & 0x18, 0x00)
        self.assertEqual(result["cleared_mask"], "0x18")

        image[0xFFC9] = 0x18
        result = clear_large_pcn_flags(image, flag_rebindings, True)
        self.assertEqual(image[0xFFC9] & 0x18, 0x18)
        self.assertEqual(result["cleared_mask"], "0x00")

    def test_configuration_editor_exposes_implemented_flags(self):
        addresses = [
            "0x00005F03", "0x00005F02", "0x00005F01",
            "0x00006051", "0x00006052",
        ]
        labels_base = 69 + 564
        payload_length = 564 + len(addresses) * 8 * 65
        output = bytearray(69 + payload_length)
        record = {
            "type": 4,
            "name": "Флаги комплектации",
            "address_entries_decoded": addresses,
            "payload_offset": "0x45",
            "record_length": payload_length,
        }
        for slot in range(len(addresses)):
            for bit in range(8):
                offset = labels_base + (slot * 8 + bit) * 65
                output[offset] = 4
                output[offset + 1:offset + 5] = b"Keep"

        patch_configuration_flag_labels(output, [record], False)

        def read_label(address, bit):
            slot = addresses.index(address)
            offset = labels_base + (slot * 8 + bit) * 65
            length = output[offset]
            return bytes(output[offset + 1:offset + 1 + length]).decode("cp1251")

        self.assertEqual(read_label("0x00005F02", 3), "")
        self.assertEqual(read_label("0x00005F02", 4), "")
        self.assertEqual(read_label("0x00005F01", 2), "Keep")
        self.assertEqual(
            read_label("0x00005F01", 4),
            "Не экстраполировать результат работы лямбда-регулятора")
        self.assertEqual(read_label("0x00005F01", 5),
                         "Таблица самообучения по давлению")
        self.assertEqual(read_label("0x00005F01", 6), "Keep")
        self.assertEqual(read_label("0x00006051", 2), "Соленоид наддува")
        self.assertEqual(
            read_label("0x00006052", 2),
            "Не применять коррекцию асинхронной подачи по ТОЖ")
        self.assertEqual(read_label("0x00006052", 6),
                         "Асинхронное обогащение при ускорении")

    def test_a2l_keeps_boost_calibration_records_visible(self):
        items = [{"record_index": index} for index in range(223, 238)]
        visible = select_a2l_items(items)
        self.assertEqual(
            [item["record_index"] for item in visible],
            list(range(223, 238)))

    def test_runtime_flag_relocation_order_matches_ctm_configuration(self):
        addresses = [0x6051, 0x6052, 0x60DE, 0x5F00,
                     0x5F01, 0x5F02, 0x5F03]
        records = [{"type": 4,
                    "address_entries_decoded": [f"0x{address:08X}"]}
                   for address in addresses]
        self.assertEqual(
            relocated_flag_addresses(records),
            {address: FLAG_STORAGE_BASE + index
             for index, address in enumerate(addresses)})

    def test_confirmed_map_alias_uses_active_reader_address(self):
        items = [
            {"record_index": 135, "symbol": "Map_135",
             "address": "0x8508", "size_bytes": 39, "shape": "1D",
             "sha256": "same"},
            {"record_index": 334, "symbol": "Map_334",
             "address": "0x8508", "size_bytes": 39, "shape": "1D",
             "sha256": "same"},
        ]
        addresses = {"Map_135": 0x8100, "Map_334": 0x8200}

        aliases = apply_calibration_address_aliases(items, addresses)

        self.assertEqual(addresses["Map_334"], 0x8100)
        self.assertEqual(aliases[0]["alias_of_symbol"], "Map_135")

        items[1]["sha256"] = "different"
        with self.assertRaises(ValueError):
            apply_calibration_address_aliases(items, addresses)

        block = bytes(range(256))
        data = bytes(0x7AC7) + block
        items = [
            {"record_index": key, "symbol": f"Map_{key}", "address": "0x7AC7",
             "size_bytes": size, "sha256": hashlib.sha256(block[:size]).hexdigest()}
            for key, size in ((246, 256), (255, 160))
        ]
        addresses = {"Map_246": 0x8100, "Map_255": 0x8200}
        apply_calibration_address_aliases(items, addresses, data)
        self.assertEqual(addresses["Map_255"], 0x8100)
        items[1]["sha256"] = items[0]["sha256"]
        with self.assertRaises(ValueError):
            apply_calibration_address_aliases(items, addresses, data)


if __name__ == "__main__":
    unittest.main()
