"""Load a recording, check data against metadata, compute Allan deviation, resample."""
from __future__ import annotations
import csv, json, math
from typing import Dict, List, Tuple
from .spec import validate


def load(stem: str) -> Tuple[Dict, List[float], Dict[str, List[float]]]:
    meta = json.load(open(stem + ".qsf.json"))
    with open(stem + ".csv", newline="") as fh:
        r = csv.DictReader(fh)
        rows = list(r)
    t = [float(x["t"]) for x in rows]
    cols = {c["name"]: [float(x[c["name"]]) if x[c["name"]] not in ("", "nan") else math.nan for x in rows]
            for c in meta.get("channels", [])}
    return meta, t, cols


def check(stem: str) -> List[str]:
    try:
        meta, t, cols = load(stem)
    except KeyError as k:
        return [f"CSV is missing column {k}"]
    e = validate(meta)
    if any(b <= a for a, b in zip(t, t[1:])):
        e.append("t must be strictly increasing")
    rate = meta.get("time", {}).get("sample_rate_hz")
    if rate and len(t) > 2:
        med = sorted(b - a for a, b in zip(t, t[1:]))[(len(t) - 1) // 2]
        if abs(med * rate - 1) > 0.01:
            e.append(f"median sample spacing {med:.6g}s disagrees with sample_rate_hz {rate}")
    for c in meta.get("channels", []):
        rng = c.get("range")
        if rng:
            bad = sum(1 for v in cols[c["name"]] if not math.isnan(v) and not rng[0] <= v <= rng[1])
            if bad:
                e.append(f"{c['name']}: {bad} values outside declared range {rng}")
    return e


def allan(y: List[float], tau0: float, max_points: int = 20) -> List[Tuple[float, float]]:
    """Overlapping Allan deviation of fractional-frequency-like data at octave averaging times."""
    y = [v for v in y if not math.isnan(v)]
    n, out, m = len(y), [], 1
    while 2 * m < n and len(out) < max_points:
        avg = [sum(y[i:i + m]) / m for i in range(n - m + 1)]
        d = [(avg[i + m] - avg[i]) ** 2 for i in range(len(avg) - m)]
        out.append((m * tau0, math.sqrt(sum(d) / (2 * len(d)))))
        m *= 2
    return out


def resample(t: List[float], y: List[float], step: float) -> Tuple[List[float], List[float]]:
    """Linear interpolation onto a uniform grid, so different sensors can be aligned."""
    if len(t) < 2:
        return list(t), list(y)
    grid, out, j, x = [], [], 0, t[0]
    while x <= t[-1] + 1e-12:
        while j < len(t) - 2 and t[j + 1] < x:
            j += 1
        f = (x - t[j]) / (t[j + 1] - t[j])
        grid.append(x); out.append(y[j] + f * (y[j + 1] - y[j]))
        x = t[0] + len(grid) * step
    return grid, out
