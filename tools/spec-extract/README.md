# Инструменты извлечения спецификации OpenJ7

Набор запускается Python 3.10+ без сторонних Python-пакетов. Анализ
дизассемблера использует встроенный декодер базовой ISA MCS-51. Главный
контрольный BIN по умолчанию — `j7esa_v0.4.9.bin`, расположенный на уровень
выше каталога `build/diagnostics`; пути можно явно заменить аргументами CLI.
Все машинные результаты по умолчанию записываются в
`docs/spec/_generated/`.

## Порядок

Перед проверкой контрактов обновляйте `_generated/tier-assignment.json`:

```powershell
& $py "$tools\tier_assignment_gen.py"
& $py "$tools\tier_candidate_audit.py"
& $py "$tools\module_assignment_gen.py"
```

Manifest содержит одну запись на каждую из 198 CFG-функций. Корни reset и
аппаратных векторов автоматически относятся к `A-core`; `A-helper` назначается
только после проверки register-only поведения, отсутствия общего RAM-доступа,
контракта, измеренного вектора и трёх evidence-строк. Непроверенная функция
остаётся `UNASSIGNED` и не считается исключённой из объёма.

Из корня OpenJ7:

```powershell
$py = 'python'
$tools = '.\tools\spec-extract'
& $py "$tools\disasm.py" --bin 'J7ESA v0.4.9 reference image (not included)'
& $py "$tools\cfg.py"
& $py "$tools\source_image_audit.py"
& $py "$tools\source_branch_crosswalk.py" MOD00_FNDF24
& $py "$tools\source_flow_partition.py"
& $py "$tools\spec_item_scope_recover.py" --function-id MOD00_FNDF24 --prefer-owner 0x217C=SPEC-reset-024 --base-config "$tools\reset-mainline-scopes.json" --out '.\docs\spec\_generated\complete-reset-split-config.json'
& $py "$tools\source_bin_label_audit.py"
& $py "$tools\stack_audit.py"
& $py "$tools\branch_inventory.py" MOD00_FN061D
& $py "$tools\sfr_map.py"
& $py "$tools\tables.py"
& $py "$tools\j7_parser.py"
& $py "$tools\source_xref.py" --source-root 'J7ESA source snapshot/source'
& $py "$tools\source_ram_owner_audit.py"
& $py "$tools\ram_pointer_table_audit.py"
& $py "$tools\source_indirect_audit.py"
& $py "$tools\source_indirect_owner_audit.py"
& $py "$tools\source_idata_overlay_audit.py"
& $py -m unittest discover -s $tools -p 'test_source_idata_overlay_audit.py'
& $py "$tools\source_storage_identity_audit.py"
& $py -m unittest discover -s $tools -p 'test_source_storage_identity_audit.py'
& $py -m unittest discover -s $tools -p 'test_watchdog_audit.py'
& $py "$tools\test_source_xref.py"
& $py "$tools\skeleton_gen.py"
& $py "$tools\skeleton_gen.py" --split-config "$tools\top-level-scopes.json" --function-id MOD00_FN061D --out '.\docs\spec\reset-and-startup\SPEC.md'
& $py "$tools\skeleton_gen.py" --split-config '.\docs\spec\_generated\complete-reset-split-config.json' --function-id MOD00_FNDF24 --out '.\docs\spec\reset-and-startup\SPEC.md'
& $py "$tools\skeleton_gen.py" --split-config "$tools\reset-helper-scopes.json" --function-id MOD00_FNB1CF --out '.\docs\spec\reset-and-startup\SPEC.md'
& $py "$tools\skeleton_gen.py" --split-config "$tools\reset-helper-scopes.json" --function-id MOD00_FNAE94 --out '.\docs\spec\reset-and-startup\SPEC.md'
& $py "$tools\resources.py"
& $py "$tools\branch_probe_gen.py" --function-id MOD00_FN061D --item-id SPEC-reset-013 --include-fallthrough --out '.\docs\spec\_generated\timer1-stepper-branch-scenarios.json'
& $py "$tools\vecgen.py" --execute --batch --scenarios '.\docs\spec\_generated\timer1-stepper-branch-scenarios.json' --project 'C:\path\to\C509-L-Simulator.uvproj' --merge-into '.\docs\spec\reset-and-startup\vectors.json' --out '.\docs\spec\_generated\timer1-stepper-branch-vectors.generated.json'
& $py "$tools\branch_probe_gen.py" --function-id MOD00_FN061D --item-id SPEC-reset-005 --item-id SPEC-reset-010 --item-id SPEC-reset-011 --item-id SPEC-reset-012 --item-id SPEC-reset-013 --item-id SPEC-reset-014 --item-id SPEC-reset-015 --include-fallthrough --out '.\docs\spec\_generated\timer1-all-branch-scenarios.json'
& $py "$tools\branch_probe_gen.py" --function-id MOD00_FN061D --item-id SPEC-reset-014 --include-fallthrough --only-single-step --out '.\docs\spec\_generated\timer1-adc-self-loop-scenarios.json'
& $py "$tools\branch_probe_gen.py" --function-id MOD00_FNDCF9 --function-id MOD00_FNDD48 --function-id MOD00_FNDD7B --function-id MOD00_FNDDC2 --item-id SPEC-reset-008 --include-fallthrough --out '.\docs\spec\_generated\romid-branch-scenarios.json'
& $py "$tools\branch_probe_gen.py" --function-id MOD00_FNDF24 --item-id SPEC-reset-025 --item-id SPEC-reset-026 --item-id SPEC-reset-027 --item-id SPEC-reset-028 --item-id SPEC-reset-029 --item-id SPEC-reset-030 --item-id SPEC-reset-031 --item-id SPEC-reset-032 --include-fallthrough --scopes "$tools\reset-mainline-scopes.json" --out '.\docs\spec\_generated\reset-mainline-branch-scenarios.json'
& $py "$tools\error_list_probe_gen.py" --bin 'J7ESA v0.4.9 reference image (not included)' --out '.\docs\spec\_generated\error-list-builder-scenarios.json'
& $py "$tools\vecgen.py" --execute --scenarios '.\docs\spec\_generated\error-list-builder-scenarios.json' --project '.\docs\spec\_generated\emu-runs\reset-device-package2-20261030\openj7_CFG-MOD00_FNDF24-BB_DF24-TAKEN.uvproj' --out '.\docs\spec\_generated\error-list-builder-vectors.generated.json'
& $py "$tools\branch_scope_normalize.py" --apply
& $py "$tools\vecgen.py"
& $py "$tools\coverage_gen.py"
& $py "$tools\diagram_gen.py"
& $py "$tools\naming_check.py"
& $py "$tools\emu.py" check
& $py "$tools\spec_completeness_check.py" --tiers '.\docs\spec\_generated\tier-assignment.json'
& $py "$tools\test_branch_probe_gen.py"
& $py "$tools\test_emu.py"
& $py "$tools\test_vecgen.py"
& $py "$tools\test_resources.py"
& $py "$tools\test_stack_audit.py"
& $py "$tools\test_c509_vectors.py"
& $py -m unittest discover -s $tools -p 'test_*.py'
```

`spec_completeness_check.py` возвращает код 1, пока спецификация не выполнит
DoD; это результат проверки неполноты, а не ошибка запуска. Он сверяет Tier
manifest с CFG, применяет отдельные требования `A-core`/`A-helper`/`B`/`C`,
вычисляет `F` и не блокирует выход из-за незаполненных owner-полей SFR или
таблиц. Для PowerShell учитывайте `$LASTEXITCODE`. Скрипты генерации не следует
запускать параллельно: они читают результаты предыдущих шагов.

Исключительный `Evidence profile: BIN-only` допустим только для `A-core`,
когда исходный текст действительно отсутствует. В таком пункте `source_file`,
`reference_name` и `address_listing` должны быть `null`; Source/Listing evidence
явно говорят, что они недоступны/не используются, а BIN evidence содержит
адрес, байты и SHA образа. Этот профиль позволяет описать assembly-level
контракт по образу, не выдавая BIN-декодирование за source или listing
provenance; он не снижает требований к алгоритму, измеренным векторам
и побочным эффектам.

`source_image_audit.py` запускает установленный ASEM-51 V1.3 во временном
каталоге, проверяет Intel HEX и сопоставляет active-label PC и достижимые
инструкции с reference BIN. Парсер учитывает номер включённого ASM-файла,
который ASEM помещает между номером строки и адресом, и метки перед
инструкцией в одной строке листинга. `source_branch_crosswalk.py` связывает
ветвевые PC выбранной CFG-функции с исходными строками ASEM listing и проверяет байты.
Оба инструмента создают только временные HEX/listing и отчёты; BIN не
экспортируется. Старый `source_bin_label_audit.py` оставлен лишь как
исторический экран по суффиксам имён `code_XXXX`; он не является адресным
crosswalk и помечает свой отчёт как устаревший.

`source_xref.py` не принимает имя вызванного макроса за новую метку; ссылки в
теле макроса записываются отдельно с их call-site и цепочкой раскрытия.
`source_ram_owner_audit.py` показывает основание каждой привязки. Если
assembler-local label перекрывает исходную метку, fallback ограничен CFG-функцией
владельца исходной метки; присвоение function owner всё равно требует точных
байтов reference BIN.

## Инструменты и артефакты

| Скрипт | Вход | Выход / назначение |
|---|---|---|
| `disasm.py` | 64-КиБ BIN | `_generated/disasm.lst`: достижимые от reset и документированных C509-L interrupt slots инструкции, байты, мнемоники, прямые цели и аппаратные direct-операнды. Не декодирует недостижимые области и не разрешает вычисляемый переход. |
| `cfg.py` | `disasm.lst` | `_generated/cfg.json` и legacy `_generated/tier-a.json`: векторные корни, прямые call-цели, basic blocks, ветви и общий call-graph. Legacy manifest сохраняется для прежних анализов и больше не задаёт плановые Tier. |
| `tier_assignment_gen.py` | CFG, source RAM audit, модульные SPEC и measured vectors | `_generated/tier-assignment.json`: ровно одна запись на каждую CFG-функцию с точным SHA-256 CFG, основаниями классификации и явным `UNASSIGNED` для непроверенных ролей. Автоматически помечает непосредственные reset/ISR roots как A-core; узкий allowlist A-helper валидируется по контракту, вектору, отсутствию общей RAM и evidence. |
| `module_assignment_gen.py` | `tier-assignment.json`, SPEC/rosters, CFG, source linkage и проверенный resolution audit | Заполняет module memberships; сохраняет существующие назначения как инкрементальный baseline. `_generated/module-assignment-audit-2026-11-03.json` передаёт проверенные per-ID назначения ранее UNASSIGNED-функций; неизвестные ID или несогласованный evidence завершают генерацию ошибкой. |
| `tier_candidate_audit.py` | CFG, source RAM audit, модульные SPEC и vectors | Кандидатный инвентарь числа блоков/ветвей, call edges, общей RAM, семантической полноты, измеренных векторов и source/listing/BIN evidence. Это диагностический отчёт; он не назначает Tier автоматически. |
| `source_image_audit.py` | pinned ASM, локальные ASEM-51 V1.3 и C509.MCU, reference BIN | `_generated/source-image-audit.json/.md`: во временном каталоге собирает Intel HEX/listing, проверяет HEX checksum, фактические PC меток и достижимые instruction bytes. Только воспроизводимый кандидат; не доказывает исторический toolchain и не создаёт BIN. |
| `source_branch_crosswalk.py` | CFG, `disasm.lst`, pinned ASM и ASEM listing | `_generated/source-branch-crosswalk-<function-id>.json/.md`: связывает branch-PC, condition, исходное утверждение и байты; для всех инструкций выбранной CFG-функции отдельно строит карту физических строк ASM с уникальными/неоднозначными/отсутствующими соответствиями. Индекс не является семантическим закрытием. |
| `source_bin_label_audit.py` | `j7es.asm`, CFG-reachable `disasm.lst` | `_generated/source-bin-label-audit.json/.md`: исторический screening, который ошибочно трактовал суффикс `code_XXXX` как BIN-адрес. Отчёт помечен устаревшим; для address map используйте `source_image_audit.py`. |
| `stack_audit.py` | CFG и `disasm.lst` | `_generated/stack-audit.json`: максимальный кандидат глубины прямого CFG; учитывает `PUSH/POP`, `LCALL/ACALL`, вложенные вызовы и ISR frame. Дополнительно суммирует максимальный ISR root каждого из четырёх уровней профиля C509-L `IP1=0x2C/IP0=0x34` с reset-root максимумом. Сохраняет состав кандидата, цепочки/call edges, хеши входов и SP-записи. Сумма допускает несовместимые ветви и EAL-окна, поэтому остаётся консервативным кандидатом, не измеренным runtime high-water и не сертификатом безопасности. |
| `stack_probe_gen.py` | `disasm.lst`, `stack-audit.json`, reset-started scenario | Создаёт Keil-сценарий с tracepoints после каждого декодированного `PUSH`, на каждом direct-call target, векторе, root entry/peak и после записей `SP`; режим `candidate` оставляет только vector/root candidates, `all-growth` включает каждый direct stack-growth site. Hash BIN/disassembly и учёт прямых SP writes проверяются до генерации. Это bounded-profile measurement, не статическая гарантия; computed jumps остаются отдельным ограничением. |
| `source_stack_audit.py` | pinned ASM closure, ASEM-51, C509.MCU и `stack-audit.json` | `_generated/source-stack-audit.json`: повторно собирает полный 64-КиБ HEX, строит reset/ISR CFG и применяет ту же stack-модель; фиксирует хеш closure исходников, компилятора, include-файла и результирующего образа, сравнивая корни/пиковые глубины с reference-BIN аудитом. Отклоняет неполный HEX вместо неявного заполнения. Это source-build candidate, не runtime high-water. |
| `branch_inventory.py` | CFG и `disasm.lst` | `_generated/branch-inventory-<function-id>.md`: все явные условные дуги выбранной функции вместе с машинным условием и fall-through. Это структурный индекс, а не доказательство семантики или прохождения сценария. |
| `branch_probe_gen.py` | CFG, `disasm.lst`, файл scopes | Генерирует debugger-seeded сценарии taken/fall-through для распознаваемых условных инструкций, включая биты `ACC.n`, счётчик `B` в `DJNZ` и `CJNE @Ri,#imm`. Scope может ссылаться на `source_flow_region`; точные адреса берутся из hash-linked `source-flow-partition` и не заменяются непрерывным min/max диапазоном. Повторный `--item-id` объединяет disjoint scopes одной функции, повторный `--function-id` — helper-функции одного SPEC-контракта; привязки CFG сохраняются, дубликаты отклоняются. Проверки изолируют условие и не доказывают естественную достижимость или поведение подсистемы; неподдержанные формы и self-loop перечисляются как `UNSUPPORTED`. |
| `all_function_branch_probe_gen.py` | CFG и `disasm.lst` | Создаёт пары локальных исходов для каждой явной условной точки выбранных Tier (по умолчанию A), привязывает каждую пару к авто-SPEC-функции и проверяет ожидаемое число исходов отдельно для пары функция/PC. Функции без условных ветвей перечисляет отдельно; дублирующиеся адреса в пересекающихся CFG-функциях не смешиваются. Результат — audit-only отчёт: его `CFG-*` IDs могут совпасть с уже принятыми scope-векторами, поэтому не сливать его автоматически в модульный `vectors.json`. Это не доказательство естественных путей, полного семантического контракта или прохождения тестов. |
| `branch_scope_normalize.py` | `cfg.json` и адресные `CFG branch scope` поля в module SPECs | Проверяет, что точечные scopes указывают на адреса самих условных инструкций; если старый список содержит старт basic block, преобразует его в адрес последней ветвевой инструкции этого блока. Диапазоны и неоднозначные scopes не меняет; полный dry-run/apply журнал записывает в `_generated/branch-scope-normalization.json`. |
| `sfr_map.py` | Листинг, CFG и `REG509.H` (если найден) | `sfr_map.json`, `sfr_overview.md`; обращения R/W по функциям и адреса инструкций для побайтового/битового RAM. Установленный заголовок Keil читается на месте и в OpenJ7 не копируется. |
| `tables.py` | Листинг и CFG | `tables.json`, `tables.md`: кандидаты code lookup по `MOVC`, отдельно XDATA-access по `MOVX`. Отслеживает непосредственные записи `DPSEL` и независимые базы нескольких DPTR C509; индексную адресацию через `DPL/DPH` сохраняет как «база + динамический индекс». Ограниченный обратный обход CFG находит альтернативные непосредственные базы, сходящиеся на одном `MOVC`, и записывает PC инструкции, задающей найденную базу. Точный индекс `A`, заданный константой и сохранённый только через классифицированные не изменяющие `A` инструкции в одном basic block, позволяет классифицировать чтение как точечный scalar CODE read. Между блоками, через арифметику и неизвестные эффекты значение не переносится. Иные accumulator ranges и формы таблиц остаются неизвестными, если их отдельно не доказывает контракт. |
| `resources.py` | SFR map, таблицы, CFG и ссылки `CFG Functions`/`CFG branch scope`/`CFG resource access PCs` в SPEC | Связывает адреса обращений с инструкциями CFG и единственным spec-item; поддерживает ID-пункты с заголовками H2/H3. Подтверждённые строки попадают в соответствующий модуль, неоднозначные остаются `UNASSIGNED`. `CFG resource access PCs` явно назначает невbranchевую инструкцию чтения ресурса без расширения branch scope; при наличии точечных metadata уникальный Function ID не присваивает этот пункт остальным адресам функции. Прямые RAM-ID используют адресный формат `MOD00_VARxx`, общий со `skeleton_gen.py`. Поле `function-module-map.json` само по себе не доказывает владельца spec-item и в этом разрешении не используется. |
| `emu.py` | BIN, сценарий JSON, Keil CLI/project для запуска | API `load`, `set_ram`, `set_sfr`, `set_port`, `set_vtreg`, `inject_interrupt`, `run`, `snapshot`, `diff`; `set_vtreg` сейчас поддерживает внешние аналоговые входы C509-L `AIN0..AIN7` в диапазоне 0..5 В. Значения пишутся в Keil INI до запуска кода и сохраняются в `preconditions.simulator_analog_inputs`; это стимул модели, а не debugger RAM/SFR-запись. `check` не запускает GUI, `plan` создаёт Keil INI, `run` требует непустой C509-проект и breakpoint. Перед запуском CLI пути к BIN, проекту, UV4 и рабочему каталогу разрешаются в абсолютные, чтобы смена `cwd` не ломала `-d` и вспомогательные файлы. Явный `start_pc` допускает только стартовую точку внутри отображённого 64-КиБ BIN и нужно лишь для изолированных тестов инструкции/ветви; такой тест не считается естественным сценарием. Для сценария с `start_pc` сначала применяются debugger state writes и задаётся PC, затем выполняются `inject_interrupt`/`run_cycles`; reset-started сценарии сохраняют порядок «reset → начальные записи → временные стимулы». `checkpoint_sequence` собирает несколько остановок в одном непрерывном reset-started сеансе, включая повторные попадания на один breakpoint; каждый PC и снимок сохраняются отдельно. После снимка checkpoint может задать `actions_after_snapshot` с `set_ram`, `set_sfr`, `set_port` или `clear_current_breakpoint`: запись состояния выполняется после сохранения снимка и до следующего `G`, а очистка снимает именно breakpoint текущей остановки, чтобы периодический ISR не перехватывал выполнение повторно. У последнего checkpoint действия запрещены. Инъекции RAM/SFR/портов фиксируются как debugger state, а управление breakpoint — как средство наблюдения, не поведение прошивки. Счётчик Keil `STATES` остаётся приближённым. |
| `vecgen.py` | Список сценариев JSON и при необходимости проект Keil | `_generated/vectors.generated.json`. Без `--execute` векторы маркируются `planned-not-executed`; они не выдаются за результаты эмулятора. Для исполнения задайте `--project`, `--execute` и breakpoint каждому сценарию; `--timeout` увеличивает лимит Keil CLI для медленных сквозных трасс. `checkpoint_sequence` позволяет ожидать несколько конкретных PC в одном прогоне; `vecgen.py` сверяет количество остановок и каждый PC, а в observations записывает серию снимков. Между остановками разрешены `actions_after_snapshot` с явными `set_ram`, `set_sfr` или `set_port`; такие записи заносятся в `preconditions.debugger_state_writes.checkpoint_actions` и исключают трактовку последующих наблюдений как естественного прохождения. Опция `--merge-into` добавляет только строки `measured` после проверки BIN hash; старую ссылку на Intel HEX принимает лишь после проверки его SHA-256 и побайтного совпадения декодированного 64-КиБ образа, затем сохраняет оба хеша. Поле `spec_items` в сценарии сохраняет дополнительные связи в одном векторе; совпавший ID связывается с новыми SPEC-item только при совпадении обязательного измерительного evidence и всех присутствующих validation-снимков. Не применимые к данному вектору branch/checkpoint проверки могут отсутствовать; конфликт наблюдений блокирует слияние. При неполном пакете неуспешные строки остаются только в generated-отчёте и явно считаются в выводе. Записи дополняются хешами INI/log/project. |
| `error_list_probe_gen.py` | Эталонный 64-КиБ BIN | `_generated/error-list-builder-scenarios.json`: debugger-seeded профили пустого, разреженного и полного 64-элементного списка; ожидаемые значения строятся из таблицы кодов BIN. Это проверка локального helper, не естественной достижимости DTC. |
| `coverage_gen.py` | Все `SPEC.md`, локальные `vectors.json` | `docs/spec/COVERAGE.md`; статусы/tier/числа векторов читаются из SPEC. Linkage-колонка сначала использует строгие `Linkage:` source→listing→BIN записи; иначе наследует точные source/listing/BIN evidence по function ID и указывает source citations для межфункциональных контрактов. Нормативные требования без функции BIN получают явный `normative-spec-tag`, а не фиктивную ASM-ссылку. Идентификаторы RAM и таблиц берутся из авторитетных полей каркаса; legacy-диапазоны разворачиваются в отдельные ID. Заметка item задаётся маркерами `SEMANTIC:coverage-note`. |
| `naming_check.py` | SPEC, закреплённая папка исходников, таблицы, необязательный текст CHM | `_generated/naming-audit.json`: точные совпадения идентификаторов, совпадения последовательностей трёх токенов и дубликаты только известных форм таблиц. Отчёт — индикатор для просмотра, не юридическое заключение. |
| `j7_parser.py` | CTM `.j7`/`.j5`/`.b54` (по умолчанию sample из pinned tree) | `_generated/j7_structure.json`: заголовки, записи, уровни/типы, длины, поля карт, адреса с декодированием XOR, размерности и неизвестные поля. Нераспознанный формат сохраняется как opaque, а не принудительно интерпретируется. |
| `source_xref.py` | Зафиксированные ASM-исходники и `j7es_ram.asm` | `_generated/source-xref.json`: хеши входных файлов, текстовые ссылки RAM-символов, предполагаемые R/W-классы и макроконтекст; для раскрытой ссылки сохраняется явная entry label определения макроса, когда она есть. `_generated/source-bit-xref.md`: автоматически сгруппированные именованные bit-операнды и whole-byte операнды RAM в bit-addressable IDATA `0x20..0x2F`; отдельная таблица отмечает равные числовые значения прямых byte- и bit-адресов, не смешивая их storage. Текст декодируется как UTF-8, а при невалидной UTF-8 — как Windows-1251 с заменой неопределённых байтов; режим фиксируется для каждого входа, сами исходники не переписываются. Отчёты включают ссылки из известных вызовов макросов, в том числе вложенных, и помогают искать shared-state, но не доказывают CFG-достижимость, выбор ветви `IF/ELSE`, alias resolution, lifetime или соответствие BIN; вычисляемые адреса остаются неполными. |
| `source_ram_owner_audit.py` | `source-xref.json`, ASEM listing закреплённых исходников, `cfg.json`, `disasm.lst` и raw reference BIN | `_generated/source-ram-owner-audit.{json,md}`: консервативно сопоставляет именованные direct и macro-expanded RAM-ссылки с CFG-функциями после побайтовой сверки ASEM и raw reference BIN; если reachable disassembly содержит `direct_access`, дополнительно проверяется прямой адрес и роль R/W. Поэтому одноимённый символ в другом операнде не присваивается противоположному чтению/записи (для `PRESS_LO/PRESS_HI` это разделяет адреса чтения и записи). Отсутствие reachable-disassembly строки не трактуется как byte mismatch. Для обычных вызовов макроса используется callsite; для 19 relocated macro bodies — entry label определения макроса. Отчёт различает однозначные, multi-function и не имеющие CFG-владельца ссылки: из 1 801 ссылки 1 790 имеют одного владельца, 9 прямых ссылок имеют несколько CFG-контекстов, ещё 2 прямые инструкции на `0xC03D`/`0xD495` побайтно совпадают с BIN, но вне reachable CFG; все 38 macro-ссылок имеют одного владельца. `mapped_reference_count` включает ссылки с несколькими CFG-контекстами. Root-context traversal follows direct calls and tail jumps; JSON/Markdown include a static root-membership summary. В pinned CFG reset-root достигает 167 функций, объединение 19 vector roots — 51; 20 общие, 147 только reset, 31 только vectors. Reset-root включает основной цикл и не является boot-only трассой. `0x00..0x1F` помечаются как PSW.RS-зависимые регистровые банки и исключаются из числа межконтекстных IDATA-кандидатов; reader/writer roots и направления статических handoff-кандидатов выводятся отдельно. Статический owner/root индекс не доказывает естественную достижимость, единственность живого значения, lifetime, порядок, атомарность или совместное выполнение; числовые/indirect aliases не входят в его область. Регрессии — `test_source_ram_owner_audit.py`. |
| `ram_pointer_table_audit.py` | Вызовы `SET_RPL_RAM_PTR`, блок `OLT_DIAG_REQUEST`, `source-ram-owner-audit.json` и reference BIN | `_generated/ram-pointer-table-audit.{json,md}`: восстанавливает литеральные R3:R4 начала таблиц из caller setup, разрешает символические DB-адреса по RAM-owner audit, сверяет все NUL-terminated списки byte-for-byte с BIN и строит карту IDATA-адресов по спискам. Отдельно проверяет, попадают ли адреса списков в активное окно стека от `SP=0xC3` (`0xC4..0xFF`). Это проверка статических списков и source/BIN identity, не достижимости команды или передачи по проводу. Регрессии — `test_ram_pointer_table_audit.py`. |
| `source_indirect_audit.py` | Все 22 pinned ASM-файла и проверенные диапазоны циклов/ветвей | `_generated/source-indirect-idata-audit.{json,md}`: перечисляет `@R0/@R1`, разделяет IDATA и `MOVX` XDATA, фиксирует прямую локальную литеральную цель там, где её можно доказать без перехода через метку/ветвь, и применяет отдельный проверяемый файл ручных диапазонов для циклов и ветвей. Контрольные значения этого снимка: 122 sites, 87 локальных целей, 35 проверенных диапазонов, 0 неразрешённых, 1 пересечение с окном стека только в стартап-очистке. Это адресный source census, не доказательство runtime reachability, lifetime или stack high-water. Регрессии — `test_source_indirect_audit.py`. |
| `source_indirect_owner_audit.py` | Source-level косвенный census, pinned ASM, ASEM-51/C509.MCU, CFG, reachable disassembly и raw reference BIN | `_generated/source-indirect-owner-audit.{json,md}`: сопоставляет source label и полную инструкцию с ASEM listing, затем требует совпадения байтов и reference BIN, прежде чем показать CFG-функцию/root-контекст. Macro body сопоставляется только при точном совпадении всей упорядоченной последовательности инструкций; 12 indirect sites единственного активного развёртывания получили owner. Итог pinned snapshot: 120 уникальных CFG owners, один неоднозначный кандидат, один byte-matched адрес без CFG owner. Помечает startup zero-fill и generic response serializer отдельно; runtime cross-root перечень сократился с 37 до 23 IDATA-адресов. Это static evidence, не естественная достижимость, временное пересечение или RAM lifetime. Регрессии — `test_source_indirect_owner_audit.py`. |
| `source_idata_overlay_audit.py` | `_generated/source-ram-owner-audit.json` и `_generated/source-indirect-owner-audit.json` | `_generated/source-idata-overlay-audit.{json,md}`: сводит только lower-IDATA byte addresses, отдельно показывает same-instruction прямой↔`@Ri` перенос и сохраняет upper direct/SFR и caller-selected response lists вне alias-объединения. В pinned snapshot из 120 direct lower-IDATA cells одна совпадает с фиксированными indirect runtime targets (`0x73`); дополнительно найдено 17 явных одноинструкционных переносов. Ни совпадение адреса, ни перенос не доказывают lifetime, порядок или одновременное выполнение. Регрессии — `test_source_idata_overlay_audit.py`. |
| `source_storage_identity_audit.py` | `_generated/source-ram-owner-audit.json`, `source-indirect-owner-audit.json`, `ram-pointer-table-audit.json` | `_generated/source-storage-identity-audit.{json,md}`: сводит по физическому IDATA byte адресу direct whole-byte/bit references (включая раскрытые macro refs), `@Ri` runtime/clear ranges и точные адреса из шести BIN-сверенных response lists; direct SFR `0x80..0xFF` и dynamic caller-selected read остаются отдельными. В pinned snapshot: 742 bit refs по 16 байтам, 119 fixed runtime sites, 72 list memberships/38 target bytes и 41 адрес с несколькими не-init классами. Это inventory, не доказательство живого значения, естественного выбора списка или race. Регрессии — `test_source_storage_identity_audit.py`. |
| `watchdog_audit.py` | Зафиксированные ASM/A51 исходники | Возвращает инвентарь прямых `WDTREL` reload-записей, последовательных `SETB WDT`/`SETB SWDT`, непарных set-инструкций и прямых `CLR`. Не раскрывает макросы и не выбирает compile-time `IF/ELSE`; найденные места нельзя трактовать как достижимые пути, срок обслуживания или аппаратный watchdog margin. `test_watchdog_audit.py` проверяет сканер на фикстурах и фиксирует исходный инвентарь J7ESA v0.4.9. |
| `source_flow_partition.py` | `_generated/source-branch-crosswalk-MOD00_FNDF24.json` и `_generated/source-image-audit.json` | `_generated/source-flow-partition-MOD00_FNDF24.{json,md}`: отдельно распределяет branch-PC и инструкции CFG. Кроме точных совпадений source-file/line, инструкции без текстового соответствия ограниченно относятся к области только когда их ближайшие уникально сопоставленные соседние инструкции не далее 0x100 байт принадлежат одной области; этот вывод маркируется отдельно. Неоднозначные и остальные непокрытые инструкции остаются явным списком. Сохраняются SHA-256 исходника, контрольного BIN и crosswalk; название региона задаёт навигационный контекст, не контракт или динамическое покрытие. Не меняет статус сценариев. |
| `spec_item_scope_recover.py` | Index-only строки SPEC, CFG, привязанные векторы и при необходимости базовая split-конфигурация | `_generated/recovered-reset-scope-audit.json` и конфигурация областей; вычитает уже формально назначенные ветви, восстанавливает владельца только при однозначных vector metadata либо явном `--prefer-owner`, сообщает неразрешённые точки вместо догадки. `--base-config` сохраняет существующие области и переносит относительную ссылку на source-flow partition к новому выходному файлу. Восстановленные vector-кандидаты становятся формальным scope только после проверки владельца; это не повышает статус поведения или сценариев. |
| `skeleton_gen.py` | CFG, SFR map, таблицы, `disasm.lst` и конфигурация scopes | По умолчанию создаёт каркас каждой CFG-функции в `docs/spec/unassigned/SPEC.md`. С `--split-config` и `--function-id` создаёт sub-spec-items по адресным областям крупной функции прямо в целевом модульном SPEC. Scope по `source_flow_region` держит точный branch-PC набор отдельно от набора сопоставленных инструкций CFG; поэтому ресурс до/после ветви внутри source region включается в нужный контракт без расширения сценарного branch scope. Автоматические SFR/биты, RAM-операнды, таблицы и вызовы фильтруются по адресу инструкции; семантика сохраняется по ID внутри маркеров `SEMANTIC:*:BEGIN/END`. |
| `top-level-scopes.json` | Ручное решение о границах семантических ветвей | Конфигурация разбиения больших функций; в ней задаются только ID, название и адресные границы, а список блоков/ветвей и ресурсов извлекает `skeleton_gen.py`. |
| `spec_completeness_check.py` | CFG, tier-assignment, SPEC и измеренные векторы | `_generated/spec-completeness.json` и exit 0/1: проверяет SHA и полноту Tier manifest, наличие CFG links, Tier-specific статус/контракт/алгоритм/векторы/evidence; для A-core дополнительно проверяет верхнеуровневые ветви. Несколько SPEC-items одной функции агрегируются для F и ветвей. Табличные/SFR owner-поля намеренно не блокируют эту проверку. Код 0 — критерий G1; иначе отчёт показывает недостающие контракты. |
| `diagram_gen.py` | Item-level YAML frontmatter и нумерованный алгоритм из `SPEC.md` | `_generated/diagrams/SPEC-<module>-<NNN>.mmd`: строит Mermaid-граф для пунктов с matching `id`; использует явные `BR-NNN` цели taken/fallthrough и явные переходы `к шагу N`, последовательное соединение применяется только без явного перехода. Скрипт сообщает ошибку на отсутствующий шаг/неполную ветвь и не пытается угадывать условие из прозы. |
| `spec_link_candidates.py` | CFG, модульные SPEC и наблюдения в локальных `vectors.json` | `_generated/spec-link-candidates.json`: сопоставляет адреса из текста SPEC и PC-точки из записанных наблюдений со CFG-функциями, выше ранжирует упоминание entry и фактически наблюдённый entry PC. Breakpoint-планы не учитываются как исполнение. Отчёт — только индекс кандидатов для ручной проверки владельца/семантики; автоматическая запись `CFG Functions:` не выполняется. |

## Эмулятор

`run_cycles` можно применять без останавливающего breakpoint: сигнальная функция вызывает
`twatch(N)`, затем выставляет `_break_`, поэтому Keil останавливается после
ограниченного окна и снимается конечное состояние. Сценарий `serial0_input`
задаёт массив `bytes`, `initial_delay` и отдельную паузу `gaps_after` между
каждой парой; эмулятор исполняет `T N` и подаёт каждый байт через `S0IN`,
не записывая RAM/SFR. Явные `T N` оставляют порядок внешнего ввода
воспроизводимым в Keil command stream.
`tracepoints` задаёт ID, BIN-адрес и опциональные диапазоны RAM/SFR/портов.
Runner ставит Keil `BreakSet` callback, печатающий `PC`, `STATES` и выбранные
поля с продолжением выполнения; серия попадает в `snapshot.tracepoints` в том
же порядке, что и в логе. Это наблюдательная инструментовка, но она может
иметь накладные расходы на эмулятор/хост; её сравнивают с контрольным прогоном
без tracepoints и не превращают `STATES` в физическое время ЭБУ. `vecgen.py`
сохраняет короткие серии в векторе, а длинные сводит к счётчикам/экстремумам с
SHA-256 полного лога; raw Keil log остаётся проверяемым источником всех событий.
Это безопасный способ
проверить естественный reset-started профиль, когда точка остановки заранее
неизвестна; конечный снимок не является трассой максимума между выборками.
Без `run_cycles`, `single_step`, breakpoint или `checkpoint_sequence` запуск
не принимается, чтобы не оставлять симулятор в неограниченном `G`. Семантика
`twatch`/`_break_` описана в [Keil Signal Functions](https://www.keil.com/support/man/docs/uv4cl/uv4cl_df_signalfunctions.htm)
и [System Variables](https://www.keil.com/support/man/docs/uv4cl/uv4cl_db_exp_sysvariables.htm).

Для множества коротких локальных branch-проб используйте `vecgen.py --execute
--batch`: он загружает один и тот же reference BIN, сбрасывает эмулятор между
сценариями и выполняет их одним headless-процессом Keil. Batch разрешает только
reset-started probes с явным `start_pc` и одним breakpoint либо одним
single-step; временные стимулы и серии reset-started checkpoints выполняются
обычным режимом. Каждый снимок отделён уникальным маркером в общем логе, а
проверки successor PC выполняются независимо для каждого сценария.

В `_generated/spec-completeness.json` поле `conditional_successor_audit`
дополнительно считает отдельно покрытые explicit-branch и fall-through
переходы внутри объявленных CFG scope. Сейчас это диагностическая сводка и она
не меняет exit code: основной completeness gate продолжает проверять явные
CFG-рёбра с `kind=branch`. Поэтому нулевое число `uncovered` в этой сводке
нельзя трактовать как закрытие остальных функций или сценариев.

Keil µVision CLI вызывается в порядке `-d PROJECT -j0 -t Simulator`; GUI не
открывается. INI использует экранированные Windows-пути в синтаксисе Keil и
снимает выбранные поля прямыми вызовами `printf` после остановки на breakpoint.
Значение `STATES` — приближённый счётчик состояний процессора: модель памяти и
дополнительные циклы ожидания обращений к ней Keil не учитывает.
Временные HEX/INI/log по умолчанию идут в ASCII-путь
`C:\OpenJ7RefSimProbe\openj7_phase1_tooling`, поскольку старый Keil CLI
нестабилен с Unicode/пробелами в пути; JSON-результаты остаются в
`docs/spec/_generated/`. Этот отдельный каталог создаётся, исходные probe
файлы не перезаписываются. `emu.py check`
показывает наличие `UV4.exe`, BIN и опционального проекта. Для фактического
запуска используйте лицензированный C509-L Simulator project и сценарий с
`breakpoints`, иначе команда `G` может не завершиться. `set_port` меняет
защёлку порта и сам по себе не моделирует внешний вывод; `inject_interrupt`
требует явное Keil VTREG `signal_expr`, не подменяет прерывание записью PC.
`start_pc` вместе с `RESET` допускается для узкого instruction-level oracle:
после reset и начальной установки регистров PC помещается только в 64-КиБ BIN.
Вектор должен явно описывать seeded entry и не доказывает достижимость пути при
естественном старте.
Если проект или конкретная VTREG-модель недоступны, сохраните точное
ограничение в `docs/spec/OPEN-QUESTIONS.md`; план вектора не повышайте до
измеренного.

Для Keil-проб, зависящих от `DPSEL`, используйте профиль C509-L. Адаптер при
staging target с `Device=C509-L`, `Vendor=Infineon` добавляет `MOD517DP` и
`MOD517AU` в CPU-настройки, выбирает `S8051.DLL` с `D500.DLL/T500.DLL -p509`
и не изменяет исходный `.uvproj`. Регрессионные тесты проверяют как staged
C509-L проект, так и неизменность других профилей. Это важно: первая
synthetic error-list проба унаследовала DLL-профиль `-p517A` и не задавала
C509-L extensions; её `count=0` был артефактом конфигурации. Повтор с
корректным профилем дал `IDATA[0x93]=64`, `DPTR0=0xF552` и байтовое совпадение
максимального 64-записного внутреннего списка. Вектор debugger-seeded и не
доказывает естественную достижимость всех статусов или wire-поведение.
Официальные ссылки: [профиль C509-L](https://www.keil.com/dd/chip/2957.htm),
[ограничения C51](https://www2.keil.com/limits).

## Ограничения вывода

Декодер следует только прямым переходам с reset/vector slots. Распределение
кода по функциям выведено из векторов и адресов прямых вызовов; хвостовые
переходы и `JMP @A+DPTR` могут менять границы. SFR-карта охватывает прямые
операнды, но не все косвенные/периферийные эффекты. Кодовые таблицы из `MOVC`
— адресные кандидаты; диапазон «до следующего кандидата» является эвристикой,
не размером доказанным загрузчиком. Любую неоднозначность оставляйте явной и
не превращайте машинную догадку в нормативное поведение.

## Сборка CHM

После `mkdocs build` используйте `package_chm.py` с каталогами собранного
сайта и PDF, например:

```powershell
python tools/spec-extract/package_chm.py `
  --root . `
  --site docs/chm/site `
  --pdf docs/chm/OpenJ7-Reference.pdf `
  --release docs/chm/release `
  --hhc "C:/Program Files (x86)/HTML Help Workshop/hhc.exe"
```

Для CHM предпочтителен Microsoft HTML Help Workshop (`hhc.exe`); на Windows
его код возврата `1` означает успешную компиляцию, поэтому сборщик также
проверяет сигнатуру ITSF выходного файла. CHM-копия HTML получает именованные
якоря и явные пути `index.html` для legacy-резолвера. В CHM включаются PNG
fallback-схемы; Mermaid JavaScript, SVG, webmanifest и web-font ресурсы
остаются только в веб-версии. Сборщик сохраняет stdout/stderr компилятора в
папке `chm/` выпуска.
