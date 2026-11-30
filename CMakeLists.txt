cmake_minimum_required(VERSION 3.16)
project(OpenJ7 LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(openj7_core
    src/calibration_grid.c
    src/calibration_ram.c
    src/calibration_ram_grid.c
    src/c509_code_read.c
    src/table_lookup.c
    src/byte_interpolation.c
    src/math_primitives.c
    src/idle_spark_correction.c
    src/map_sensor_diagnostic.c
    src/pressure_axis_coordinate.c
    src/afr_map_selection.c
    src/ignition_map_selection.c
    src/spark_trim.c
    src/byte_step.c
    src/cycle_fill.c
    src/map16_window.c
    src/q8_setpoint_blend.c
    src/add_fuel_state.c
    src/event_period.c
    src/ccu_event_value.c
    src/ccu_event_schedule.c
    src/timer0_event.c
    src/int6_phase_recovery.c
    src/int6_phase_entry.c
    src/int6_phase_interval.c
    src/int6_phase_decision.c
    src/int6_phase_machine.c
    src/int6_event_counter.c
    src/int6_event_runtime.c
    src/int6_runtime_context.c
    src/int6_common_state.c
    src/int6_capture_window.c
    src/int6_cc1_capture.c
    src/int6_ignition_slot.c
    src/int6_knock_sample.c
    src/crank_trigger.c
    src/crank_n_plus_one.c
    src/knock_window.c
    src/service_commands.c
    src/diag_link.c
    src/serial_clock.c
)
target_include_directories(openj7_core PUBLIC include)

option(OPENJ7_BUILD_EDITOR "Build the native Qt calibration editor" ON)

if(WIN32 AND OPENJ7_BUILD_EDITOR)
    if(MSVC AND DEFINED ENV{LADUGA_BUILDTOOLS})
        file(TO_CMAKE_PATH "$ENV{LADUGA_BUILDTOOLS}" OPENJ7_QT_SDK_ROOT)
        if(NOT Qt5_DIR AND EXISTS "${OPENJ7_QT_SDK_ROOT}/lib/cmake/Qt5/Qt5Config.cmake")
            set(Qt5_DIR "${OPENJ7_QT_SDK_ROOT}/lib/cmake/Qt5")
        endif()
        # The local SDK contains matching release/debug DLLs and plugins. Point
        # its package metadata at that SDK without changing DINSYS globally.
        if(EXISTS "${OPENJ7_QT_SDK_ROOT}/dll/Qt5Widgets.dll"
            AND EXISTS "${OPENJ7_QT_SDK_ROOT}/dll/platforms/qwindows.dll")
            set(_QT5_RUNTIME_PATHS_INITIALIZED TRUE)
            set(_QT5_DINSYS_ROOT "${OPENJ7_QT_SDK_ROOT}")
            set(_QT5_BUILD_TOOLS_ROOT "${OPENJ7_QT_SDK_ROOT}")
        endif()
    endif()
    find_package(Qt5 5.15.8 EXACT REQUIRED COMPONENTS Widgets)
    add_executable(openj7_calibration_editor WIN32
        tools/calibration-editor/native/main.cpp
    )
    target_link_libraries(openj7_calibration_editor PRIVATE Qt5::Widgets)
    add_custom_command(TARGET openj7_calibration_editor POST_BUILD
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different
            "$<TARGET_FILE:Qt5::Core>" "$<TARGET_FILE_DIR:openj7_calibration_editor>"
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different
            "$<TARGET_FILE:Qt5::Gui>" "$<TARGET_FILE_DIR:openj7_calibration_editor>"
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different
            "$<TARGET_FILE:Qt5::Widgets>" "$<TARGET_FILE_DIR:openj7_calibration_editor>"
        COMMAND "${CMAKE_COMMAND}" -E make_directory
            "$<TARGET_FILE_DIR:openj7_calibration_editor>/platforms"
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different
            "$<TARGET_FILE:Qt5::QWindowsIntegrationPlugin>"
            "$<TARGET_FILE_DIR:openj7_calibration_editor>/platforms"
        COMMAND "${CMAKE_COMMAND}" -E make_directory
            "$<TARGET_FILE_DIR:openj7_calibration_editor>/styles"
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different
            "$<TARGET_FILE:Qt5::QWindowsVistaStylePlugin>"
            "$<TARGET_FILE_DIR:openj7_calibration_editor>/styles"
        VERBATIM
    )
    if(MSVC)
        target_compile_options(openj7_calibration_editor PRIVATE /utf-8)
    endif()
    set_target_properties(openj7_calibration_editor PROPERTIES
        OUTPUT_NAME "OpenJ7 Calibration Editor"
    )
endif()

include(CTest)
if(BUILD_TESTING)
    if(MSVC)
        add_compile_options("/FI${CMAKE_CURRENT_SOURCE_DIR}/tests/assertions_enabled.h")
    else()
        add_compile_options(-include "${CMAKE_CURRENT_SOURCE_DIR}/tests/assertions_enabled.h")
    endif()

    add_executable(openj7_calibration_test tests/calibration_grid_test.c)
    target_link_libraries(openj7_calibration_test PRIVATE openj7_core)
    add_test(NAME openj7_calibration_test COMMAND openj7_calibration_test)

    add_executable(openj7_calibration_ram_test tests/calibration_ram_test.c)
    target_link_libraries(openj7_calibration_ram_test PRIVATE openj7_core)
    add_test(NAME openj7_calibration_ram_test COMMAND openj7_calibration_ram_test)

    add_executable(openj7_c509_code_read_test tests/c509_code_read_test.c)
    target_link_libraries(openj7_c509_code_read_test PRIVATE openj7_core)
    add_test(NAME openj7_c509_code_read_test COMMAND openj7_c509_code_read_test)

    add_executable(openj7_table_lookup_test
        tests/table_lookup_test.c)
    target_link_libraries(openj7_table_lookup_test PRIVATE openj7_core)
    add_test(NAME openj7_table_lookup_test
        COMMAND openj7_table_lookup_test)

    add_executable(openj7_weighted_map_sum_test
        tests/weighted_map_sum_test.c)
    target_link_libraries(openj7_weighted_map_sum_test
        PRIVATE openj7_core)
    add_test(NAME openj7_weighted_map_sum_test
        COMMAND openj7_weighted_map_sum_test)

    add_executable(openj7_map16_window_test
        tests/map16_window_test.c)
    target_link_libraries(openj7_map16_window_test
        PRIVATE openj7_core)
    add_test(NAME openj7_map16_window_test
        COMMAND openj7_map16_window_test)

    add_executable(openj7_math_primitives_test
        tests/math_primitives_test.c)
    target_link_libraries(openj7_math_primitives_test PRIVATE openj7_core)
    add_test(NAME openj7_math_primitives_test
        COMMAND openj7_math_primitives_test)

    add_executable(openj7_map_sensor_watchdog_test
        tests/map_sensor_watchdog_test.c)
    target_link_libraries(openj7_map_sensor_watchdog_test PRIVATE openj7_core)
    add_test(NAME openj7_map_sensor_watchdog_test
        COMMAND openj7_map_sensor_watchdog_test)

    add_executable(openj7_pressure_axis_coordinate_test
        tests/pressure_axis_coordinate_test.c)
    target_link_libraries(openj7_pressure_axis_coordinate_test
        PRIVATE openj7_core)
    add_test(NAME openj7_pressure_axis_coordinate_test
        COMMAND openj7_pressure_axis_coordinate_test)

    add_executable(openj7_air_fuel_map_selection_test
        tests/air_fuel_map_selection_test.c)
    target_link_libraries(openj7_air_fuel_map_selection_test
        PRIVATE openj7_core)
    add_test(NAME openj7_air_fuel_map_selection_test
        COMMAND openj7_air_fuel_map_selection_test)

    add_executable(openj7_ignition_map_selection_test
        tests/ignition_map_selection_test.c)
    target_link_libraries(openj7_ignition_map_selection_test
        PRIVATE openj7_core)
    add_test(NAME openj7_ignition_map_selection_test
        COMMAND openj7_ignition_map_selection_test)

    add_executable(openj7_spark_trim_test tests/spark_trim_test.c)
    target_link_libraries(openj7_spark_trim_test PRIVATE openj7_core)
    add_test(NAME openj7_spark_trim_test COMMAND openj7_spark_trim_test)

    add_executable(openj7_byte_step_test tests/byte_step_test.c)
    target_link_libraries(openj7_byte_step_test PRIVATE openj7_core)
    add_test(NAME openj7_byte_step_test COMMAND openj7_byte_step_test)

    add_executable(openj7_cycle_fill_test
        tests/cycle_fill_test.c)
    target_link_libraries(openj7_cycle_fill_test PRIVATE openj7_core)
    add_test(NAME openj7_cycle_fill_test
        COMMAND openj7_cycle_fill_test)

    add_executable(openj7_idle_spark_correction_test
        tests/idle_spark_correction_test.c)
    target_link_libraries(openj7_idle_spark_correction_test
        PRIVATE openj7_core)
    add_test(NAME openj7_idle_spark_correction_test
        COMMAND openj7_idle_spark_correction_test)

    add_executable(openj7_q8_setpoint_blend_test
        tests/q8_setpoint_blend_test.c)
    target_link_libraries(openj7_q8_setpoint_blend_test PRIVATE openj7_core)
    add_test(NAME openj7_q8_setpoint_blend_test
        COMMAND openj7_q8_setpoint_blend_test)

    add_executable(openj7_transient_fuel_state_test
        tests/transient_fuel_state_test.c)
    target_link_libraries(openj7_transient_fuel_state_test PRIVATE openj7_core)
    add_test(NAME openj7_transient_fuel_state_test
        COMMAND openj7_transient_fuel_state_test)

    add_executable(openj7_event_period_test tests/event_period_test.c)
    target_link_libraries(openj7_event_period_test PRIVATE openj7_core)
    add_test(NAME openj7_event_period_test COMMAND openj7_event_period_test)

    add_executable(openj7_timer0_event_test tests/timer0_event_test.c)
    target_link_libraries(openj7_timer0_event_test PRIVATE openj7_core)
    add_test(NAME openj7_timer0_event_test COMMAND openj7_timer0_event_test)

    add_executable(openj7_int6_phase_recovery_test
        tests/int6_phase_recovery_test.c)
    target_link_libraries(openj7_int6_phase_recovery_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_phase_recovery_test
        COMMAND openj7_int6_phase_recovery_test)

    add_executable(openj7_int6_phase_entry_test
        tests/int6_phase_entry_test.c)
    target_link_libraries(openj7_int6_phase_entry_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_phase_entry_test
        COMMAND openj7_int6_phase_entry_test)

    add_executable(openj7_int6_phase_interval_test
        tests/int6_phase_interval_test.c)
    target_link_libraries(openj7_int6_phase_interval_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_phase_interval_test
        COMMAND openj7_int6_phase_interval_test)

    add_executable(openj7_int6_phase_machine_test
        tests/int6_phase_machine_test.c)
    target_link_libraries(openj7_int6_phase_machine_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_phase_machine_test
        COMMAND openj7_int6_phase_machine_test)

    add_executable(openj7_int6_event_counter_test
        tests/int6_event_counter_test.c)
    target_link_libraries(openj7_int6_event_counter_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_event_counter_test
        COMMAND openj7_int6_event_counter_test)

    add_executable(openj7_int6_event_runtime_test
        tests/int6_event_runtime_test.c)
    target_link_libraries(openj7_int6_event_runtime_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_event_runtime_test
        COMMAND openj7_int6_event_runtime_test)

    add_executable(openj7_int6_runtime_context_test
        tests/int6_runtime_context_test.c)
    target_link_libraries(openj7_int6_runtime_context_test
        PRIVATE openj7_core)
    add_test(NAME openj7_int6_runtime_context_test
        COMMAND openj7_int6_runtime_context_test)

    add_executable(openj7_knock_window_test tests/knock_window_test.c)
    target_link_libraries(openj7_knock_window_test PRIVATE openj7_core)
    add_test(NAME openj7_knock_window_test COMMAND openj7_knock_window_test)

    add_executable(openj7_int6_common_state_test
        tests/int6_common_state_test.c)
    target_link_libraries(openj7_int6_common_state_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_common_state_test
        COMMAND openj7_int6_common_state_test)

    add_executable(openj7_int6_capture_window_test
        tests/int6_capture_window_test.c)
    target_link_libraries(openj7_int6_capture_window_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_capture_window_test
        COMMAND openj7_int6_capture_window_test)

    add_executable(openj7_int6_cc1_capture_test
        tests/int6_cc1_capture_test.c)
    target_link_libraries(openj7_int6_cc1_capture_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_cc1_capture_test
        COMMAND openj7_int6_cc1_capture_test)

    add_executable(openj7_int6_ignition_slot_test
        tests/int6_ignition_slot_test.c)
    target_link_libraries(openj7_int6_ignition_slot_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_ignition_slot_test
        COMMAND openj7_int6_ignition_slot_test)

    add_executable(openj7_int6_knock_sample_test
        tests/int6_knock_sample_test.c)
    target_link_libraries(openj7_int6_knock_sample_test PRIVATE openj7_core)
    add_test(NAME openj7_int6_knock_sample_test
        COMMAND openj7_int6_knock_sample_test)

    add_executable(openj7_ccu_event_value_test
        tests/ccu_event_value_test.c)
    target_link_libraries(openj7_ccu_event_value_test PRIVATE openj7_core)
    add_test(NAME openj7_ccu_event_value_test
        COMMAND openj7_ccu_event_value_test)

    add_executable(openj7_ccu_event_schedule_test
        tests/ccu_event_schedule_test.c)
    target_link_libraries(openj7_ccu_event_schedule_test PRIVATE openj7_core)
    add_test(NAME openj7_ccu_event_schedule_test
        COMMAND openj7_ccu_event_schedule_test)

    add_executable(openj7_crank_trigger_test tests/crank_trigger_test.c)
    target_link_libraries(openj7_crank_trigger_test PRIVATE openj7_core)
    add_test(NAME openj7_crank_trigger_test COMMAND openj7_crank_trigger_test)

    add_executable(openj7_crank_n_plus_one_test
        tests/crank_n_plus_one_test.c
    )
    target_link_libraries(openj7_crank_n_plus_one_test PRIVATE openj7_core)
    add_test(NAME openj7_crank_n_plus_one_test
        COMMAND openj7_crank_n_plus_one_test)

    add_executable(openj7_diag_link_test
        tests/diag_link_test.c
    )
    target_link_libraries(openj7_diag_link_test PRIVATE openj7_core)
    add_test(NAME openj7_diag_link_test
        COMMAND openj7_diag_link_test)

    add_executable(openj7_service_commands_test
        tests/service_commands_test.c
    )
    target_link_libraries(openj7_service_commands_test PRIVATE openj7_core)
    add_test(NAME openj7_service_commands_test
        COMMAND openj7_service_commands_test)

    add_executable(openj7_serial_clock_test tests/serial_clock_test.c)
    target_link_libraries(openj7_serial_clock_test PRIVATE openj7_core)
    add_test(NAME openj7_serial_clock_test COMMAND openj7_serial_clock_test)

    find_program(OPENJ7_POWERSHELL NAMES pwsh powershell)
    if(OPENJ7_POWERSHELL)
        add_test(
            NAME openj7_manifest_validator_test
            COMMAND "${OPENJ7_POWERSHELL}" -NoProfile -ExecutionPolicy Bypass
                -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/manifest_validator_test.ps1"
                -ValidatorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/validate-calibration-manifest.ps1"
        )
        add_test(
            NAME openj7_j7_inspector_test
            COMMAND "${OPENJ7_POWERSHELL}" -NoProfile -ExecutionPolicy Bypass
                -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/inspect_j7_test.ps1"
                -InspectorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/inspect-j7.ps1"
        )
        find_program(OPENJ7_ASEM51 NAMES ASEMW.EXE
            PATHS "${CMAKE_CURRENT_SOURCE_DIR}/../../../tools/asem51"
            NO_DEFAULT_PATH
        )
        set(OPENJ7_ASSEMBLER_TEST_ARGS)
        if(OPENJ7_ASEM51)
            list(APPEND OPENJ7_ASSEMBLER_TEST_ARGS
                -AssemblerPath "${OPENJ7_ASEM51}"
                -MacroPath "${CMAKE_CURRENT_SOURCE_DIR}/include/openj7_calibration_macros.inc"
            )
        endif()
        add_test(
            NAME openj7_manifest_generator_test
            COMMAND "${OPENJ7_POWERSHELL}" -NoProfile -ExecutionPolicy Bypass
                -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/manifest_generator_test.ps1"
                -GeneratorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/generate-calibration-manifest.ps1"
                -ValidatorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/validate-calibration-manifest.ps1"
                ${OPENJ7_ASSEMBLER_TEST_ARGS}
        )
        add_test(
            NAME openj7_a2l_generator_test
            COMMAND "${OPENJ7_POWERSHELL}" -NoProfile -ExecutionPolicy Bypass
                -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/a2l_generator_test.ps1"
                -GeneratorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/generate-a2l.ps1"
                -ValidatorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/validate-calibration-manifest.ps1"
        )
        find_program(OPENJ7_BROWSER NAMES chrome.exe msedge.exe
            PATHS
                "C:/Program Files/Google/Chrome/Application"
                "C:/Program Files (x86)/Microsoft/Edge/Application"
                "C:/Program Files/Microsoft/Edge/Application"
            NO_DEFAULT_PATH
        )
        if(OPENJ7_BROWSER)
            add_test(
                NAME openj7_calibration_editor_browser_test
                COMMAND "${OPENJ7_POWERSHELL}" -NoProfile -ExecutionPolicy Bypass
                    -File "${CMAKE_CURRENT_SOURCE_DIR}/tests/calibration_editor_browser_test.ps1"
                    -BrowserPath "${OPENJ7_BROWSER}"
                    -TestRoot "${CMAKE_CURRENT_SOURCE_DIR}/tests"
            )
        endif()
    endif()
endif()

set(OPENJ7_ASEM51_LISTING "" CACHE FILEPATH
    "ASEM51 listing whose OPENJ7_MAP declarations should produce a manifest")
set(OPENJ7_FIRMWARE_BIN "" CACHE FILEPATH
    "Matching firmware BIN for OPENJ7_ASEM51_LISTING")
set(OPENJ7_MANIFEST_TARGET "openj7-assembled-firmware" CACHE STRING
    "Target name recorded in the generated calibration manifest")
set(OPENJ7_MANIFEST_OUTPUT "" CACHE FILEPATH
    "Output path for the generated calibration manifest JSON")

if(OPENJ7_ASEM51_LISTING OR OPENJ7_FIRMWARE_BIN OR OPENJ7_MANIFEST_OUTPUT)
    if(NOT OPENJ7_ASEM51_LISTING OR NOT OPENJ7_FIRMWARE_BIN OR NOT OPENJ7_MANIFEST_OUTPUT)
        message(FATAL_ERROR
            "Set OPENJ7_ASEM51_LISTING, OPENJ7_FIRMWARE_BIN, and OPENJ7_MANIFEST_OUTPUT together.")
    endif()
    if(NOT OPENJ7_POWERSHELL)
        find_program(OPENJ7_POWERSHELL NAMES pwsh powershell)
    endif()
    if(NOT OPENJ7_POWERSHELL)
        message(FATAL_ERROR "PowerShell is required to generate and validate the calibration manifest.")
    endif()
    add_custom_target(openj7_calibration_manifest ALL
        COMMAND "${OPENJ7_POWERSHELL}" -NoProfile -ExecutionPolicy Bypass
            -File "${CMAKE_CURRENT_SOURCE_DIR}/tools/generate-calibration-manifest.ps1"
            -ListingPath "${OPENJ7_ASEM51_LISTING}"
            -BinPath "${OPENJ7_FIRMWARE_BIN}"
            -Target "${OPENJ7_MANIFEST_TARGET}"
            -OutputPath "${OPENJ7_MANIFEST_OUTPUT}"
            -ValidatorPath "${CMAKE_CURRENT_SOURCE_DIR}/tools/validate-calibration-manifest.ps1"
        DEPENDS "${OPENJ7_ASEM51_LISTING}" "${OPENJ7_FIRMWARE_BIN}"
        VERBATIM
    )
endif()
