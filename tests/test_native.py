import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from wlang.core import WLangError
from wlang.native import native_run, native_flow, native_status, BACKENDS

ROOT=Path(__file__).resolve().parents[1]
FLOW=ROOT/"examples/native-five/wlang.json"
AVAILABLE=native_status()

class NativeTests(unittest.TestCase):
    def test_all_toolchain_names(self):
        self.assertEqual(set(BACKENDS),{"WC","WCPP","WRS","WPY","WLUA"})

    @patch("wlang.native.prepare")
    def test_explicit_trust_required(self, prepare):
        with self.assertRaisesRegex(WLangError,"trusted-local"):
            native_run("WPY","missing")
        with self.assertRaisesRegex(WLangError,"trusted-local"):
            native_flow(FLOW,5)
        prepare.assert_not_called()

    def test_actual_source_backends(self):
        fixtures=[
            ("WC","add.wc",7,10),
            ("WCPP","multiply.wcpp",7,14),
            ("WRS","subtract.wrs",7,3),
            ("WPY","square.wpy",7,49),
            ("WLUA","final.wlua",7,13)]
        for lang,filename,arg,expected in fixtures:
            with self.subTest(lang=lang):
                if not AVAILABLE[lang]: self.skipTest(f"{lang} toolchain not installed")
                out,err=native_run(lang,FLOW.parent/filename,stdin=f"{arg}\n".encode(),trusted=True)
                self.assertEqual(out.strip(),str(expected).encode())

    @unittest.skipUnless(all(AVAILABLE.values()), "all five native toolchains required")
    def test_full_pipeline(self):
        self.assertEqual(native_flow(FLOW,5,trusted=True),150)
        self.assertEqual(native_flow(FLOW,-3,trusted=True),22)

    def test_python_native_features_and_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"advanced.wpy"
            path.write_text("import json, sys\nfrom collections import Counter\nprint(json.dumps(dict(Counter(sys.argv[1:]))))\n")
            result,_=native_run("WPY",path,args=["a","b","a"],trusted=True)
            self.assertEqual(json.loads(result),{"a":2,"b":1})

    def test_output_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"large.wpy"; path.write_text("print('x' * 2000000)\n")
            with self.assertRaisesRegex(WLangError,"output limit"):
                native_run("WPY",path,trusted=True)

    def test_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"wait.wpy";path.write_text("import time\ntime.sleep(10)\n")
            with self.assertRaisesRegex(WLangError,"timed out"):
                native_run("WPY",path,trusted=True,timeout=1)

    def test_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"exit.wpy";path.write_text("raise SystemExit(42)\n")
            with self.assertRaisesRegex(WLangError,"exited with 42"):
                native_run("WPY",path,trusted=True)

    def make_flow(self, root, source):
        path=root/"wlang.json"
        path.write_text(json.dumps({"abi":"wlang/native-flow/0.1","stages":[
            {"name":"step","language":"WPY","source":source}]}))
        return path

    def test_reject_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=self.make_flow(Path(tmp),"../outside.wpy")
            with self.assertRaisesRegex(WLangError,"relative"):
                native_flow(path,5,trusted=True)

    def test_strict_integer_protocol(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); path=self.make_flow(root,"bad.wpy")
            for output in ["hello","1.0","01","1\n2","9223372036854775808"]:
                (root/"bad.wpy").write_text(f"print({output!r})\n")
                with self.subTest(output=output),self.assertRaises(WLangError):
                    native_flow(path,5,trusted=True)

if __name__=="__main__": unittest.main()
