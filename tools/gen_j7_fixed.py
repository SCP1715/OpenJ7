#!/usr/bin/env python3
"""Экспортирует единый BIN для ЭБУ/CTP, сохраняя адреса и ID исходной .j7."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import struct

from calibration_export_common import (
    DMRV_CELL_COUNT, DMRV_RECORD_INDEX, EXCLUDED_CALIBRATION_RECORD_INDICES,
    atomic_write, parse_ihx, sha256)
from gen_calibration_fixed import ROOT, IDENT_START, IDENT_END
from gen_j7 import (CALIBRATION_DISPLAY_NAME_OVERRIDES,
                    XOR_KEY, append_openj7_map, append_openj7_scalar,
                    apply_calibration_address_aliases, get_records,
                    patch_configuration_flag_labels, remove_records,
                    calibration_group_insertion_point,
                    record_parent_folder, write_fixed_string)


def linked_symbols(build: Path, placement: dict) -> dict[str, int]:
    symbols = {}
    prefixes = {}
    for line in (build / 'openj7-fixed.lk').read_text(encoding='utf-8').splitlines():
        if not line.endswith('.rel'):
            continue
        obj = Path(line)
        if obj.stem == 'calibration_fixed':
            break
        for name, size, flags in re.findall(r'^A (\S+) size (\S+) flags (\S+) addr \S+',
                                            obj.read_text(encoding='ascii'), re.M):
            if not int(flags, 16) & 8:
                prefixes[name] = prefixes.get(name, 0) + int(size, 16)
    absolute = False
    area = None
    for line in (build / 'calibration_fixed.rel').read_text(encoding='ascii').splitlines():
        if line.startswith('T '):
            break
        match = re.match(r'A (\S+) size \S+ flags (\S+) addr \S+', line)
        if match:
            area = match[1]
            absolute = bool(int(match[2], 16) & 8)
        match = re.match(r'S _(\w+) Def([0-9A-F]+)', line)
        if match:
            symbols[match[1]] = int(match[2], 16) + (0 if absolute else
                placement.get(area, 0) + prefixes.get(area, 0))
    return symbols


def patch_rpm_profile(output: bytearray, records: list[dict], maximum: int) -> int:
    if maximum == 10200:
        return 0
    if maximum not in (7470, 7650):
        raise ValueError(f"Неизвестный профиль RPM: {maximum}")
    limit_per_count = 30.0

    def replace_double(record: dict, offset: int, expected: float, new: float) -> None:
        position = int(record["payload_offset"], 16) + offset
        if struct.unpack_from("<d", output, position)[0] != expected:
            raise ValueError(f"Не совпадает поле шкалы RPM в записи {record['index']}")
        struct.pack_into("<d", output, position, new)

    axis_count = 0
    for record in records:
        if record.get("x_axis_table") in ("!001-613C-40", "!002-613C-40"):
            type_units = 2 if record["type"] == 1 else 3
            position = int(record["payload_offset"], 16) + 16 + 33 * type_units
            descriptor = record["x_axis_table"].encode("ascii")
            if output[position:position + 1 + len(descriptor)] != bytes([len(descriptor)]) + descriptor:
                raise ValueError(f"Не совпадает описание оси в записи {record['index']}")
            output[position + len(descriptor) - 1] = ord("3")
            axis_count += 1
        index = record["index"]
        if index == 454:  # Максимум шкалы прямого графика квантователя.
            replace_double(record, 350, 10200.0, float(maximum))
        elif index == 201:  # Предел и коэффициент кривой Launch.
            replace_double(record, 367, 10200.0, float(maximum))
            replace_double(record, 404, 40.0, limit_per_count)
        elif index in (203, 208, 302, 303, 304):
            replace_double(record, 75, 40.0, limit_per_count)
    return axis_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir', type=Path, default=ROOT / 'build-fixed-rc2')
    parser.add_argument('--template', type=Path,
                        default=ROOT.parents[2] / 'ref/j7esa_v0.4.9.j7')
    parser.add_argument('--manifest', type=Path,
                        default=ROOT / 'docs/spec/_generated/calibration_manifest.json')
    parser.add_argument('--source-bin', type=Path,
                        default=ROOT.parents[2] / 'ref/j7esa_v0.4.9_ram.bin')
    parser.add_argument('--name', default='OpenJ7-v1.0-RC2-fixed-eoi')
    parser.add_argument('--preserve-opaque-cs', action='store_true')
    args = parser.parse_args()
    if not args.preserve_opaque_cs:
        raise ValueError('Cs не пересчитывается: явно укажите --preserve-opaque-cs')
    build = args.build_dir
    manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    layout = json.loads((build / 'fixed-layout.json').read_text(encoding='utf-8'))
    placement = json.loads((build / 'placement.json').read_text(encoding='utf-8'))
    verification = json.loads((build / 'verification.json').read_text(encoding='utf-8'))
    if verification['calibration_mismatches'] or verification['stack_bytes'] < 150:
        raise ValueError('Сборка не прошла адресную проверку')
    memory = parse_ihx(build / 'openj7-fixed.ihx')
    if len(memory) != verification['occupied_ihx_bytes'] or max(memory) > 65535:
        raise ValueError('IHX изменился после проверки линковки')
    if any(memory.get(int(address)) != value for address, value in layout['expected_bytes'].items()):
        raise ValueError('Фиксированные байты не совпадают с проверенной раскладкой')
    source = args.source_bin.read_bytes()
    if sha256(source) != manifest['reference_bin']['sha256']:
        raise ValueError('Исходный BIN не совпадает с закреплённым SHA-256')
    report, template = get_records(args.template)
    if sha256(template) != manifest['j7']['sha256']:
        raise ValueError('Шаблон .j7 не совпадает с закреплённым SHA-256')
    symbols = linked_symbols(build, placement['placement'])
    for name, binding in layout['bindings'].items():
        if symbols[binding['storage']] != binding['storage_address']:
            raise ValueError(f"Неожиданное положение массива: {binding['storage']}")
    output = bytearray(template)
    rpm_maximum = layout.get('rpm_map_input_max', 10200)
    excluded = set(EXCLUDED_CALIBRATION_RECORD_INDICES)
    items = manifest['maps'] + manifest['parameters']
    bindings = []
    rotary = layout.get('rotary_engine', False)
    rotary_record_index = None
    configured_addresses = {name: binding['address'] for name, binding in layout['bindings'].items()}
    calibration_aliases = apply_calibration_address_aliases(
        [item for item in items if item['symbol'] in configured_addresses],
        configured_addresses, source)
    for item in items:
        record = report['records'][item['record_index']]
        if int(record['address_decoded'], 16) != int(item['address'], 16):
            raise ValueError(f"Manifest/.j7 расходятся: {item['record_index']}")
        if item.get('compile_flag') and not layout['large_pcn_maps']:
            excluded.add(item['record_index'])
            continue
        is_dmrv = int(item['record_index']) == DMRV_RECORD_INDEX
        if is_dmrv:
            start = int(layout['bindings'][item['symbol']]['address'])
            low, high = [int(part['address'], 16) for part in item['source_ranges']]
            if start != low or high != low + DMRV_CELL_COUNT:
                raise ValueError('DMRV planes are not linked at the J7ESA addresses')
            physical = bytes(memory[low + i] for i in range(DMRV_CELL_COUNT)) + bytes(
                memory[high + i] for i in range(DMRV_CELL_COUNT))
            expected_physical = source[low:low + DMRV_CELL_COUNT] + source[
                high:high + DMRV_CELL_COUNT]
            if physical != expected_physical:
                raise ValueError('DMRV split planes differ from the J7ESA source')
            logical = b''.join(
                bytes((memory[low + i], memory[high + i]))
                for i in range(DMRV_CELL_COUNT))
        elif item.get('source_encoding') == 'uint16-separated':
            low, high = [int(part['address'], 16) for part in item['source_ranges']]
            logical = b''.join(bytes((memory[low + i], memory[high + i]))
                               for i in range(DMRV_CELL_COUNT))
        else:
            start = int(item['source_ranges'][0]['address'], 16)
            logical = bytes(memory[start + i] for i in range(item['size_bytes']))
        expected_hash = item['sha256']
        if rpm_maximum in (7470, 7650) and item['symbol'] == 'Map_Rpm_Quantizer_256':
            profile = '7650' if rpm_maximum == 7650 else '7470'
            profile_data = (ROOT / f'calibration_data/rpm_quantizer_{profile}.inc').read_text(encoding='ascii')
            expected_hash = sha256(bytes(int(value) for value in profile_data.strip().rstrip(',').split(',')))
        if (item['symbol'] == 'Map_J7_195_faza_vpryska'
                and layout.get('injection_phase_convention') == 'EOI'):
            phase_start = int(layout['bindings'][item['symbol']]['address'])
            phase_data = bytes(
                int(layout['expected_bytes'][str(phase_start + index)])
                for index in range(item['size_bytes']))
            expected_hash = sha256(phase_data)
        if rotary and item['symbol'] == 'Map_Ignition_Dwell_Paired_16x16':
            profile_data = (ROOT / 'calibration_data/rpd_trailing_delay.inc').read_text(encoding='ascii')
            expected_hash = sha256(bytes(int(value) for value in profile_data.strip().rstrip(',').split(',')))
            payload = (ROOT / 'calibration_data/rpd_trailing_j7_payload.bin').read_bytes()
            offset = int(record['payload_offset'], 16)
            if len(payload) != record['record_length'] or payload[:16] != template[offset:offset + 16]:
                raise ValueError('Дескриптор РПД не совпадает с адресом и compare ID карты 404')
            output[offset:offset + len(payload)] = payload
            write_fixed_string(output, int(record['file_offset'], 16), 64, 'Запаздывание ведомой свечи РПД')
            rotary_record_index = record['index']
        if sha256(logical) != expected_hash:
            raise ValueError(f"Карта отличается от эталона: {item['symbol']}")
        linked_address = int(item['address'], 16)
        bindings.append({'source_record': item['record_index'], 'symbol': item['symbol'],
                         'source_address': item['address'],
                         'address': f"0x{linked_address:04X}", 'bytes_match': True,
                         'address_unchanged': True})
        display_name = CALIBRATION_DISPLAY_NAME_OVERRIDES.get(item['symbol'])
        if display_name:
            write_fixed_string(output, int(record['file_offset'], 16), 64, display_name)
    exported_records = [record for record in report['records']
                        if record['index'] not in excluded]
    rpm_axis_count = patch_rpm_profile(output, exported_records, rpm_maximum)
    patch_configuration_flag_labels(output, report['records'], layout['large_pcn_maps'])
    dmrv_item = next(item for item in items
                     if int(item['record_index']) == DMRV_RECORD_INDEX)
    dmrv_record = report['records'][DMRV_RECORD_INDEX]
    dmrv_data_address = int(layout['bindings'][dmrv_item['symbol']]['address'])
    dmrv_address = int(dmrv_record['address_decoded'], 16)
    if dmrv_data_address != 0xA358 or dmrv_address != 0xFFFFFF96:
        raise ValueError('DMRV must retain the J7ESA virtual address and split planes')
    # CTP 3.21 разрешает FFFFFF96 по шаблону чтения двух плоскостей.
    # Resolver ищет его от 0x0200 до 0x6000 и берёт адрес из байтов перед MOVC.
    ctp_dmrv_sites = []
    for offset in range(0x0200, 0x6001):
        if (memory.get(offset - 3) == 0x90
                and memory.get(offset - 2) == 0xA3
                and memory.get(offset - 1) == 0x58
                and [memory.get(offset + step) for step in (0, 1, 2, 3, 4, 6, 7, 8)]
                == [0x93, 0xC3, 0xC2, 0xAF, 0x25, 0xC5, 0xF0, 0x05]):
            ctp_dmrv_sites.append(offset)
    if not ctp_dmrv_sites:
        raise ValueError('CTP не найдёт тарировку ДМРВ: в зоне поиска нет ASM-шаблона J7ESA')

    output, filtered, index_map = remove_records(bytes(output), report, excluded)
    grouped_records = {}
    used_ids = {int(r['compare_id'], 16) for r in report['records'] if r.get('compare_id')}
    for item_index, calibration in enumerate(manifest['openj7_calibrations']):
        item = dict(calibration)
        values = item.get('values_by_cylinder_count', {}).get(str(layout['cylinder_count']), item['values'])
        if rotary and item['symbol'] == 'Map_Firing_Order':
            values = [1, 2, 3, 4]
            item.update(display_name='\u0420\u0430\u0441\u043f\u043e\u043b\u043e\u0436\u0435\u043d\u0438\u0435 \u043a\u0430\u043d\u0430\u043b\u043e\u0432 \u0441\u0432\u0435\u0447\u0435\u0439',
                        x_units='\u041a\u0430\u043d\u0430\u043b \u043a\u0430\u0442\u0443\u0448\u043a\u0438', value_units='\u041a\u043e\u0434 \u0441\u0432\u0435\u0447\u0438')
        item.update(values=values, width=len(values), height=1, size_bytes=len(values))
        address = symbols[item['symbol']]
        if bytes(value & 0xFF for value in values) != bytes(
                memory[address + i] for i in range(len(values))):
            raise ValueError('Байты пользовательской калибровки не совпали')
        append = append_openj7_scalar if item.get('kind') == 'scalar' else append_openj7_map
        appended, binding = append(output, template, report, item, address, used_ids)
        encoded_record = appended[len(output):]
        folder_name = item.get('parent_folder',
            '\u0414\u0430\u0442\u0447\u0438\u043a\u0438, \u043c\u0435\u0445\u0430\u043d\u0438\u0437\u043c\u044b')
        insert_offset, insert_index = calibration_group_insertion_point(
            filtered['records'], len(output), folder_name)
        group = grouped_records.setdefault(insert_index,
            {'offset': insert_offset, 'folder': folder_name, 'records': []})
        if group['offset'] != insert_offset:
            raise ValueError('Одна точка вставки .j7 имеет несколько смещений')
        if group['folder'] != folder_name:
            raise ValueError('Одна точка вставки .j7 относится к разным папкам')
        group['records'].append((item_index, encoded_record, binding))

    custom_bindings = [None] * len(manifest['openj7_calibrations'])
    custom_insertion_groups = []
    records_before = 0
    for insert_index in sorted(grouped_records):
        group = grouped_records[insert_index]
        target_index = insert_index + records_before
        for ordinal, (item_index, _encoded, binding) in enumerate(group['records']):
            binding['record_index'] = target_index + ordinal
            custom_bindings[item_index] = binding
        custom_insertion_groups.append({
            'source_record_index': insert_index,
            'target_record_index': target_index,
            'record_count': len(group['records']),
            'parent_folder': group['folder'],
        })
        records_before += len(group['records'])
    for group in sorted(grouped_records.values(),
                        key=lambda value: value['offset'], reverse=True):
        additions = b''.join(record for _item_index, record, _binding
                             in group['records'])
        offset = group['offset']
        output = output[:offset] + additions + output[offset:]
    image = bytes(memory.get(address, 0xFF) for address in range(65536))
    if layout.get('identity_profile') == 'ctp-identity-v1':
        expected_identity = bytes(layout['expected_bytes'][str(address)]
                                  for address in range(IDENT_START, IDENT_END))
        if image[IDENT_START:IDENT_END] != expected_identity:
            raise ValueError('Идентификация CTP не совпадает с fixed-layout manifest')
    elif image[IDENT_START:IDENT_END] != source[IDENT_START:IDENT_END]:
        raise ValueError('Идентификация не совпадает с исходным BIN')
    # Для CTP-профиля скрипт сборки добавляет хвост только в зарезервированное окно.
    bin_path, j7_path = build / (args.name + '.bin'), build / (args.name + '.j7')
    atomic_write(bin_path, image)
    atomic_write(j7_path, bytes(output))
    parsed, _ = get_records(j7_path)
    for item, custom_binding in zip(manifest['openj7_calibrations'],
                                    custom_bindings):
        record_index = custom_binding['record_index']
        record = parsed['records'][record_index]
        parent_folder = item.get('parent_folder',
            '\u0414\u0430\u0442\u0447\u0438\u043a\u0438, '
            '\u043c\u0435\u0445\u0430\u043d\u0438\u0437\u043c\u044b')
        expected_type = 3 if item.get('kind') == 'scalar' else 1
        if (record.get('type') != expected_type
                or record.get('name') != item['display_name']
                or record.get('address_decoded')
                != f"0x{symbols[item['symbol']]:08X}"
                or record_parent_folder(parsed['records'], record_index)
                != parent_folder):
            raise ValueError('Неверная привязка пользовательской калибровки .j7')
        if expected_type == 1:
            expected_const_type = {'uint8_t': 0, 'int8_t': 1}[item['c_type']]
            if (record.get('const_type') != expected_const_type
                    or record.get('x_points') != len(item['values'])
                    or record.get('x_start')
                    != float(item.get('x_start', 1.0))
                    or record.get('x_end')
                    != float(item.get('x_end', len(item['values'])))
                    or record.get('y_start')
                    != float(item.get('lower_limit', 1.0))
                    or record.get('y_end')
                    != float(item.get('upper_limit', len(item['values'])))):
                raise ValueError('Неверный дескриптор пользовательской карты .j7')
    if rotary:
        compare_id = report['records'][rotary_record_index]['compare_id']
        delay_record = next(r for r in parsed['records'] if r.get('compare_id') == compare_id)
        rpm_axis = '!002-613C-30' if rpm_maximum in (7470, 7650) else '!002-613C-40'
        if (delay_record['x_points'], delay_record['z_points'],
                delay_record['x_axis_table'], delay_record['z_axis_table']) != (
                16, 16, rpm_axis, '!004-6064-6066'):
            raise ValueError('Неверные оси карты запаздывания РПД')
    original_by_id = {r['compare_id']: r for r in report['records'] if r.get('compare_id')}
    unchanged = 0
    address_rebindings = []
    for record in parsed['records']:
        original = original_by_id.get(record.get('compare_id'))
        if original and record.get('type') in (1, 2, 3):
            original_index = int(original['index'])
            expected_address = (f"0x{dmrv_address:08X}"
                                if original_index == DMRV_RECORD_INDEX
                                else original['address_decoded'])
            if record['address_decoded'] != expected_address:
                raise ValueError('Export bound a calibration to an unexpected address')
            if original_index == DMRV_RECORD_INDEX:
                if record.get('const_type') != 6 or record.get('table_size_bytes_candidate') != 512:
                    raise ValueError('MAF descriptor does not match the J7ESA type-6 curve')
                address_rebindings.append({
                    'source_record': DMRV_RECORD_INDEX,
                    'source_virtual_address': original['address_decoded'],
                    'linked_address': expected_address,
                    'storage': 'J7ESA split planes: low at 0xA358, high at 0xA458',
                    'physical_ranges': ['0xA358-0xA457', '0xA458-0xA557'],
                    'values_match': True,
                })
            else:
                unchanged += 1
    result = {'records': parsed['record_count'], 'parser_warnings': parsed['warnings'],
              'original_bindings': len(bindings), 'custom_bindings': custom_bindings,
              'custom_insertion_groups': custom_insertion_groups,
              'original_addresses_unchanged': unchanged,
              'address_rebindings': address_rebindings,
              'calibration_aliases': calibration_aliases,
              'rpm_map_input_max': rpm_maximum, 'rotary_engine': rotary,
              'rpm_stock_axis_handles': rpm_axis_count,
              'renamed_folders': filtered.get('renamed_folders', []),
              'excluded_source_records': sorted(excluded),
              'identity_bytes_match': 173, 'bin_sha256': sha256(image),
              'identity_profile': layout.get('identity_profile'),
              'programming_date': layout.get('build_date'),
              'j7_sha256': sha256(bytes(output)),
              'bin_is_linker_image': layout.get('identity_profile') != 'ctp-identity-v1',
              'footer_reserved_for_postlink': layout.get('identity_profile') == 'ctp-identity-v1',
              'bindings': bindings, 'firmware_and_ctp_use_same_bin': True,
              'cs': 'Исходные Cs сохранены. Изменённые названия флагов и новые записи требуют проверки в CTP.'}
    atomic_write(build / (args.name + '.addresses.json'), json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(f"Export: {bin_path}; {j7_path}; records={parsed['record_count']}; "
          f"bindings={len(bindings)}+{len(custom_bindings)}; warnings={len(parsed['warnings'])}; "
          'identity=173/173; CTP Cs requires validation')


if __name__ == '__main__':
    main()
