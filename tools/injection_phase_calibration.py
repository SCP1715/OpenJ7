"""Статический пересчёт карты SOI в целевую карту EOI."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path


PHASE_MAP_SIZE = 16 * 16
STANDARD_VOLTAGE_Q4 = 0x80
TIMER2_TICK_US = 6
SOURCE_RPM_INTERVAL_MIN = 16

_GBC_MINIMUM = "Calibration_Scalar_J7_144_minimum_dlya_kvantovaniya_gbc"
_GBC_STEP = "Calibration_Scalar_J7_145_shag_kvantovaniya_gbc"
_GBC_MAXIMUM = "Calibration_Scalar_J7_146_maksimalnoe_gbc"
_INJECTOR_STATIC = "Calibration_Injector_Static_Coefficient_Bytes"
_INJECTOR_PRESSURE = "Map_Injector_Pressure_Surface_16x16"
_INJECTOR_RPM = "Map_Injector_Time_Correction_32"
_INJECTOR_VOLTAGE = "Map_Injector_Voltage_Correction_16"
_INJECTOR_MINIMUM = "Calibration_Injector_Minimum_Time_Bytes"
_INJECTOR_PAIRED_ADDITION = "Calibration_Injector_Paired_Addition"
_INJECTOR_INITIAL_FACTOR = (
    "Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska")
_START_LARGE_FUEL = "Map_J7_010_bolshaya_tsiklovaya_podacha"
_START_THROTTLE_CORRECTION = "Map_J7_012_korrektsiya_po_drosselyu"
_START_TIME_CORRECTION = "Map_J7_014_korrektsiya_po_vremeni_prokrutki"
_START_GBC = "Calibration_Scalar_J7_018_tsilindrovoe_gbc_na_puske"


def read_byte_include(path: Path) -> list[int]:
    values = [int(value.strip(), 0) for value in
              path.read_text(encoding="ascii").strip().rstrip(",").split(",")]
    if len(values) != 256 or any(value < 0 or value > 0xFF for value in values):
        raise ValueError(f"Некорректный 256-байтовый include: {path}")
    return values


def _calibration(calibrations: Mapping[str, Sequence[int]], symbol: str,
                 count: int) -> Sequence[int]:
    values = calibrations.get(symbol)
    if values is None or len(values) != count:
        raise ValueError(f"Калибровка {symbol} должна содержать {count} значений")
    return values


def _rpm_coordinate(rpm: int, rpm_max: int,
                    quantizer: Sequence[int]) -> int:
    if rpm < 0:
        raise ValueError("RPM не может быть отрицательным")
    if len(quantizer) != 256:
        raise ValueError("Квантователь RPM должен содержать 256 значений")
    bounded_rpm = min(rpm, rpm_max)
    scaled = bounded_rpm * 255 // rpm_max
    return quantizer[scaled]


def _phase_map_column(rpm: int, rpm_max: int,
                      quantizer: Sequence[int]) -> int:
    coordinate = _rpm_coordinate(rpm, rpm_max, quantizer)
    return ((coordinate + 8) & 0xF0) >> 4


def _representative_rpm_samples_by_column(
        rpm_max: int, quantizer: Sequence[int]) -> list[tuple[int, int]]:
    """Возвращает RPM и захваченный интервал для середины каждой колонки."""
    intervals_by_column: list[dict[int, list[int]]] = [
        {} for _ in range(16)]
    for interval in range(SOURCE_RPM_INTERVAL_MIN, 0x10000):
        raw_rpm = 1_000_000 // interval
        map_rpm = min(raw_rpm, rpm_max)
        column = _phase_map_column(map_rpm, rpm_max, quantizer)
        intervals_by_column[column].setdefault(map_rpm, []).append(interval)

    samples = []
    for column, intervals_by_rpm in enumerate(intervals_by_column):
        rpms = sorted(intervals_by_rpm)
        if not rpms:
            raise ValueError(
                f"Профиль RPM не выбирает колонку карты фазы {column}")
        rpm = rpms[(len(rpms) - 1) // 2]
        intervals = intervals_by_rpm[rpm]
        interval = min(intervals,
                       key=lambda item: abs(item * rpm - 1_000_000))
        samples.append((rpm, interval))
    return samples


def _gbc_coordinate(value: int, minimum: int, step: int,
                    maximum: int) -> int:
    value = min(value, maximum)
    if value < minimum:
        return 0
    coordinate = ((value - minimum) >> 3) * step >> 8
    return min(coordinate, 0xF0)


def _representative_gbc_samples_by_row(
        minimum: int, step: int, maximum: int) -> list[tuple[int, int]]:
    """Берёт медианное наполнение в каждой реально выбираемой строке."""
    fills_by_row: list[list[int]] = [[] for _ in range(16)]
    for fill in range(maximum + 1):
        coordinate = _gbc_coordinate(fill, minimum, step, maximum)
        row = ((coordinate + 8) & 0xF0) >> 4
        fills_by_row[row].append(fill)

    samples = []
    for row, fills in enumerate(fills_by_row):
        if not fills:
            raise ValueError(f"Профиль GBC не выбирает строку {row}")
        fill = fills[(len(fills) - 1) // 2]
        samples.append((fill, _gbc_coordinate(fill, minimum, step, maximum)))
    return samples


def _base_fuel_request(filtered_fill: int, crank_interval: int) -> int:
    if filtered_fill < 0 or filtered_fill > 0xFFFF:
        raise ValueError("Отфильтрованное наполнение должно быть uint16")
    if crank_interval <= 0 or crank_interval > 0xFFFF:
        raise ValueError("Интервал ДПКВ должен быть uint16 и не равен нулю")
    # MOD06 starts from the 16-bit F82E fill. FF48 is a separate MOD00
    # byte output and is not the injector-duration input.
    return filtered_fill


def _sample_map16_q4(values: Sequence[int], x_q4: int, y_q4: int) -> int:
    """Повторяет целочисленную билинейную выборку Map16 в прошивке."""
    if len(values) != PHASE_MAP_SIZE:
        raise ValueError("Поверхность должна содержать 16 × 16 значений")
    if x_q4 < 0 or x_q4 > 0xF0 or y_q4 < 0 or y_q4 > 0xF0:
        raise ValueError("Координаты Map16 должны быть в диапазоне 0..0xF0")

    x_index, x_fraction = divmod(x_q4, 0x10)
    y_index, y_fraction = divmod(y_q4, 0x10)
    base = y_index * 16 + x_index
    weighted = values[base] * (16 - x_fraction) * (16 - y_fraction)
    if x_fraction:
        weighted += values[base + 1] * x_fraction * (16 - y_fraction)
    if y_fraction:
        weighted += values[base + 16] * (16 - x_fraction) * y_fraction
        if x_fraction:
            weighted += values[base + 17] * x_fraction * y_fraction
    return weighted >> 8


def _injector_time_factor(
        rpm_q4: int, gbc_q4: int,
        calibrations: Mapping[str, Sequence[int]]) -> tuple[int, int]:
    """Возвращает raw A071 и интерполированный коэффициент A051."""
    pressure_surface = _calibration(calibrations, _INJECTOR_PRESSURE, 256)
    correction = _calibration(calibrations, _INJECTOR_RPM, 32)
    a071_raw = _sample_map16_q4(pressure_surface, rpm_q4, gbc_q4)
    index, fraction = divmod(a071_raw, 8)
    weight = fraction << 5
    next_value = (pressure_surface[0] if index == 31
                  else correction[index + 1])
    factor = ((256 - weight) * correction[index]
              + weight * next_value) >> 8
    return a071_raw, factor


def _steady_injector_pulse_units(
        request: int, rpm_q4: int,
        calibrations: Mapping[str, Sequence[int]],
        gbc_q4: int = 0x80,
        paired_mode: bool = False,
        voltage_q4: int = STANDARD_VOLTAGE_Q4) -> int:
    static_bytes = _calibration(calibrations, _INJECTOR_STATIC, 2)
    voltage_correction = _calibration(calibrations, _INJECTOR_VOLTAGE, 16)
    minimum_bytes = _calibration(calibrations, _INJECTOR_MINIMUM, 2)
    initial_factor = _calibration(
        calibrations, _INJECTOR_INITIAL_FACTOR, 1)[0]
    paired_addition = _calibration(
        calibrations, _INJECTOR_PAIRED_ADDITION, 1)[0]

    if paired_mode:
        request >>= 1
    correction = request * (initial_factor ^ 0x80) >> 8
    if initial_factor & 0x80:
        request = min(request + correction, 0xFFFF)
    else:
        request = correction

    static_coefficient = static_bytes[0] | (static_bytes[1] << 8)
    value = request * static_coefficient >> 16

    _, time_factor = _injector_time_factor(
        rpm_q4, gbc_q4, calibrations)
    value = value * time_factor >> 8

    voltage_index = voltage_q4 >> 4
    voltage_fraction = (voltage_q4 & 0x0F) << 4
    voltage_addition = voltage_correction[voltage_index]
    if voltage_fraction != 0:
        voltage_next = voltage_correction[voltage_index + 1]
        if voltage_next >= voltage_addition:
            voltage_addition += (
                (voltage_next - voltage_addition) * voltage_fraction + 128
            ) >> 8
        else:
            voltage_addition -= (
                (voltage_addition - voltage_next) * voltage_fraction
            ) >> 8
    value += voltage_addition
    if paired_mode:
        value += paired_addition

    minimum = minimum_bytes[0] | (minimum_bytes[1] << 8)
    return min(max(value, minimum), 0xBFFF)


def _standard_start_request(calibrations: Mapping[str, Sequence[int]]) -> int:
    """Запрос первого большого пускового такта по маршруту J7ESA."""
    request = _calibration(calibrations, _START_LARGE_FUEL, 39)[0]
    throttle_factor = _calibration(
        calibrations, _START_THROTTLE_CORRECTION, 16)[0]
    time_factor = _calibration(
        calibrations, _START_TIME_CORRECTION, 64)[1]
    request = request * throttle_factor >> 8
    return request * time_factor >> 8


def convert_start_soi_to_eoi(
        value: int, rpm_max: int, quantizer: Sequence[int],
        calibrations: Mapping[str, Sequence[int]]) -> tuple[int, dict]:
    """Пересчитывает скаляр пусковой фазы для стандартного холодного пуска.

    Зафиксированы первые большие пусковые циклы, минимальная температура
    (индекс 0), закрытый дроссель, 200 RPM, 14 В и фазированный впрыск.
    """
    gbc_minimum = _calibration(calibrations, _GBC_MINIMUM, 1)[0]
    gbc_step = _calibration(calibrations, _GBC_STEP, 1)[0]
    gbc_maximum = _calibration(calibrations, _GBC_MAXIMUM, 1)[0]
    start_fill = _calibration(calibrations, _START_GBC, 1)[0]
    rpm_q4 = _rpm_coordinate(200, rpm_max, quantizer)
    gbc_q4 = _gbc_coordinate(
        start_fill, gbc_minimum, gbc_step, gbc_maximum)
    request = _standard_start_request(calibrations)
    pulse = _steady_injector_pulse_units(
        request, rpm_q4, calibrations, gbc_q4=gbc_q4, paired_mode=False)
    ticks = pulse + pulse // 3
    shift = (ticks * TIMER2_TICK_US * 200 // 1_000_000) % 120
    converted = (int(value) + shift) % 120
    return converted, {
        "start_request": request,
        "start_fill": start_fill,
        "rpm": 200,
        "rpm_coordinate_q4": rpm_q4,
        "paired_mode": False,
        "injector_pulse_units": pulse,
        "injector_ticks": ticks,
        "injector_duration_us": ticks * TIMER2_TICK_US,
        "phase_shift_steps": shift,
    }


def convert_soi_map_to_eoi(
        values: Sequence[int], rpm_max: int, quantizer: Sequence[int],
        calibrations: Mapping[str, Sequence[int]]) -> tuple[list[int], dict]:
    """Пересчитывает SOI в EOI с длительностью отдельно для каждой ячейки.

    Модель повторяет целочисленные формулы запроса топлива и коррекций
    форсунки. Условия: установившийся прогретый режим, нейтральные коррекции
    температуры и лямбды, 14 В, без пуска, ХХ, парного впрыска и переходных
    добавок. Сдвиг использует фактическую ширину Compare в тиках Timer2;
    номинальный шаг таймера при 16 МГц равен 6 мкс.
    """
    if len(values) != PHASE_MAP_SIZE:
        raise ValueError("Карта фазы должна содержать 16 × 16 значений")
    if rpm_max <= 0:
        raise ValueError("Максимум RPM должен быть положительным")

    gbc_minimum = _calibration(calibrations, _GBC_MINIMUM, 1)[0]
    gbc_step = _calibration(calibrations, _GBC_STEP, 1)[0]
    gbc_maximum = _calibration(calibrations, _GBC_MAXIMUM, 1)[0]
    rpm_samples = _representative_rpm_samples_by_column(rpm_max, quantizer)
    gbc_samples = _representative_gbc_samples_by_row(
        gbc_minimum, gbc_step, gbc_maximum)

    result: list[int] = []
    pulse_units: list[int] = []
    pulse_ticks: list[int] = []
    pulse_us: list[int] = []
    shift_steps: list[int] = []
    for row, (fill, gbc_coordinate) in enumerate(gbc_samples):
        for column, (rpm, crank_interval) in enumerate(rpm_samples):
            rpm_q4 = _rpm_coordinate(rpm, rpm_max, quantizer)
            request = _base_fuel_request(fill, crank_interval)
            pulse = _steady_injector_pulse_units(
                request, rpm_q4, calibrations, gbc_q4=gbc_coordinate)
            ticks = pulse + pulse // 3
            duration_us = ticks * TIMER2_TICK_US
            shift = (duration_us * rpm // 1_000_000) % 120
            shifted = (int(values[row * 16 + column]) + shift) % 120
            result.append(shifted)
            pulse_units.append(pulse)
            pulse_ticks.append(ticks)
            pulse_us.append(duration_us)
            shift_steps.append(shift)

    details = {
        "standard_conditions": {
            "rpm_representative": (
                "median reachable RPM in each phase-map column; "
                "interval follows Sensor_Get_F94A_RPM"),
            "gbc_representative": (
                "median fill selecting each phase-map row"),
            "timer2_tick_us_nominal": TIMER2_TICK_US,
            "timer2_registers": {
                "PRSC": "0xD5", "CTCON": "0xC3", "T2CON": "0x85"},
            "voltage_coordinate_q4": STANDARD_VOLTAGE_Q4,
            "temperature_and_lambda_q7": 0x80,
            "gtc_surface_and_transient_additions": 0,
            "idle_start_and_paired_injection": False,
            "fuel_request_source": (
                "16-bit F82E filtered cylinder fill; FF48 is a separate "
                "normalized MOD00 byte output and is not consumed by MOD06"),
            "included_calibrations": [
                _INJECTOR_STATIC, _INJECTOR_PRESSURE, _INJECTOR_RPM,
                _INJECTOR_VOLTAGE, _INJECTOR_MINIMUM,
            ],
            "injector_correction_path": (
                "A071(RPM_Q4,GBC_Q4) -> A051(A071 raw Q3 coordinate)"),
            "pulse_formula": "ticks = P + floor(P/3); pulse_us = ticks * 6",
            "phase_shift_formula": "floor(pulse_us * RPM / 1000000) mod 120",
        },
        "representative_rpm_by_column": [rpm for rpm, _ in rpm_samples],
        "representative_crank_interval_by_column": [
            interval for _, interval in rpm_samples],
        "representative_gbc_fill_by_row": [fill for fill, _ in gbc_samples],
        "representative_gbc_coordinate_by_row": [
            coordinate for _, coordinate in gbc_samples],
        "pulse_units_min": min(pulse_units),
        "pulse_units_max": max(pulse_units),
        "pulse_ticks_min": min(pulse_ticks),
        "pulse_ticks_max": max(pulse_ticks),
        "pulse_us_min": min(pulse_us),
        "pulse_us_max": max(pulse_us),
        "shift_steps_min": min(shift_steps),
        "shift_steps_max": max(shift_steps),
        "shift_steps_by_cell": [
            shift_steps[offset:offset + 16] for offset in range(0, 256, 16)],
    }
    return result, details
