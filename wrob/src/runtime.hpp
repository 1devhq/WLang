#pragma once
#include <QString>

namespace wrob {
struct Result {
    bool ok;
    QString output;
    QString error;
};
// A bounded, host-side demonstration interpreter. Not a full language toolchain.
Result execute(const QString &language, const QString &source);
QString example(const QString &language);
}
