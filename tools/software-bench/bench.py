#!/usr/bin/env python3
"""Каркас программного стенда OpenJ7 для uCsim/Keil."""

from __future__ import annotations

import argparse
import shutil
import socket
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_IHX = ROOT / "build-iter19-production" / "openj7-stage3-calibration.ihx"
TRIGGER_GEOMETRY = {
    "60-2": (60, 2),
    "36-1": (36, 1),
}


@dataclass(frozen=True)
class CrankEvent:
    position: int
    interval_us: int


def make_crank_pattern(profile: str, rpm: int) -> list[CrankEvent]:
    """Строит интервалы фронтов с пропуском для выбранного репера."""
    if rpm <= 0:
        raise ValueError("RPM должен быть больше нуля")
    total_positions, missing_positions = TRIGGER_GEOMETRY[profile]
    tooth_period_us = max(1, 60_000_000 // (rpm * total_positions))
    last_real_position = total_positions - missing_positions
    events = []
    for position in range(1, last_real_position + 1):
        gap_factor = missing_positions + 1 if position == last_real_position else 1
        events.append(CrankEvent(position, tooth_period_us * gap_factor))
    return events


def make_olt_read_request(address: int, count: int = 2) -> bytes:
    """Создаёт short-frame OLT RAM_READ с контрольной суммой."""
    if not 0xF400 <= address <= 0xFFFF or not 1 <= count <= 0xFE:
        raise ValueError("OLT RAM_READ требует адрес XDATA >= 0xF400 и count 1..254")
    if address + count > 0x10000:
        raise ValueError("Диапазон чтения выходит за адрес 0xFFFF")
    frame = bytearray((
        0x85, 0x10, 0xF1, 0x23, 0x00,
        (address >> 8) & 0xFF, address & 0xFF, count,
    ))
    frame.append(sum(frame) & 0xFF)
    return bytes(frame)


def read_exact(stream: socket.socket, count: int, timeout: float) -> bytes:
    stream.settimeout(timeout)
    data = bytearray()
    while len(data) < count:
        chunk = stream.recv(count - len(data))
        if not chunk:
            raise ConnectionError("Эмулятор закрыл UART-соединение")
        data.extend(chunk)
    return bytes(data)


def read_olt_u16(stream: socket.socket, address: int, timeout: float) -> int:
    stream.sendall(make_olt_read_request(address, 2))
    response = read_exact(stream, 7, timeout)
    if response[0:3] != bytes((0x80, 0xF1, 0x10)) or response[3] != 3:
        raise RuntimeError(f"Неожиданный OLT-ответ: {response.hex(' ')}")
    if (sum(response[:-1]) & 0xFF) != response[-1]:
        raise RuntimeError("Неверная контрольная сумма OLT-ответа")
    return response[4] | (response[5] << 8)


def inject_crank_pattern(events: list[CrankEvent]) -> None:
    # TODO Stage 4: привязать расписание к C509 CC3/INT6 через API эмулятора.
    raise NotImplementedError(
        f"Не подключён драйвер подачи {len(events)} событий ДПКВ в CC3/INT6"
    )


def list_ucsim_cpus(executable: str) -> str:
    result = subprocess.run(
        [executable, "-H"], capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=10, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Не удалось запросить модели uCsim")
    return result.stdout


def print_plan(profile: str, rpm: int, events: list[CrankEvent], addresses: tuple[int, ...]) -> None:
    print(f"План ДПКВ: {profile}, {rpm} rpm, фронтов за цикл: {len(events)}")
    print("Первые интервалы (позиция: мкс): " + ", ".join(
        f"{event.position}:{event.interval_us}" for event in events[:8]
    ))
    if addresses:
        print("OLT-запросы (little-endian uint16):")
        for address in addresses:
            print(f"  0x{address:04X}: {make_olt_read_request(address).hex(' ')}")


def run_bench(args: argparse.Namespace, events: list[CrankEvent]) -> None:
    executable = shutil.which(args.simulator)
    if executable is None:
        raise RuntimeError(f"Эмулятор не найден: {args.simulator}")
    if not args.ihx.is_file():
        raise RuntimeError(f"Не найден Intel HEX: {args.ihx}")

    cpu_table = list_ucsim_cpus(executable)
    if "C509" not in cpu_table.upper():
        raise RuntimeError(
            "Установленный uCsim не содержит модели C509. Генератор расписания "
            "и OLT-клиент готовы, но INT6/CC3 и АЦП нельзя достоверно подать "
            "через универсальную модель 8051. Нужен Keil-адаптер или модель C509."
        )

    command = [
        executable, "-q", "-t", "C509", "-S",
        f"uart=0,port={args.uart_port}", "-g", str(args.ihx),
    ]
    process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        with socket.create_connection((args.host, args.uart_port), timeout=args.timeout) as uart:
            inject_crank_pattern(events)
            # TODO Stage 4: добавить ввод АЦП и разрешать чтение после stimulus.
            injector = read_olt_u16(uart, args.injector_address, args.timeout)
            ignition = read_olt_u16(uart, args.ignition_address, args.timeout)
            print(f"injector_ticks={injector}; ignition_ticks={ignition}")
    finally:
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ihx", type=Path, default=DEFAULT_IHX)
    parser.add_argument("--simulator", default="s51", help="исполняемый файл uCsim")
    parser.add_argument("--trigger", choices=TRIGGER_GEOMETRY, default="60-2")
    parser.add_argument("--rpm", type=int, default=850)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--uart-port", type=int, default=9750)
    parser.add_argument("--timeout", type=float, default=2.0)
    parser.add_argument("--injector-address", type=lambda x: int(x, 0))
    parser.add_argument("--ignition-address", type=lambda x: int(x, 0))
    parser.add_argument(
        "--run", action="store_true",
        help="запустить целевой симулятор; по умолчанию только печатается план",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        events = make_crank_pattern(args.trigger, args.rpm)
        addresses = tuple(
            address for address in (args.injector_address, args.ignition_address)
            if address is not None
        )
        print_plan(args.trigger, args.rpm, events, addresses)
        if args.run:
            if args.injector_address is None or args.ignition_address is None:
                raise ValueError("Для OLT-чтения укажите оба адреса из .map")
            run_bench(args, events)
        else:
            print("Режим plan-only: эмулятор не запускался, фронты не подавались.")
        return 0
    except (ConnectionError, OSError, RuntimeError, ValueError, NotImplementedError) as error:
        print(f"Software Bench не завершён: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
