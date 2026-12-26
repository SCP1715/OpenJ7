SDCC ?= C:/Program Files/SDCC/bin/sdcc.exe
POWERSHELL ?= powershell
PYTHON ?= python
HOST_CC ?= gcc
BUILD_DIR ?= build-stage3-calibration
# ROM guard соответствует полному адресному пространству цели: 64 KiB.
OPENJ7_ROM_BUDGET_BYTES ?= 65536
OPENJ7_XRAM_BASE ?= 0xF400
OPENJ7_XRAM_SIZE ?= 0x0C00
OPENJ7_XSTACK_CANARY_ADDRESS ?=
TARGET := $(BUILD_DIR)/openj7-stage3-calibration.ihx
CCU_OUTPUTS ?= 1
OPENJ7_8_CYLINDERS ?= 0
ROTARY_ENGINE ?= 0
OPENJ7_LARGE_PCN_MAPS ?= 0
OPENJ7_MAP_7650_RPM ?= 0
OPENJ7_MAP_7470_RPM ?= 0
OPENJ7_SMOKE_TEST ?= 0
OPENJ7_TEST_ALL ?= 0
OPENJ7_TEST_OLT ?= 0
OPENJ7_TEST_EEPROM ?= 0
OPENJ7_TEST_BENCH ?= 0
OPENJ7_TEST_CUTOFF ?= 0
OPENJ7_TEST_PHASE ?= 0
OPENJ7_TEST_PHASE_MINIMAL ?= 0
OPENJ7_TEST_PUMP ?= 0
OPENJ7_TEST_STACK_GUARD ?= 0
OPENJ7_ALLOW_UNMASKED_DTC ?= 0
# По умолчанию используется выбранная для OpenJ7 конвенция EOI.
OPENJ7_INJECTION_CONVENTION_SOI ?= 0
OPENJ7_INJECTION_CONVENTION_EOI ?= 1
OPENJ7_DEBUG ?= 0
OPENJ7_SOFTWARE_BENCH ?= 0
OPENJ7_SCHEDULER_ENABLE ?= 1
OPENJ7_BOOTLOADER ?= 0
# Встраиваемый приёмник опционален; компактный OLT-трамплин остаётся в ROM.
OPENJ7_XRAM_BOOTLOADER ?= 0
OPENJ7_GENERIC_PIN_API ?= 0
TRIGGER_PROFILE ?= 60_2
CRANK_EDGE_COMPENSATION ?= 0
SDCC_MEMORY_MODEL ?= small
SDCC_OPTIMIZATION ?= size
SDCC_STACK_AUTO ?= 1
EXTRA_SDCC_FLAGS ?=
OLT_DRIVER_BUILD_DIR ?= build-olt-driver

SOURCES := \
	src/main.c \
	src/hal.c \
	src/eeprom_24lc04.c \
	src/eeprom_store.c \
	src/openj7_metadata.c \
	src/sensors.c \
	src/pressure_axis_coordinate.c \
	src/maf_fallback_fill.c \
	src/calibration.c \
	src/calibration_data.c \
	src/fuel.c \
	src/ccu_event_value.c \
	src/ignition.c \
	src/lambda.c \
	src/gtc.c \
	src/knock.c \
	src/start.c \
	src/heater.c \
	src/fan.c \
	src/pump.c \
	src/purge.c \
	src/cutoff.c \
	src/idle.c \
	src/boost.c \
	src/diagnostics.c \
src/olt.c

ifeq ($(OPENJ7_XRAM_BOOTLOADER),1)
SOURCES += src/xram_bootloader.c
endif

ifeq ($(OPENJ7_BOOTLOADER),1)
SOURCES += src/flash_m29f200.c
endif
# Модульные стенды сохраняют реальные карты и зависимости main.
ifneq ($(filter 1,$(OPENJ7_TEST_CUTOFF) $(OPENJ7_TEST_PUMP) $(OPENJ7_TEST_PHASE) $(OPENJ7_TEST_STACK_GUARD)),)
SOURCES := $(filter-out src/boost.c src/heater.c src/purge.c src/maf_fallback_fill.c src/openj7_metadata.c,$(SOURCES))
ifneq ($(OPENJ7_TEST_PUMP),1)
SOURCES := $(filter-out src/pump.c,$(SOURCES))
endif
endif
OBJECTS := $(patsubst src/%.c,$(BUILD_DIR)/%.rel,$(SOURCES))

ifeq ($(OPENJ7_TEST_PHASE_MINIMAL),1)
SOURCES := src/calibration.c src/calibration_data.c
OBJECTS := $(BUILD_DIR)/phase_pulse_smoke.rel \
	$(BUILD_DIR)/calibration.rel $(BUILD_DIR)/calibration_data.rel
endif

# Stack-automatic locals are needed because the internal DATA area is full.
ifeq ($(SDCC_MEMORY_MODEL),small)
SDCC_MODEL_FLAG := --model-small
else ifeq ($(SDCC_MEMORY_MODEL),medium)
SDCC_MODEL_FLAG := --model-medium
else
$(error SDCC_MEMORY_MODEL must be small or medium)
endif

ifeq ($(SDCC_OPTIMIZATION),size)
SDCC_OPTIMIZATION_FLAG := --opt-code-size
else ifeq ($(SDCC_OPTIMIZATION),speed)
SDCC_OPTIMIZATION_FLAG := --opt-code-speed
else
$(error SDCC_OPTIMIZATION must be size or speed)
endif

# Код прошивки пересекает 2-КиБ страницы; ACALL/AJMP здесь некорректны.
SDCC_FLAGS := -mmcs51 $(SDCC_MODEL_FLAG) --std-c99 $(SDCC_OPTIMIZATION_FLAG) \
	--fomit-frame-pointer --peep-return --code-size 65536 \
	--xram-loc $(OPENJ7_XRAM_BASE) --xram-size $(OPENJ7_XRAM_SIZE) \
	-Iinc -Icfg -Iinclude
SDCC_FLAGS += --noinvariant --no-xinit-opt
ifeq ($(SDCC_STACK_AUTO),1)
SDCC_FLAGS += --stack-auto
else ifneq ($(SDCC_STACK_AUTO),0)
$(error SDCC_STACK_AUTO must be 0 or 1)
endif
# Внешний XDATA-стек получает отдельную канарейку; аппаратный стек 8051
# по-прежнему защищается в IDATA. Адрес XDATA-маркера нельзя угадывать:
# он должен быть свободен от буферов загрузчика и глобальных объектов.
ifneq ($(findstring --xstack,$(EXTRA_SDCC_FLAGS)),)
ifeq ($(strip $(OPENJ7_XSTACK_CANARY_ADDRESS)),)
$(error --xstack requires OPENJ7_XSTACK_CANARY_ADDRESS)
endif
endif
ifneq ($(strip $(OPENJ7_XSTACK_CANARY_ADDRESS)),)
SDCC_FLAGS += -DOPENJ7_XSTACK_CANARY_ADDRESS=$(OPENJ7_XSTACK_CANARY_ADDRESS)
endif
# На текущей версии SDCC это уменьшает production ROM без изменения поведения.
# Порог 10000 выбран измерением: 100000 не уменьшил итоговый ROM.
SDCC_FLAGS += --max-allocs-per-node 10000
SDCC_CALLEE_SAVES := Calibration_Map16_Sample,Calibration_Rpm_Runtime,Calibration_Rpm_Runtime32,Calibration_Linear_Sample,Calibration_Multiply_U16_Q8,Sensor_Get_Coolant_Temperature_Code,Sensors_Get_VSS_Speed_Raw,Sensors_Get_VSS_Speed_Index,Idle_Mode_Is_Active,Start_Is_Cranking,Start_Is_Active,Diagnostics_Is_DTC_Active,HAL_Timer2_Get,eeprom24_delay,eeprom24_stop,eeprom24_send_byte,knock_hip9011_delay,Sensors_Get_Firing_Order_Cylinder,Sensors_Get_Options_5F02,Sensors_Vehicle_Is_Moving,Start_Get_State,Sensors_CTP_Has_Phase_Input,Sensors_CTP_Sync_Phase_By_Misfire_Enabled,Sensors_CTP_Overrev_Cylinder_Cutoff_Enabled,Sensors_CTP_Launch_Cylinder_Cutoff_Enabled,Sensors_CTP_Phased_Start_Enabled,Sensors_CTP_Has_VSS_Sensor,Sensors_CTP_Launch_Ignition_Retard_Enabled,Sensors_CTP_Idle_Adaptation_Disabled,Sensors_CTP_Momentary_Idle_Enabled,Sensors_CTP_Coil_Paired_Mode_Enabled,Sensors_CTP_HIP9011_Enabled,Sensors_CTP_Has_Oxygen_Sensor,Sensors_CTP_Wideband_Lambda_Enabled,Sensors_CTP_Has_Air_Temp_Sensor,Sensors_CTP_Has_EGT_Sensor
# Общий обход DTC хранит живым только индекс: обычный ABI не сохраняет
# восемь регистров повторно вокруг вложенной проверки тестовой маски.
SDCC_CALLEE_SAVES := $(SDCC_CALLEE_SAVES),HAL_Watchdog_Feed
# TX вызывается из циклов сборки ответов; сохранение живых регистров
# внутри enqueue короче повторных сохранений на каждом call site.
SDCC_CALLEE_SAVES := $(SDCC_CALLEE_SAVES),OLT_Tx_Queue_Byte
SDCC_CALLEE_SAVES := $(SDCC_CALLEE_SAVES),boost_divide_by_255,olt_tx_queue_empty,Calibration_Read_Curve,Calibration_Signed_Q8_Step,Start_Get_Coolant_Fallback_Index,Calibration_Rpm_Quantize_6,idle_powerdown_voltage_recovered,start_get_duration_ticks
SDCC_FLAGS += --callee-saves $(SDCC_CALLEE_SAVES)

ifeq ($(CCU_OUTPUTS),1)
SDCC_FLAGS += -DOPENJ7_CCU_OUTPUTS -DBOARD_J72_ES_R11_124
else ifneq ($(CCU_OUTPUTS),0)
$(error CCU_OUTPUTS must be 0 or 1)
endif

ifeq ($(OPENJ7_GENERIC_PIN_API),1)
SDCC_FLAGS += -DOPENJ7_GENERIC_PIN_API
else ifneq ($(OPENJ7_GENERIC_PIN_API),0)
$(error OPENJ7_GENERIC_PIN_API must be 0 or 1)
endif

ifeq ($(OPENJ7_8_CYLINDERS),1)
SDCC_FLAGS += -DOPENJ7_8_CYLINDERS
else ifneq ($(OPENJ7_8_CYLINDERS),0)
$(error OPENJ7_8_CYLINDERS must be 0 or 1)
endif
ifeq ($(ROTARY_ENGINE),1)
SDCC_FLAGS += -DROTARY_ENGINE
else ifneq ($(ROTARY_ENGINE),0)
$(error ROTARY_ENGINE must be 0 or 1)
endif

ifeq ($(OPENJ7_LARGE_PCN_MAPS),1)
SDCC_FLAGS += -DOPENJ7_LARGE_PCN_MAPS
else ifneq ($(OPENJ7_LARGE_PCN_MAPS),0)
$(error OPENJ7_LARGE_PCN_MAPS must be 0 or 1)
endif

ifneq ($(filter-out 0 1,$(OPENJ7_MAP_7650_RPM)),)
$(error OPENJ7_MAP_7650_RPM must be 0 or 1)
endif
ifneq ($(filter-out 0 1,$(OPENJ7_MAP_7470_RPM)),)
$(error OPENJ7_MAP_7470_RPM must be 0 or 1)
endif
ifeq ($(OPENJ7_MAP_7650_RPM)$(OPENJ7_MAP_7470_RPM),11)
$(error OPENJ7_MAP_7650_RPM and OPENJ7_MAP_7470_RPM are mutually exclusive)
endif
ifeq ($(OPENJ7_MAP_7650_RPM),1)
SDCC_FLAGS += -DOPENJ7_MAP_7650_RPM
endif
ifeq ($(OPENJ7_MAP_7470_RPM),1)
SDCC_FLAGS += -DOPENJ7_MAP_7470_RPM
endif

ifeq ($(TRIGGER_PROFILE),60_2)
SDCC_FLAGS += -DTRIGGER_60_2
else ifeq ($(TRIGGER_PROFILE),60_plus_2)
SDCC_FLAGS += -DTRIGGER_60_PLUS_2
else ifeq ($(TRIGGER_PROFILE),36_1)
SDCC_FLAGS += -DTRIGGER_36_1
else ifeq ($(TRIGGER_PROFILE),36_plus_1)
SDCC_FLAGS += -DTRIGGER_36_PLUS_1
else
$(error TRIGGER_PROFILE must be 60_2, 60_plus_2, 36_1, or 36_plus_1)
endif

ifeq ($(CRANK_EDGE_COMPENSATION),1)
SDCC_FLAGS += -DCRANK_EDGE_COMPENSATION
else ifneq ($(CRANK_EDGE_COMPENSATION),0)
$(error CRANK_EDGE_COMPENSATION must be 0 or 1)
endif

ifeq ($(OPENJ7_INJECTION_CONVENTION_SOI)$(OPENJ7_INJECTION_CONVENTION_EOI),10)
SDCC_FLAGS += -DOPENJ7_INJECTION_CONVENTION_SOI
else ifeq ($(OPENJ7_INJECTION_CONVENTION_SOI)$(OPENJ7_INJECTION_CONVENTION_EOI),01)
SDCC_FLAGS += -DOPENJ7_INJECTION_CONVENTION_EOI
else
$(error Select exactly one injection convention: SOI=1/EOI=0 or SOI=0/EOI=1)
endif

ifeq ($(OPENJ7_SMOKE_TEST),1)
OPENJ7_TEST_OLT := 1
OPENJ7_TEST_BENCH := 1
endif

ifeq ($(OPENJ7_TEST_ALL),1)
$(error OPENJ7_TEST_ALL exceeds the 64-KiB ROM budget; use a module target)
endif
ifeq ($(OPENJ7_TEST_OLT),1)
SDCC_FLAGS += -DOPENJ7_TEST_OLT
endif
ifeq ($(OPENJ7_TEST_EEPROM),1)
SDCC_FLAGS += -DOPENJ7_TEST_EEPROM
endif
ifeq ($(OPENJ7_TEST_BENCH),1)
SDCC_FLAGS += -DOPENJ7_TEST_BENCH -DOPENJ7_SOFTWARE_BENCH
endif
ifeq ($(OPENJ7_TEST_CUTOFF),1)
SDCC_FLAGS += -DOPENJ7_TEST_CUTOFF
endif
ifeq ($(OPENJ7_TEST_PHASE),1)
SDCC_FLAGS += -DOPENJ7_TEST_PHASE
endif
ifeq ($(OPENJ7_TEST_PHASE_MINIMAL),1)
SDCC_FLAGS += -DOPENJ7_INJECTION_PULSE_ONLY
endif
ifeq ($(OPENJ7_TEST_PUMP),1)
SDCC_FLAGS += -DOPENJ7_TEST_PUMP
endif
ifeq ($(OPENJ7_TEST_STACK_GUARD),1)
SDCC_FLAGS += -DOPENJ7_TEST_STACK_GUARD
endif
ifeq ($(OPENJ7_ALLOW_UNMASKED_DTC),1)
SDCC_FLAGS += -DOPENJ7_ALLOW_UNMASKED_DTC
else ifneq ($(OPENJ7_ALLOW_UNMASKED_DTC),0)
$(error OPENJ7_ALLOW_UNMASKED_DTC must be 0 or 1)
endif

ifneq ($(filter-out 0 1,$(OPENJ7_TEST_ALL) $(OPENJ7_TEST_OLT) \
	$(OPENJ7_TEST_EEPROM) $(OPENJ7_TEST_BENCH) \
	$(OPENJ7_TEST_CUTOFF) $(OPENJ7_TEST_PHASE) \
	$(OPENJ7_TEST_PHASE_MINIMAL) $(OPENJ7_TEST_PUMP) \
	$(OPENJ7_TEST_STACK_GUARD) \
	$(OPENJ7_INJECTION_CONVENTION_SOI) \
	$(OPENJ7_INJECTION_CONVENTION_EOI) \
	$(OPENJ7_LARGE_PCN_MAPS)),)
$(error OPENJ7_TEST_* variables must be 0 or 1)
endif

ifeq ($(OPENJ7_DEBUG),1)
SDCC_FLAGS += -DOPENJ7_DEBUG
endif

ifeq ($(OPENJ7_SOFTWARE_BENCH),1)
SDCC_FLAGS += -DOPENJ7_SOFTWARE_BENCH
else ifneq ($(OPENJ7_SOFTWARE_BENCH),0)
$(error OPENJ7_SOFTWARE_BENCH must be 0 or 1)
endif

ifeq ($(OPENJ7_XRAM_BOOTLOADER),1)
SDCC_FLAGS += -DOPENJ7_XRAM_BOOTLOADER
endif

ifeq ($(OPENJ7_SCHEDULER_ENABLE),1)
SDCC_FLAGS += -DOPENJ7_SCHEDULER_ENABLE
endif

SDCC_FLAGS += $(EXTRA_SDCC_FLAGS)

.DEFAULT_GOAL := all
.PHONY: all size clean bench-smoke test-olt test-olt-ucsim test-eeprom test-bench \
	test-cutoff test-phase test-injector-pulse-full test-ignition-map-full \
	test-pump test-stack-guard \
	test-all print-sdcc-flags olt_driver

all: $(TARGET) size

olt_driver:
	"$(PYTHON)" tools/build_olt_driver.py --sdcc "$(SDCC)" --build-dir "$(OLT_DRIVER_BUILD_DIR)"

$(BUILD_DIR):
	$(POWERSHELL) -NoProfile -Command "New-Item -ItemType Directory -Force -Path '$(BUILD_DIR)' | Out-Null"

$(TARGET): $(OBJECTS) | $(BUILD_DIR)
	"$(SDCC)" $(SDCC_FLAGS) -o $@ $(OBJECTS)

$(BUILD_DIR)/%.rel: src/%.c $(wildcard inc/*.h cfg/*.h) | $(BUILD_DIR)
	"$(SDCC)" $(SDCC_FLAGS) -c -o $@ $<

$(BUILD_DIR)/fuel.rel: src/fuel_injection_phase.inc \
	src/fuel_injector_pulse.inc src/fuel_injector_static_scale.inc

$(BUILD_DIR)/phase_pulse_smoke.rel: tests/phase_pulse_smoke.c \
		src/fuel_injection_phase.inc src/fuel_injector_pulse.inc \
		src/fuel_injector_static_scale.inc $(wildcard inc/*.h cfg/*.h) | $(BUILD_DIR)
	"$(SDCC)" $(SDCC_FLAGS) -c -o $@ $<

$(BUILD_DIR)/calibration_data.rel: calibration_data/rpm_quantizer_7470.inc calibration_data/rpm_quantizer_7650.inc

size: $(TARGET)
	$(POWERSHELL) -NoProfile -ExecutionPolicy Bypass -File cfg/ihx_size.ps1 \
		"$(TARGET)" $(OPENJ7_ROM_BUDGET_BYTES) $(OPENJ7_ROM_BUDGET_BYTES)

print-sdcc-flags:
	@echo SDCC_FLAGS=$(SDCC_FLAGS)

bench-smoke:
	$(MAKE) BUILD_DIR=build-iter8-bench-smoke CCU_OUTPUTS=1 \
		OPENJ7_SCHEDULER_ENABLE=1 OPENJ7_SMOKE_TEST=1 \
		OPENJ7_ALLOW_UNMASKED_DTC=1 all

test-olt:
	"$(PYTHON)" tools/run_olt_queue_test.py --output-dir build-test-olt-queue

test-olt-ucsim:
	"$(PYTHON)" tools/run_olt_queue_test.py --smoke \
		--output-dir build-test-olt-ucsim

test-eeprom:
	"$(PYTHON)" tools/run_eeprom_regression.py --output-dir build-test-eeprom \
		--driver

test-bench:
	"$(PYTHON)" tools/run_olt_queue_test.py --bench \
		--output-dir build-test-bench-olt

test-cutoff:
	$(MAKE) -B BUILD_DIR=build-test-cutoff OPENJ7_TEST_CUTOFF=1 \
		OPENJ7_ALLOW_UNMASKED_DTC=1 all
	$(POWERSHELL) -NoProfile -ExecutionPolicy Bypass -File tools/run_olt_ucsim.ps1 \
		-Image "build-test-cutoff/openj7-stage3-calibration.ihx" \
		-Listing "build-test-cutoff/main.rst" -CheckName Cutoff_Smoke_Check

test-phase:
	$(PYTHON) tests/test_injection_phase_calibration.py
	$(MAKE) -B BUILD_DIR=build-test-phase-soi OPENJ7_TEST_PHASE=1 \
		OPENJ7_INJECTION_CONVENTION_SOI=1 OPENJ7_INJECTION_CONVENTION_EOI=0 \
		OPENJ7_ALLOW_UNMASKED_DTC=1 all
	$(POWERSHELL) -NoProfile -ExecutionPolicy Bypass -File tools/run_olt_ucsim.ps1 \
		-Image "build-test-phase-soi/openj7-stage3-calibration.ihx" \
		-Listing "build-test-phase-soi/main.rst" -CheckName Phase_Smoke_SOI
	$(MAKE) -B BUILD_DIR=build-test-phase-eoi \
		OPENJ7_TEST_PHASE_MINIMAL=1 \
		OPENJ7_INJECTION_CONVENTION_SOI=0 OPENJ7_INJECTION_CONVENTION_EOI=1 \
		OPENJ7_ALLOW_UNMASKED_DTC=1 all
	$(POWERSHELL) -NoProfile -ExecutionPolicy Bypass -File tools/run_olt_ucsim.ps1 \
		-Image "build-test-phase-eoi/openj7-stage3-calibration.ihx" \
		-Listing "build-test-phase-eoi/phase_pulse_smoke.rst" \
		-CheckName Phase_Smoke_EOI

test-injector-pulse-full:
	$(POWERSHELL) -NoProfile -Command "New-Item -ItemType Directory -Force -Path 'build-test-injector-pulse' | Out-Null"
	$(HOST_CC) -std=c99 -O2 -ffunction-sections -fdata-sections \
		-DTRIGGER_60_2 -DBOARD_J72_ES_R11_124 \
		-DOPENJ7_INJECTION_CONVENTION_EOI -DOPENJ7_INJECTION_PULSE_ONLY \
		-Iinc -Icfg -Iinclude tests/phase_pulse_smoke.c \
		src/calibration.c src/calibration_data.c "-Wl,--gc-sections" \
		-o build-test-injector-pulse/phase_pulse_host.exe
	$(POWERSHELL) -NoProfile -Command "& './build-test-injector-pulse/phase_pulse_host.exe'"

test-ignition-map-full:
	$(POWERSHELL) -NoProfile -Command "New-Item -ItemType Directory -Force -Path 'build-test-ignition-map' | Out-Null"
	$(HOST_CC) -std=c99 -O2 -ffunction-sections -fdata-sections \
		-DTRIGGER_60_2 -Iinc -Icfg -Iinclude \
		tests/ignition_map_full_domain_test.c src/calibration.c \
		src/calibration_data.c "-Wl,--gc-sections" \
		-o build-test-ignition-map/ignition_map_full_domain_test.exe
	$(POWERSHELL) -NoProfile -Command "& './build-test-ignition-map/ignition_map_full_domain_test.exe'"

test-pump:
	$(MAKE) -B BUILD_DIR=build-test-pump OPENJ7_TEST_PUMP=1 \
		OPENJ7_ALLOW_UNMASKED_DTC=1 all
	$(POWERSHELL) -NoProfile -ExecutionPolicy Bypass -File tools/run_olt_ucsim.ps1 \
		-Image "build-test-pump/openj7-stage3-calibration.ihx" \
		-Listing "build-test-pump/main.rst" -CheckName Pump_Smoke_Check

test-stack-guard:
	$(MAKE) -B BUILD_DIR=build-test-stack-guard OPENJ7_TEST_STACK_GUARD=1 \
		EXTRA_SDCC_FLAGS="$(EXTRA_SDCC_FLAGS) -DOPENJ7_TEST_DTC_MASK" all
	$(POWERSHELL) -NoProfile -ExecutionPolicy Bypass -File tools/run_olt_ucsim.ps1 \
		-Image "build-test-stack-guard/openj7-stage3-calibration.ihx" \
		-Listing "build-test-stack-guard/main.rst" \
		-CheckName Stack_Guard_Smoke_Check -StackReserveBytes 2 -CpuType 52
	"$(PYTHON)" tools/run_dtc_registry_test.py --smoke-dir build-test-stack-guard \
		--output-dir build-test-dtc-suite --suite
	"$(PYTHON)" tools/run_dtc_registry_test.py --smoke-dir build-test-stack-guard \
		--output-dir build-test-xram-layout --test-source tests/xram_layout_ucsim_test.c \
		--check-name XRAM_Layout --exclude-object xram_bootloader --stack-reserve-bytes 2

test-all:
	$(error OPENJ7_TEST_ALL exceeds the 64-KiB ROM budget; use module-specific test targets)

clean:
	$(POWERSHELL) -NoProfile -Command "if (Test-Path -LiteralPath '$(BUILD_DIR)') { Remove-Item -LiteralPath '$(BUILD_DIR)' -Recurse -Force }"
