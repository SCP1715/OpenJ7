"""Seeded raw-input vectors for MOD00_FNDE9E comparison."""

from __future__ import annotations


# use_pressure, mode, rpm_q4, throttle_raw, pressure_q4,
# direct bit 0x5A, IDATA[0x6B], fallback F802, coolant index,
# air index, Hardware.4 gate
VECTORS = [
    {"id": "idle-node", "values": [0, 0, 0x20, 0, 0, 0, 0, 0, 0, 0, 0]},
    {"id": "low-fraction-subtract", "values": [0, 0, 0x53, 20, 0, 1, 1, 0, 10, 16, 1]},
    {"id": "mid-map-no-subtract", "values": [0, 0, 0x87, 32, 0, 0, 1, 0, 20, 20, 1]},
    {"id": "upper-node-subtract", "values": [0, 0, 0xE0, 64, 0, 0, 0, 0, 38, 0, 0]},
    {"id": "wrap-subtract", "values": [0, 0, 0xA4, 100, 0, 1, 1, 0, 37, 38, 1]},
    {"id": "no-subtract-state", "values": [0, 0, 0x60, 1, 0, 0, 1, 0, 17, 0, 1]},
]
