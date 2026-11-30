#include "calibration.h"
#include "cutoff.h"
#include "diagnostics.h"
#include "idle.h"

#include <stdio.h>
#include <stdlib.h>

volatile uint8_t g_sensor_throttle_raw;
volatile uint8_t g_sensor_map_raw;
volatile uint8_t g_sensor_coolant_raw;
volatile uint16_t g_sensor_rpm_raw;

static void require(int condition, const char *message)
{
    if (!condition) {
        fprintf(stderr, "FAIL: %s\n", message);
        exit(EXIT_FAILURE);
    }
}

static volatile OpenJ7_DTC_Entry *find_dtc(uint16_t code)
{
    uint8_t i;

    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == code) {
            return &g_dtc_list[i];
        }
    }
    return 0;
}

int main(void)
{
    volatile OpenJ7_DTC_Entry *entry;

    g_sensor_rpm_raw = 7001u;
    Cutoff_Calculate();
    require(g_fuel_cut_active != 0u, "cutoff enters above entry threshold");
    g_sensor_rpm_raw = 5500u;
    Cutoff_Calculate();
    require(g_fuel_cut_active != 0u, "cutoff holds inside hysteresis");
    g_sensor_rpm_raw = 5200u;
    Cutoff_Calculate();
    require(g_fuel_cut_active == 0u, "cutoff releases below resume threshold");

    g_sensor_map_raw = 0u;
    Diagnostics_Process();
    entry = find_dtc(0x0105u);
    require(entry != 0 && entry->status == OPENJ7_DTC_STATUS_ACTIVE
        && entry->age == 0xFFu, "MAP out-of-range creates active DTC");
    g_sensor_map_raw = 0x80u;
    Diagnostics_Process();
    require(entry->status == OPENJ7_DTC_STATUS_STORED
        && entry->age == 0xFEu, "inactive DTC ages down");
    Diagnostics_Set_Throttle_Fault(1u);
    Diagnostics_Process();
    entry = find_dtc(0x0120u);
    require(entry != 0 && entry->status == OPENJ7_DTC_STATUS_ACTIVE,
        "throttle fault input creates DTC");

    g_sensor_rpm_raw = 850u;
    g_sensor_throttle_raw = 128u;
    g_sensor_coolant_raw = 128u;
    Idle_Calculate();
    require(g_idle_steps != 0u, "idle target comes from .j7 table path");
    require(g_idle_steps <= Calibration_Idle_Max_Steps[0],
        "idle target respects calibrated maximum");

    puts("PASS: cutoff hysteresis, DTC aging, table-based idle");
    return EXIT_SUCCESS;
}
