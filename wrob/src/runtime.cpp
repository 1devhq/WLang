#include "runtime.hpp"
#include <QRegularExpression>
#include <utility>
#include <stdexcept>

namespace wrob {
namespace {
[[noreturn]] void fail(const char *s) { throw std::runtime_error(s); }

// The prototype deliberately accepts just a complete, single-output program.
// No foreign functions, file access, dynamic libraries, or executable memory.
QString capture(const QString &source, const QString &pattern) {
    const auto m = QRegularExpression(QStringLiteral("\\A") + pattern + QStringLiteral("\\z"),
        QRegularExpression::DotMatchesEverythingOption).match(source);
    if (!m.hasMatch()) fail("Unsupported program syntax. See the example; only a single output expression is supported.");
    return m.captured(1);
}

class Expression {
    QString s;
    qsizetype pos = 0;
    int depth = 0;
    void space() { while (pos < s.size() && s[pos].isSpace()) ++pos; }
    bool eat(QChar c) { space(); if (pos < s.size() && s[pos] == c) { ++pos; return true; } return false; }
    qint64 number() {
        space();
        qsizetype start = pos;
        while (pos < s.size() && s[pos] >= '0' && s[pos] <= '9') ++pos;
        bool ok = false;
        auto n = s.mid(start, pos-start).toLongLong(&ok);
        if (!ok) fail("Expected a bounded integer expression.");
        return n;
    }
    static qint64 checked(qint64 a, qint64 b, QChar op) {
        // The demonstration integer domain is symmetric signed 32-bit magnitude.
        // qint64 intermediates cannot overflow for these bounded operands.
        qint64 r = 0;
        if (op == '+') r = a+b;
        else if (op == '-') r = a-b;
        else if (op == '*') r = a*b;
        else { if (!b) fail("Division by zero."); r = a/b; }
        if (r < -2147483647LL || r > 2147483647LL) fail("Prototype integer range exceeded.");
        return r;
    }
    qint64 atom() {
        if (++depth > 32) fail("Expression nesting limit exceeded.");
        qint64 r;
        if (eat('-')) r = checked(0, atom(), '-');
        else if (eat('+')) r = atom();
        else if (eat('(')) { r = sum(); if (!eat(')')) fail("Expected closing parenthesis."); }
        else { r = number(); if (r > 2147483647LL) fail("Prototype integer range exceeded."); }
        --depth;
        return r;
    }
    qint64 product() {
        auto r = atom();
        while (true) {
            if (eat('*')) r = checked(r, atom(), '*');
            else return r;
        }
    }
    qint64 sum() {
        auto r = product();
        while (true) {
            if (eat('+')) r = checked(r, product(), '+');
            else if (eat('-')) r = checked(r, product(), '-');
            else return r;
        }
    }
    QString string() {
        const auto quote = s[pos++];
        QString out;
        while (pos < s.size()) {
            auto c = s[pos++];
            if (c == quote) return out;
            if (c == '\\') {
                if (pos == s.size()) fail("Incomplete string escape.");
                c = s[pos++];
                if (c == 'n') out += '\n';
                else if (c == 't') out += '\t';
                else if (c == '\\' || c == '"' || c == '\'') out += c;
                else fail("Unsupported string escape.");
            } else {
                if (c == '\n' || c == '\r') fail("Unescaped newline in string.");
                out += c;
            }
        }
        fail("Unterminated string.");
    }
public:
    explicit Expression(QString text) : s(std::move(text)) {}
    QString evaluate(bool stringsOnly, bool singleQuotes, bool integersOnly) {
        space();
        QString result;
        if (pos < s.size() && (s[pos] == '"' || (singleQuotes && s[pos] == '\''))) {
            if (integersOnly) fail("This format requires an integer expression.");
            result = string();
        }
        else {
            if (stringsOnly) fail("This output function requires a string literal.");
            result = QString::number(sum());
        }
        space();
        if (pos != s.size()) fail("Unsupported expression or trailing tokens.");
        return result;
    }
};
} // namespace

Result execute(const QString &language, const QString &source) {
    if (source.size() > 16384) return {false, {}, QStringLiteral("Source exceeds 16 Ki UTF-16 code units.")};
    try {
        QString expr;
        bool stringsOnly = false, integersOnly = false, singleQuotes = false;
        if (language == "WC") {
            const QString prefix = R"(\s*#include\s*<stdio\.h>\s+int\s+main\s*\(\s*void\s*\)\s*\{\s*)";
            const QString end = R"(\s*;\s*return\s+0\s*;\s*\}\s*)";
            const auto fmt = QRegularExpression(prefix + R"RX(printf\s*\(\s*"%d\\n"\s*,(.*?)\))RX" + end,
                QRegularExpression::DotMatchesEverythingOption).match(source);
            if (fmt.hasMatch() && fmt.capturedStart() == 0 && fmt.capturedEnd() == source.size()) {
                expr = fmt.captured(1); integersOnly = true;
            } else {
                expr = capture(source, prefix + R"(puts\s*\((.*?)\))" + end);
                stringsOnly = true;
            }
        } else if (language == "WCPP") {
            expr = capture(source, R"(\s*#include\s*<iostream>\s+int\s+main\s*\(\s*\)\s*\{\s*std::cout\s*<<\s*(.*?)\s*<<\s*(?:'\\n'|std::endl)\s*;\s*return\s+0\s*;\s*\}\s*)");
        } else if (language == "WRS") {
            const QString prefix = R"(\s*fn\s+main\s*\(\s*\)\s*\{\s*println!\s*\()";
            const QString end = R"(\)\s*;\s*\}\s*)";
            const auto fmt = QRegularExpression(prefix + R"RX(\s*"\{\}"\s*,(.*?))RX" + end,
                QRegularExpression::DotMatchesEverythingOption).match(source);
            if (fmt.hasMatch() && fmt.capturedStart() == 0 && fmt.capturedEnd() == source.size()) {
                expr = fmt.captured(1); integersOnly = true;
            } else {
                expr = capture(source, prefix + "(.*?)" + end);
                stringsOnly = true;
            }
        } else if (language == "WPY" || language == "WLUA") {
            expr = capture(source, R"(\s*print\s*\((.*?)\)\s*)");
            singleQuotes = true;
        } else fail("No runtime for this language.");
        QString output = Expression(expr).evaluate(stringsOnly, singleQuotes, integersOnly);
        if (language == "WRS" && (output.contains('{') || output.contains('}')))
            fail("Rust format strings are not implemented yet.");
        return {true, output + '\n', {}};
    } catch (const std::exception &e) {
        return {false, {}, QString::fromUtf8(e.what())};
    }
}

QString example(const QString &language) {
    if (language == "WC") return "#include <stdio.h>\n\nint main(void) {\n    puts(\"Hello, world!\");\n    return 0;\n}\n";
    if (language == "WCPP") return "#include <iostream>\n\nint main() {\n    std::cout << \"Hello, world!\" << '\\n';\n    return 0;\n}\n";
    if (language == "WRS") return "fn main() {\n    println!(\"Hello, world!\");\n}\n";
    return "print(\"Hello, world!\")\n";
}
} // namespace wrob
