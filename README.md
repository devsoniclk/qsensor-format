# qsensor-format (QSF)

**An open data format for quantum sensors.**

Atomic clocks, optically pumped and NV magnetometers, atom interferometer gravimeters and Rydberg RF sensors are leaving the lab, and every vendor writes data its own way. QSF is a deliberately small format: a JSON metadata file plus a plain CSV, with SI units enforced, so readings from different devices and sites can be checked, aligned and compared.

```bash
pip install git+https://github.com/devsoniclk/qsensor-format
qsf init > site1.qsf.json            # then write site1.csv with columns t,<channel>...
qsf check examples/opm_demo           # metadata + data consistency
qsf allan examples/opm_demo bz        # overlapping Allan deviation
qsf resample examples/opm_demo bz --step 0.05
```

Metadata records sensor type, quantity and SI unit per channel, axis and frame, time base (UTC, TAI, GPS or monotonic) and clock source, sample rate, declared range, calibration and licence. `check` catches non-SI units, time going backwards, sample-rate mismatches and out-of-range values.

The format borrows its two-file pattern from open sensor formats such as SigMF and TSDF. Version 0.1: feedback from sensor teams is welcome before 1.0. The example recording is synthetic. MIT licensed, no dependencies.
