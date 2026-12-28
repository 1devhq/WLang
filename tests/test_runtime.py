import json
from pathlib import Path
import tempfile
import unittest
from wlang.core import Module, Runtime, WLangError, MIN_I64, MAX_I64
from wlang.frontends import parse_source
from wlang.project import load_project

EXAMPLE = Path(__file__).resolve().parents[1]/"examples"/"mixed"/"wlang.json"

def invoke(language, source, args=(), **limits):
    funcs=parse_source(language,source)
    rt=Runtime({"unit":Module(funcs,frozenset({"main"}),frozenset(),frozenset())},**limits)
    return rt.invoke("unit","main",args)

class TestRuntime(unittest.TestCase):
    def test_mixed_roundtrip(self):
        out=[]
        rt,entry=load_project(EXAMPLE,output=out.append)
        self.assertEqual(rt.invoke(*entry),43)
        self.assertEqual(out,[43])

    def test_c_precedence(self):
        self.assertEqual(invoke("WC","int64_t main(void){return 2+3*4-1;}"),13)

    def test_c_division_and_remainder(self):
        self.assertEqual(invoke("WC","int64_t main(){return -7/3;}"),-2)
        self.assertEqual(invoke("WC","int64_t main(){return -7%3;}"),-1)

    def test_python_division_and_remainder(self):
        self.assertEqual(invoke("WPY","def main()->int:\n return -7//3"),-3)
        self.assertEqual(invoke("WPY","def main()->int:\n return -7%3"),2)

    def test_i64_min_literal(self):
        self.assertEqual(invoke("WPY",f"def main()->int:\n return {MIN_I64}"),MIN_I64)
        self.assertEqual(invoke("WC",f"int64_t main(){{return {MIN_I64};}}"),MIN_I64)

    def test_overflow_and_zero_division(self):
        for s in [f"int64_t main(){{return {MAX_I64}+1;}}","int64_t main(){return 3/0;}"]:
            with self.assertRaises(WLangError): invoke("WC",s)

    def test_reject_python_escape(self):
        for s in ["import os","def main()->int:\n return __import__('os')","def main()->int:\n return (1).__class__",
                  "def main()->int:\n return True","def main(x:int=1)->int:\n return x"]:
            with self.subTest(s=s), self.assertRaises(WLangError): parse_source("WPY",s)

    def test_reject_c_pointer_preprocessor_and_loop(self):
        for s in ["#include <stdio.h>","int64_t main(){return *x;}","int64_t main(){while(1){} return 0;}"]:
            with self.subTest(s=s), self.assertRaises(WLangError): parse_source("WC",s)

    def test_reject_undefined_and_duplicates(self):
        for s in ["int64_t main(){return x;}","int64_t main(){return 1;} int64_t main(){return 2;}"]:
            with self.assertRaises(WLangError): parse_source("WC",s)

    def test_argument_type_and_arity(self):
        source="int64_t main(int64_t x){return x;}"
        for a in [(),(True,),("1",),(MAX_I64+1,),(1,2)]:
            with self.subTest(a=a), self.assertRaises(WLangError): invoke("WC",source,a)

    def test_local_function(self):
        self.assertEqual(invoke("WC","int64_t add(int64_t x){return x+1;} int64_t main(){return add(4);}"),5)

    def test_resource_limits(self):
        source="int64_t main(){return main();}"
        with self.assertRaisesRegex(WLangError,"depth"): invoke("WC",source,depth=5)
        with self.assertRaisesRegex(WLangError,"budget"): invoke("WC",source,fuel=2)
        with self.assertRaises(WLangError): parse_source("WC"," "*17000)

    def mutate(self, change):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for p in EXAMPLE.parent.iterdir():
                (root/p.name).write_bytes(p.read_bytes())
            config=json.loads((root/"wlang.json").read_text())
            change(config)
            (root/"wlang.json").write_text(json.dumps(config))
            return load_project(root/"wlang.json")

    def test_denied_capability(self):
        with self.assertRaisesRegex(WLangError,"capability denied"):
            self.mutate(lambda c:c["modules"]["logic"].update(capabilities=[]))

    def test_import_and_export_enforcement(self):
        with self.assertRaisesRegex(WLangError,"import denied"):
            self.mutate(lambda c:c["modules"]["logic"].update(imports=[]))
        with self.assertRaisesRegex(WLangError,"export or signature"):
            self.mutate(lambda c:c["modules"]["math"].update(exports=["scale"]))

    def test_path_escape(self):
        with self.assertRaisesRegex(WLangError,"relative"):
            self.mutate(lambda c:c["modules"]["math"].update(source="../math.wc"))

    def test_entry_and_unsupported_language(self):
        with self.assertRaisesRegex(WLangError,"entry"):
            self.mutate(lambda c:c.update(entry=["math","private"]))
        with self.assertRaisesRegex(WLangError,"language"):
            self.mutate(lambda c:c["modules"]["math"].update(language="WRS"))

    def test_fuel_resets_between_invocations(self):
        rt,entry=load_project(EXAMPLE)
        self.assertEqual(rt.invoke(*entry),rt.invoke(*entry))

if __name__=="__main__": unittest.main()
