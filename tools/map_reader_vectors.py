"""Shared reference-map inventory and boundary-safe reader vectors."""

from __future__ import annotations


MAPS = [
    ("bcn_throttle_16x16", 0, "0x75EF", "Map_BCN_Throttle_16x16"),
    ("bcn_pressure_16x16", 0, "0x99A7", "Map_BCN_Pressure_16x16"),
    ("additive_throttle_16x16", 0, "0x76EF", "Map_Additive_Throttle_16x16"),
    ("pcn_throttle_16x16", 0, "0x7CF7", "Map_PCN_Throttle_16x16"),
    ("pcn_pressure_16x16", 0, "0x9294", "Map_PCN_Pressure_16x16"),
    ("pcn_throttle_32x16", 1, "0x7CF7", "Map_PCN_Throttle_32x16"),
    ("pcn_pressure_32x32", 2, "0x9294", "Map_PCN_Pressure_32x32"),
    ("fuel_temperature_39", 3, "0x63AC", "Map_Fuel_Temperature_Coolant_39"),
    ("ignition_throttle_16x16", 0, "0x6DC8", "Map_Ignition_Throttle_16x16"),
    ("ignition_pressure_16x16", 0, "0x6AC8", "Map_Ignition_Pressure_16x16"),
    ("ignition_emergency_16x16", 0, "0x7877", "Map_Ignition_Emergency_16x16"),
    ("ignition_coolant_39", 3, "0x6EC8", "Map_Ignition_Temperature_Coolant_39"),
    ("ignition_air_39", 3, "0x84BA", "Map_Ignition_Temperature_Air_39"),
    ("target_afr_throttle_16x16", 0, "0x6953", "Map_Target_AFR_Throttle_16x16"),
    ("target_afr_pressure_16x16", 0, "0x83BA", "Map_Target_AFR_Pressure_16x16"),
    ("fuel_temperature_throttle_16x16", 0, "0x6613",
     "Map_Fuel_Temperature_Throttle_Select_16x16"),
    ("fuel_coolant_correction_39", 3, "0x866F",
     "Map_Fuel_Coolant_Correction_39"),
    ("fuel_temperature_pressure_16x16", 0, "0x9AA7",
     "Map_Fuel_Temperature_Pressure_Select_16x16"),
    ("fuel_coolant_charge_correction_39", 3, "0x8C27",
     "Map_Fuel_Coolant_Charge_Correction_39"),
]

POINTS_16 = [
    ("node_origin", 0x00, 0x00),
    ("bilinear_low", 0x21, 0x43),
    ("bilinear_mid", 0x54, 0x8C),
    ("bilinear_high", 0xA9, 0x36),
    ("edge_fraction", 0xE0, 0xEF),
    ("node_last", 0xF0, 0xF0),
]

POINTS_32X16 = [
    ("node_origin", 0x00, 0x00),
    ("bilinear_low", 0x2B, 0x43),
    ("bilinear_mid", 0x87, 0x8C),
    ("bilinear_high", 0xEF, 0x36),
    ("edge_fraction", 0xF0, 0xEF),
    ("node_last", 0xF8, 0xF0),
]

POINTS_32X32 = [
    ("node_origin", 0x00, 0x00),
    ("bilinear_low", 0x2B, 0x43),
    ("bilinear_mid", 0x87, 0x8C),
    ("bilinear_high", 0xEF, 0x36),
    ("edge_fraction", 0xF6, 0xF6),
    ("node_last", 0xF8, 0xF8),
]

POINTS_1D = [
    ("node_first", 0, 0),
    ("ascending_low_fraction", 1, 0x7F),
    ("middle_half_fraction", 10, 0x80),
    ("descending_low_fraction", 25, 0x01),
    ("last_segment", 37, 0xFF),
    ("last_safe_exact_node", 37, 0),
]


def cases() -> list[dict[str, int | str]]:
    result = []
    for map_id, (map_name, mode, address, symbol) in enumerate(MAPS):
        points = (POINTS_16 if mode == 0 else
                  POINTS_32X16 if mode == 1 else
                  POINTS_32X32 if mode == 2 else POINTS_1D)
        for point_name, x, y in points:
            result.append({
                "id": f"{map_name}:{point_name}",
                "map_id": map_id,
                "map": map_name,
                "mode": mode,
                "address": address,
                "symbol": symbol,
                "x": x,
                "y": y,
                "point": point_name,
            })
    return result
