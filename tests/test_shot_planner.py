import io
import json
import sys
import pathlib
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from shot_planner import main, plan, resolve_wps, to_md, to_srt, ts


class T(unittest.TestCase):
    def test_times_sum_to_duration(self):
        s, _ = plan(["one two three", "four five six seven"], duration=20)
        self.assertAlmostEqual(s[-1]["end"], 20, delta=0.1)

    def test_chunks(self):
        s, _ = plan(["word " * 10] * 6, duration=30, chunk=10)
        self.assertGreaterEqual(max(x["chunk"] for x in s), 2)

    def test_srt(self):
        self.assertIn("-->", to_srt(plan(["hello world"], 10)[0]))

    def test_ts_millisecond_carry(self):
        # 9.9996s rounds to 10.000s, never "00:00:09,1000".
        self.assertEqual(ts(9.9996), "00:00:10,000")
        self.assertEqual(ts(3661.5), "01:01:01,500")

    def test_validation(self):
        for kwargs in ({"duration": 0}, {"chunk": 0}, {"wps": -1}):
            with self.assertRaises(ValueError):
                plan(["hello world"], **kwargs)
        with self.assertRaises(ValueError):
            plan(["", "   "])

    def test_md_escapes_pipes(self):
        s, _ = plan(["LANTERN | SWORD, vote now"], duration=10)
        self.assertIn(r"LANTERN \| SWORD", to_md(s))

    def test_json_cli(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".txt", delete=False) as fh:
            fh.write("You scroll for seven hours a day.\nSo what filled theirs?\n")
            path = fh.name
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([path, "--duration", "30", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(len(data["shots"]), 2)
        self.assertAlmostEqual(data["shots"][-1]["end"], 30, delta=0.1)

    def test_pause_keeps_exact_seconds(self):
        s, raw = plan(["one two three four five", "[pause 2]",
                       "six seven eight nine ten"], duration=12)
        self.assertEqual(s[1]["seconds"], 2)
        self.assertTrue(s[1]["pause"])
        self.assertFalse(s[0]["pause"])
        self.assertAlmostEqual(s[-1]["end"], 12, delta=0.1)
        # Natural runtime counts the beat too: 2s speech + 2s pause + 2s.
        self.assertAlmostEqual(raw, 6, delta=0.01)

    def test_pause_default_and_srt_skips_it(self):
        s, _ = plan(["hello world now", "[pause]", "vote lantern or sword"],
                    duration=10)
        self.assertEqual(s[1]["seconds"], 1)
        srt = to_srt(s)
        self.assertNotIn("[pause]", srt)
        self.assertEqual(srt.count("-->"), 2)
        self.assertTrue(srt.startswith("1\n"))

    def test_pause_validation(self):
        with self.assertRaises(ValueError):
            plan(["hello world", "[pause 30]"], duration=30)
        with self.assertRaises(ValueError):
            plan(["[pause 2]", "[pause]"], duration=30)

    def test_language_profiles(self):
        self.assertEqual(resolve_wps("english"), 2.5)
        self.assertEqual(resolve_wps("hindi"), 2.0)
        # An explicit pace always beats the profile.
        self.assertEqual(resolve_wps("hindi", 3.0), 3.0)
        with self.assertRaises(ValueError):
            resolve_wps("klingon")
        with self.assertRaises(ValueError):
            resolve_wps("hindi", 0)
        # Same words, Hindi profile: longer natural runtime.
        line = " ".join(["shabd"] * 20)
        _, english_raw = plan([line], duration=30,
                              wps=resolve_wps("english"))
        _, hindi_raw = plan([line], duration=30,
                            wps=resolve_wps("hindi"))
        self.assertGreater(hindi_raw, english_raw)

    def test_hindi_cli_json(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".txt", delete=False,
                encoding="utf-8") as fh:
            fh.write(" ".join(["shabd"] * 20) + "\n")
            path = fh.name
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([path, "--duration", "30", "--language", "hindi",
                         "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["language"], "hindi")
        self.assertEqual(data["wps"], 2.0)
        self.assertAlmostEqual(data["natural_seconds"], 10, delta=0.01)

    def test_cli_errors_are_clean(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(main(["/nonexistent/script.txt"]), 2)
        self.assertIn("cannot read", err.getvalue())


if __name__ == "__main__":
    unittest.main()
