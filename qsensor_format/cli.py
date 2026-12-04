from __future__ import annotations
import argparse, json, sys
from . import __version__
from .data import allan, check, load, resample

TEMPLATE = {
    "spec": "qsf/0.1", "id": "example-recording-001",
    "sensor": {"type": "opm-magnetometer", "vendor": "", "model": "", "serial": ""},
    "site": {"name": "", "lat": None, "lon": None, "elevation_m": None},
    "time": {"base": "UTC", "start": "2026-01-01T00:00:00Z", "unit": "s", "sample_rate_hz": 100, "clock_source": "GPS-disciplined"},
    "channels": [{"name": "bz", "quantity": "magnetic_flux_density", "unit": "T", "axis": "z", "frame": "sensor", "range": [-1e-4, 1e-4]}],
    "calibration": {"date": "", "method": "", "certificate": ""},
    "license": "CC-BY-4.0",
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qsf", description="Open data format for quantum sensor recordings.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="print a metadata template")
    c = sub.add_parser("check", help="validate STEM.qsf.json + STEM.csv"); c.add_argument("stem")
    a_ = sub.add_parser("allan", help="Allan deviation of a channel"); a_.add_argument("stem"); a_.add_argument("channel")
    r = sub.add_parser("resample", help="write a channel on a uniform grid as CSV"); r.add_argument("stem"); r.add_argument("channel"); r.add_argument("--step", type=float, required=True)
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    if a.cmd == "init":
        print(json.dumps(TEMPLATE, indent=2)); return 0
    if a.cmd == "check":
        errs = check(a.stem)
        for e in errs:
            print(f"problem: {e}")
        print("valid QSF recording" if not errs else f"{len(errs)} problem(s)")
        return 1 if errs else 0
    meta, t, cols = load(a.stem)
    if a.channel not in cols:
        print(f"no channel '{a.channel}'"); return 2
    if a.cmd == "allan":
        tau0 = (t[-1] - t[0]) / (len(t) - 1)
        print("tau_s,adev")
        for tau, d in allan(cols[a.channel], tau0):
            print(f"{tau:.6g},{d:.6g}")
        return 0
    g, y = resample(t, cols[a.channel], a.step)
    print(f"t,{a.channel}")
    for x, v in zip(g, y):
        print(f"{x:.9g},{v:.9g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
