import os
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch
from wlang.core import WLangError, MAX_I64, MIN_I64
from wlang.wgodot import roundtrip, engine_version

def completed(argv, output, status=0):
    return subprocess.CompletedProcess(argv, status, output, "")

class WGODOTTests(unittest.TestCase):
    @patch("wlang.wgodot.find_engine", return_value="/trusted/godot")
    @patch("wlang.wgodot.subprocess.run")
    def test_roundtrip_protocol(self, run, _):
        def process(argv, **kwargs):
            self.assertNotIn("shell", kwargs)
            if "--version" in argv:
                return completed(argv, "4.5.1.stable.official\n")
            self.assertIn("--headless",argv)
            root=Path(argv[argv.index("--path")+1])
            self.assertTrue((root/"project.godot").exists())
            self.assertTrue((root/"bridge.gd").exists())
            self.assertEqual(argv[-2:],["--",str(MAX_I64)])
            return completed(argv, f"Godot Engine\nWLANG_GODOT_V1:{MAX_I64}\n")
        run.side_effect=process
        self.assertEqual(roundtrip(MAX_I64),MAX_I64)
        self.assertEqual(run.call_count,2)

    @patch("wlang.wgodot.find_engine", return_value="/trusted/godot")
    @patch("wlang.wgodot.subprocess.run")
    def test_bad_response(self, run, _):
        for response in ["", "WLANG_GODOT_V1:2", "WLANG_GODOT_V1:1\nWLANG_GODOT_V1:1",
                         "WLANG_GODOT_V1:9999999999999999999", "WLANG_GODOT_V1:1.0"]:
            with self.subTest(response=response):
                run.side_effect=[completed([], "4.5.1.stable"),completed([],response)]
                with self.assertRaises(WLangError): roundtrip(1)

    @patch("wlang.wgodot.subprocess.run", return_value=completed([], "3.5.stable"))
    def test_reject_godot_3(self, _):
        with self.assertRaisesRegex(WLangError,"requires Godot 4"):
            engine_version("/trusted/godot")

    @patch("wlang.wgodot.subprocess.run", side_effect=subprocess.TimeoutExpired("godot",10))
    def test_timeout(self, _):
        with self.assertRaisesRegex(WLangError,"failed"):
            engine_version("/trusted/godot")

    def test_invalid_input(self):
        with self.assertRaises(WLangError): roundtrip(True)

    @unittest.skipUnless(os.environ.get("GODOT4"), "real Godot 4 executable not provided")
    def test_real_engine(self):
        for value in (43, -42, MIN_I64, MAX_I64):
            with self.subTest(value=value):
                self.assertEqual(roundtrip(value),value)

if __name__ == "__main__":
    unittest.main()
