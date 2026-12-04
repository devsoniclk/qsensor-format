"""QSF v0.1: a JSON metadata header plus a CSV of readings.

A recording is two files sharing a stem: NAME.qsf.json (metadata) and NAME.csv
(columns: t, then one column per channel). Metadata pins down what a number
means: quantity, SI unit, sensor type, sampling, reference frame, clock source
and calibration, so data from different labs and vendors can be combined."""
from __future__ import annotations
from typing import Dict, List

SPEC = "qsf/0.1"
SENSOR_TYPES = ["atomic-clock", "optical-clock", "opm-magnetometer", "nv-magnetometer", "squid-magnetometer",
                "atom-interferometer-gravimeter", "atom-interferometer-accelerometer", "atom-gyroscope",
                "rydberg-rf-sensor", "other"]
QUANTITIES = {"magnetic_flux_density": "T", "fractional_frequency": "1", "frequency": "Hz", "time_offset": "s",
              "acceleration": "m/s^2", "gravity": "m/s^2", "angular_rate": "rad/s", "electric_field": "V/m",
              "temperature": "K", "phase": "rad"}
TIME_BASES = ["UTC", "TAI", "GPS", "local-monotonic"]


def validate(meta: Dict) -> List[str]:
    e = []
    if meta.get("spec") != SPEC:
        e.append(f"spec must be '{SPEC}'")
    for k in ("id", "sensor", "time", "channels"):
        if k not in meta:
            e.append(f"missing {k}")
    s = meta.get("sensor", {})
    if s and s.get("type") not in SENSOR_TYPES:
        e.append(f"sensor.type must be one of {SENSOR_TYPES}")
    t = meta.get("time", {})
    if t:
        if t.get("base") not in TIME_BASES:
            e.append(f"time.base must be one of {TIME_BASES}")
        if t.get("unit", "s") != "s":
            e.append("time.unit must be 's'")
        if "start" not in t and t.get("base") != "local-monotonic":
            e.append("time.start (ISO 8601) required unless base is local-monotonic")
    names = set()
    for i, c in enumerate(meta.get("channels", [])):
        tag = f"channel {i}"
        if not c.get("name"):
            e.append(f"{tag}: missing name")
        elif c["name"] in names or c["name"] == "t":
            e.append(f"{tag}: duplicate or reserved name '{c['name']}'")
        names.add(c.get("name"))
        q = c.get("quantity")
        if q not in QUANTITIES:
            e.append(f"{tag}: quantity must be one of {sorted(QUANTITIES)}")
        elif c.get("unit") != QUANTITIES[q]:
            e.append(f"{tag}: unit for {q} must be SI '{QUANTITIES[q]}', got '{c.get('unit')}'")
    return e
