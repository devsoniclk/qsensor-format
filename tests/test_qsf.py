import io, json, math, os, random, shutil, tempfile, unittest
from contextlib import redirect_stdout
from qsensor_format.cli import TEMPLATE, main
from qsensor_format.data import allan, check, resample
from qsensor_format.spec import validate

EX = os.path.join(os.path.dirname(__file__), "..", "examples", "opm_demo")


class T(unittest.TestCase):
    def test_template_and_example_valid(self):
        self.assertEqual(validate(TEMPLATE), [])
        self.assertEqual(check(EX), [])

    def test_units_enforced(self):
        m = json.loads(json.dumps(TEMPLATE)); m["channels"][0]["unit"] = "nT"
        self.assertTrue(any("SI 'T'" in e for e in validate(m)))
        m["channels"][0].update(unit="T", name="t")
        self.assertTrue(any("reserved" in e for e in validate(m)))

    def test_data_checks(self):
        with tempfile.TemporaryDirectory() as d:
            stem = os.path.join(d, "x")
            shutil.copy(EX + ".qsf.json", stem + ".qsf.json")
            open(stem + ".csv", "w").write("t,bz\n0,1\n0.01,2e-4\n0.005,0\n")
            errs = " ".join(check(stem))
            self.assertIn("strictly increasing", errs); self.assertIn("outside declared range", errs)

    def test_allan_white_noise(self):
        rnd = random.Random(0); y = [rnd.gauss(0, 1) for _ in range(4096)]
        a = allan(y, 1.0)
        self.assertAlmostEqual(a[0][1], 1.0, delta=0.1)
        self.assertAlmostEqual(a[4][1] / a[0][1], 1 / math.sqrt(16), delta=0.05)   # tau^-1/2

    def test_resample(self):
        g, y = resample([0, 1, 3], [0, 10, 30], 0.5)
        self.assertEqual(g, [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]); self.assertAlmostEqual(y[3], 15)

    def test_cli(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["check", EX]), 0)
            self.assertEqual(main(["allan", EX, "bz"]), 0)


if __name__ == "__main__":
    unittest.main()
