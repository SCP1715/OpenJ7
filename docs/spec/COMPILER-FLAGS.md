# Матрица флагов SDCC для OpenJ7

Компилятор: `SDCC : mcs51/z80/z180/r2k/r2ka/r3ka/r4k/r5k/r6k/sm83/tlcs90/ez80/z80n/r800/ds390/pic16/pic14/TININative/ds400/hc08/s08/stm8/pdk13/pdk14/pdk15/mos6502/mos65c02/f8/f8l TD- 4.6.0 #16555 (MINGW64)`. Конфигурация: `TARGET_J7_2`, `TRIGGER_PROFILE=60_2`,
`CRANK_EDGE_COMPENSATION=1`, production, без bench/smoke, `COIL_MODE=dual`.

Базовые флаги получены из `Makefile` целью `print-sdcc-flags`:
`-mmcs51 --model-small --std-c99 --opt-code-size --stack-auto --code-size 65536 --xram-loc 0xF400 --xram-size 0x0C00 -Iinc -Icfg -DTRIGGER_60_2 -DCRANK_EDGE_COMPENSATION -DCOIL_DUAL`.
Занятый размер считается по адресам Intel HEX через `cfg/ihx_size.ps1`.
Каждый опыт использует отдельный временный каталог и `make -B`; рабочая сборка
не очищается. Baseline **32 171 байт** (49.09%),
ожидание 32 171 байт совпал.

## Базовые флаги

| Флаг | Применение | Размер | Дельта | Сборка | Примечание |
|---|---|---:|---:|---|---|
| --model-small | базовый Makefile | 32 171 | +0 (+0.00%) | Да | Флаг присутствует в фактическом SDCC_FLAGS. |
| --opt-code-size | базовый Makefile | 32 171 | +0 (+0.00%) | Да | Флаг присутствует в фактическом SDCC_FLAGS. |
| --stack-auto | базовый Makefile | 32 171 | +0 (+0.00%) | Да | Флаг присутствует в фактическом SDCC_FLAGS. |

## Одиночные варианты и комбинации

| Вариант | Дополнительные флаги | Размер | Дельта от baseline | Сборка | Примечание |
|---|---|---:|---:|---|---|
| baseline | `—` | 32 171 | +0 (+0.00%) | Да |  |
| model-medium | `—` | — | — | FAIL | не найдены библиотеки: libfloat, libint, liblong, libsdcc, mcs51; не разрешены runtime-символы: __divslong, __divuint, __divulong, __gptrget, __gptrput, __mcs51_genRAMCLEAR, __mcs51_genXINIT, __mcs51_genXRAMCLEAR и другие |
| nostdlib | `--nostdlib` | — | — | FAIL | не разрешены runtime-символы: __divslong, __divuint, __divulong, __gptrget, __gptrput, __mcs51_genRAMCLEAR, __mcs51_genXINIT, __mcs51_genXRAMCLEAR и другие |
| no-xinit-opt | `--no-xinit-opt` | 32 112 | -59 (-0.18%) | Да | Меняет копирование инициализированной XDATA; отдельно проверить запуск и данные. |
| fomit-frame-pointer | `--fomit-frame-pointer` | 31 859 | -312 (-0.97%) | Да | Опция есть в локальном SDCC MCS-51. |
| opt-code-speed | `—` | 32 171 | +0 (+0.00%) | Да | Замена --opt-code-size. |
| peep-asm | `--peep-asm` | 32 171 | +0 (+0.00%) | Да | Действует на inline assembly; эффект мал, если его нет в исходниках. |
| no-peep | `--no-peep` | 34 153 | +1982 (+6.16%) | Да | Контрольный вариант без peephole-оптимизации. |
| combined-individual-winners | `--no-xinit-opt --fomit-frame-pointer` | 31 800 | -371 (-1.15%) | Да | Объединены флаги с меньшим ROM в одиночном тесте. |

## Итог

Минимальный размер среди успешных испытаний: **31 800 байт**
(48.52%), конфигурация `small` /
`size`, флаги `--no-xinit-opt --fomit-frame-pointer`.
Изменение против baseline: -371 байт (-1.15%).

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

## Применение результата (Итерация 19)

В `Makefile` включён `--fomit-frame-pointer`. Production-сборка с ним заняла
31 859 байт (48,61%), что соответствует одиночному измерению выше.
`--no-xinit-opt` оставлен выключенным: в `src/sensors.c` есть XDATA-переменные
с начальными значениями `0xFF`, поэтому пропуск инициализации небезопасен.
