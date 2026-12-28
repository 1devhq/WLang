#include "runtime.hpp"
#include <QTextStream>
int main() {
    int failed = 0;
    auto check = [&](bool ok, const char *name) {
        if (!ok) { QTextStream(stderr) << "FAIL: " << name << '\n'; ++failed; }
    };
    for (auto lang : {"WC","WCPP","WRS","WPY","WLUA"}) {
        auto result = wrob::execute(lang, wrob::example(lang));
        check(result.ok && result.output == "Hello, world!\n", lang);
        auto changed = wrob::example(lang);
        changed.replace("Hello, world!", "Edited <b>text</b>");
        result = wrob::execute(lang, changed);
        check(result.ok && result.output == "Edited <b>text</b>\n", "edited source");
    }
    check(wrob::execute("WC", R"(#include <stdio.h>
int main(void) { printf("%d\n", (6+7)*3); return 0; })").output == "39\n", "C arithmetic");
    check(wrob::execute("WRS", R"(fn main() { println!("{}", (6+7)*3); })").output == "39\n", "Rust arithmetic");
    check(wrob::execute("WCPP", R"(#include <iostream>
int main() { std::cout << (6+7)*3 << std::endl; return 0; })").output == "39\n", "C++ arithmetic");
    check(wrob::execute("WPY", "print((6+7)*3)").output == "39\n", "precedence");
    check(wrob::execute("WLUA", "print(-3*4+2)").output == "-10\n", "negative");
    check(!wrob::execute("WPY","print(1/2)").ok, "unsupported operator rejected");
    check(!wrob::execute("WPY","print(open('/etc/passwd'))").ok, "no file access");
    check(!wrob::execute("WLUA","print(1)\nos.execute('ls')").ok, "no extra program");
    check(!wrob::execute("WCPP","system(\"ls\");").ok, "no native call");
    check(!wrob::execute("WPY","print(2147483647+1)").ok, "bounded arithmetic");
    check(!wrob::execute("WPY","print("+QString(100,'(')+"1"+QString(100,')')+")").ok, "bounded depth");
    check(!wrob::execute("WPY",QString(16385,'x')).ok, "bounded source");
    QTextStream(stdout) << (failed ? "Runtime tests failed" : "Wrob native runtime tests passed") << '\n';
    return failed != 0;
}
