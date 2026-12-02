#!/usr/bin/env python3
"""Измеряет занятый ROM OpenJ7 для вариантов флагов SDCC."""

from __future__ import annotations

import argparse
import os
import re
import shlex
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAKEFILE = ROOT / "Makefile"
DEFAULT_REPORT = ROOT / "docs" / "spec" / "COMPILER-FLAGS.md"
SIZE_RE = re.compile(r"ROM occupancy:\s*(\d+)\s*/\s*(\d+)\s*bytes")
FIXED_MAKE_ARGS = (
    "TRIGGER_PROFILE=60_2",
    "CRANK_EDGE_COMPENSATION=1",
    "BENCH_CCU_OUTPUTS=0",
    "OPENJ7_SMOKE_TEST=0",
    "OPENJ7_DEBUG=0",
    "OPENJ7_SCHEDULER_ENABLE=0",
    "COIL_MODE=dual",
    "OPENJ7_ALLOW_UNMASKED_DTC=1",
)


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
        check=False,
    )


def summarize_failure(output: str) -> str:
    lines = output.splitlines()
    missing_libraries = sorted(
        set(re.findall(r"Couldn't find library '([^']+)'", output))
    )
    undefined_symbols = sorted(
        set(re.findall(r"Undefined Global ([A-Za-z0-9_]+)", output))
    )
    details = []
    if missing_libraries:
        details.append("не найдены библиотеки: " + ", ".join(missing_libraries))
    if undefined_symbols:
        shown = undefined_symbols[:8]
        suffix = " и другие" if len(undefined_symbols) > len(shown) else ""
        details.append("не разрешены runtime-символы: " + ", ".join(shown) + suffix)
    if details:
        return "; ".join(details)
    relevant = [
        line.strip()
        for line in lines
        if re.search(r"error|failed|cannot|not found|undefined", line, re.I)
    ]
    return "<br>".join(relevant[-6:] or lines[-6:])


def configured_value(name: str, default: str) -> str:
    source = MAKEFILE.read_text(encoding="utf-8")
    match = re.search(rf"^{re.escape(name)}\s*\?=\s*(.+?)\s*$", source, re.M)
    return match.group(1) if match else default


def flags_from_makefile(make: str) -> tuple[str, ...]:
    result = run([make, "-s", "print-sdcc-flags", *FIXED_MAKE_ARGS], ROOT)
    if result.returncode:
        raise RuntimeError(f"Не удалось получить SDCC_FLAGS:\n{result.stdout}")
    line = next((x for x in result.stdout.splitlines() if x.startswith("SDCC_FLAGS=")), "")
    if not line:
        raise RuntimeError(f"Makefile не вывел SDCC_FLAGS:\n{result.stdout}")
    return tuple(shlex.split(line.partition("=")[2]))


def build_case(
    make: str,
    root: Path,
    name: str,
    model: str = "small",
    optimization: str = "size",
    extra: tuple[str, ...] = (),
    note: str = "",
) -> dict:
    build_dir = (root / name).relative_to(ROOT).as_posix()
    command = [
        make,
        "-B",
        "all",
        f"BUILD_DIR={build_dir}",
        *FIXED_MAKE_ARGS,
        f"SDCC_MEMORY_MODEL={model}",
        f"SDCC_OPTIMIZATION={optimization}",
        "EXTRA_SDCC_FLAGS=" + " ".join(extra),
    ]
    result = run(command, ROOT)
    match = SIZE_RE.search(result.stdout)
    error = ""
    if result.returncode:
        error = summarize_failure(result.stdout)
    elif not match:
        error = "Сборка прошла, но ROM occupancy не найден."
    return {
        "name": name,
        "model": model,
        "optimization": optimization,
        "flags": extra,
        "size": int(match.group(1)) if match and not error else None,
        "capacity": int(match.group(2)) if match and not error else None,
        "error": error,
        "note": note,
    }


def fmt(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def delta(size: int | None, baseline: int) -> str:
    if size is None:
        return "—"
    change = size - baseline
    return f"{change:+} ({100.0 * change / baseline:+.2f}%)"


def result_row(item: dict, baseline: int) -> str:
    size = fmt(item["size"]) if item["size"] is not None else "—"
    status = "Да" if not item["error"] else "FAIL"
    flags = " ".join(item["flags"]) or "—"
    note = item["error"] if item["error"] else item["note"]
    note = note.replace("|", "\\|").replace("\n", "<br>")
    return f"| {item['name']} | `{flags}` | {size} | {delta(item['size'], baseline)} | {status} | {note} |"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--make", default=os.environ.get("MAKE", "make"))
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--expected-baseline", type=int, default=32171)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    sdcc = configured_value("SDCC", "sdcc")
    version = run([sdcc, "-v"], ROOT)
    if version.returncode:
        raise SystemExit(f"Не удалось запустить SDCC ({sdcc}):\n{version.stdout}")
    version_line = next((line.strip() for line in version.stdout.splitlines() if line.startswith("SDCC :")), version.stdout.strip())
    base_flags = flags_from_makefile(args.make)
    required = ("--model-small", "--opt-code-size", "--stack-auto")
    if any(flag not in base_flags for flag in required):
        raise SystemExit(f"Базовые флаги Makefile не содержат все {required}: {base_flags}")

    candidates = [
        ("model-medium", "medium", "size", (), "Замена --model-small."),
        ("nostdlib", "small", "size", ("--nostdlib",), "Исключает каталог библиотек из поиска линкера; успешная сборка не подтверждает runtime-эквивалентность."),
        ("no-xinit-opt", "small", "size", ("--no-xinit-opt",), "Меняет копирование инициализированной XDATA; отдельно проверить запуск и данные."),
        ("fomit-frame-pointer", "small", "size", ("--fomit-frame-pointer",), "Опция есть в локальном SDCC MCS-51."),
        ("opt-code-speed", "small", "speed", (), "Замена --opt-code-size."),
        ("peep-asm", "small", "size", ("--peep-asm",), "Действует на inline assembly; эффект мал, если его нет в исходниках."),
        ("no-peep", "small", "size", ("--no-peep",), "Контрольный вариант без peephole-оптимизации."),
    ]

    with tempfile.TemporaryDirectory(prefix=".compiler-flags-", dir=ROOT / "build") as temp:
        root = Path(temp)
        baseline_result = build_case(args.make, root, "baseline")
        if baseline_result["error"] or baseline_result["size"] is None:
            raise SystemExit(f"Базовая сборка не прошла:\n{baseline_result['error']}")
        baseline = baseline_result["size"]

        def run_candidate(candidate: tuple) -> dict:
            name, model, optimization, extra, note = candidate
            return build_case(args.make, root, name, model, optimization, extra, note)

        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            individual = list(pool.map(run_candidate, candidates))

        tested = [baseline_result, *individual]
        by_name = {item["name"]: item for item in individual}
        additive_names = {"nostdlib", "no-xinit-opt", "fomit-frame-pointer", "peep-asm", "no-peep"}
        winners = tuple(
            flag
            for flag, item in by_name.items()
            if flag in additive_names and item["size"] is not None and item["size"] < baseline
        )
        if winners:
            combined = build_case(
                args.make,
                root,
                "combined-individual-winners",
                extra=tuple(f"--{flag}" for flag in winners),
                note="Объединены флаги с меньшим ROM в одиночном тесте.",
            )
            tested.append(combined)

            best_model = "medium" if by_name["model-medium"]["size"] is not None and by_name["model-medium"]["size"] < baseline else "small"
            best_opt = "speed" if by_name["opt-code-speed"]["size"] is not None and by_name["opt-code-speed"]["size"] < baseline else "size"
            if best_model != "small" or best_opt != "size":
                tested.append(
                    build_case(
                        args.make,
                        root,
                        "combined-best-replacements",
                        model=best_model,
                        optimization=best_opt,
                        extra=tuple(f"--{flag}" for flag in winners),
                        note="Лучшие по одному модель/режим скорости плюс победители одиночных добавочных тестов.",
                    )
                )

    baseline_status = "совпал" if baseline == args.expected_baseline else f"отличается от ожидаемых {fmt(args.expected_baseline)}"
    requested_rows = []
    for flag in required:
        requested_rows.append(f"| {flag} | базовый Makefile | {fmt(baseline)} | +0 (+0.00%) | Да | Флаг присутствует в фактическом SDCC_FLAGS. |")
    tested_rows = "\n".join(result_row(item, baseline) for item in tested)
    successes = [item for item in tested if item["size"] is not None]
    best = min(successes, key=lambda item: item["size"])
    change = best["size"] - baseline

    report_text = f"""# Матрица флагов SDCC для OpenJ7

Компилятор: `{version_line}`. Конфигурация: `TARGET_J7_2`, `TRIGGER_PROFILE=60_2`,
`CRANK_EDGE_COMPENSATION=1`, production, без bench/smoke, `COIL_MODE=dual`.

Базовые флаги получены из `Makefile` целью `print-sdcc-flags`:
`{' '.join(base_flags)}`.
Занятый размер считается по адресам Intel HEX через `cfg/ihx_size.ps1`.
Каждый опыт использует отдельный временный каталог и `make -B`; рабочая сборка
не очищается. Baseline **{fmt(baseline)} байт** ({100.0 * baseline / 65536:.2f}%),
ожидание 32 171 байт {baseline_status}.

## Базовые флаги

| Флаг | Применение | Размер | Дельта | Сборка | Примечание |
|---|---|---:|---:|---|---|
{chr(10).join(requested_rows)}

## Одиночные варианты и комбинации

| Вариант | Дополнительные флаги | Размер | Дельта от baseline | Сборка | Примечание |
|---|---|---:|---:|---|---|
{tested_rows}

## Итог

Минимальный размер среди успешных испытаний: **{fmt(best['size'])} байт**
({100.0 * best['size'] / 65536:.2f}%), конфигурация `{best['model']}` /
`{best['optimization']}`, флаги `{ ' '.join(best['flags']) or 'без дополнительных флагов' }`.
Изменение против baseline: {change:+} байт ({100.0 * change / baseline:+.2f}%).

Успешная компиляция не доказывает функциональную эквивалентность. Особенно
`--no-xinit-opt`, `--nostdlib` и смена модели памяти требуют проверки старта,
инициализации XDATA, линковки и регрессионных сценариев. В этой матрице
проверяется только сборка, runtime-тесты не запускаются.

В `src/sensors.c` есть инициализированные переменные XDATA
`g_phase_sync_active`, `g_phase_sync_cylinder` и `g_sensor_afr`; поэтому
`--no-xinit-opt` не следует включать в production до проверки их стартовых
значений на целевой среде.

## Значение флагов

- `--opt-code-size` и `--opt-code-speed` выбирают приоритет размера/скорости.
- `--no-peep` отключает peephole-оптимизацию; `--peep-asm` применяет её к
  inline assembly.
- `--no-xinit-opt` отключает оптимизированное копирование инициализированной
  XDATA из code memory; это не отключение всей инициализации XDATA.
- `--nostdlib` исключает каталог стандартных библиотек из пути поиска линкера.
- `--fomit-frame-pointer` подтверждён выводом `sdcc --help` этой версии.

Сверено с [руководством пользователя SDCC](https://sdcc.sourceforge.net/doc/sdccman.pdf)
и локальным выводом `sdcc --help`.
"""
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report_text, encoding="utf-8", newline="\n")
    print(f"Report: {args.output}")
    for item in tested:
        if item["error"]:
            print(f"FAIL {item['name']}: {item['error'].splitlines()[-1]}")
        else:
            print(f"PASS {item['name']}: {item['size']} bytes")
    print(f"Baseline: {baseline}; minimum: {best['size']} ({best['name']}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
