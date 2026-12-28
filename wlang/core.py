"""Small bounded, typed reference evaluator. Guest source never reaches eval/exec."""
from dataclasses import dataclass
import re

class WLangError(Exception):
    pass

MIN_I64, MAX_I64 = -(1 << 63), (1 << 63) - 1
MAX_SOURCE = 16384
MAX_FUNCTIONS = 64
MAX_ARGS = 16
MAX_EXPR_DEPTH = 32
MAX_NODES = 512
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
RESERVED = {"wcall", "emit", "int", "int64_t", "return", "def"}

def name_ok(name):
    return isinstance(name, str) and bool(IDENT.fullmatch(name)) and name not in RESERVED

def i64(value):
    if type(value) is not int or not MIN_I64 <= value <= MAX_I64:
        raise WLangError("expected signed 64-bit integer (or arithmetic overflow)")
    return value

@dataclass(frozen=True)
class Function:
    params: tuple
    expr: tuple

@dataclass(frozen=True)
class Module:
    functions: dict
    exports: frozenset
    imports: frozenset
    capabilities: frozenset

def validate_functions(functions):
    if not 1 <= len(functions) <= MAX_FUNCTIONS:
        raise WLangError("invalid function count")
    for name, fn in functions.items():
        if not name_ok(name) or len(fn.params) > MAX_ARGS or len(set(fn.params)) != len(fn.params) or not all(map(name_ok, fn.params)):
            raise WLangError("invalid function name or parameter declaration")
        budget = [MAX_NODES]
        def check(expr, depth=0):
            budget[0] -= 1
            if depth > MAX_EXPR_DEPTH or budget[0] < 0:
                raise WLangError("expression too complex")
            tag = expr[0]
            if tag == "int":
                i64(expr[1])
            elif tag == "var":
                if expr[1] not in fn.params:
                    raise WLangError("unknown variable: " + expr[1])
            elif tag == "neg":
                check(expr[1], depth+1)
            elif tag == "bin":
                check(expr[2], depth+1)
                check(expr[3], depth+1)
            elif tag == "call":
                if expr[1] not in functions or len(expr[2]) != len(functions[expr[1]].params):
                    raise WLangError("invalid local call: " + expr[1])
                for a in expr[2]: check(a, depth+1)
            elif tag == "cross":
                if not name_ok(expr[1]) or not name_ok(expr[2]) or len(expr[3]) > MAX_ARGS:
                    raise WLangError("invalid cross-module call")
                for a in expr[3]: check(a, depth+1)
            elif tag == "emit":
                check(expr[1], depth+1)
            else:
                raise WLangError("invalid expression")
        check(fn.expr)
    return functions

def quot(a, b):
    if b == 0:
        raise WLangError("division by zero")
    return i64((abs(a) // abs(b)) * (-1 if (a < 0) != (b < 0) else 1))

def arithmetic(op, a, b):
    if op == "+": return i64(a+b)
    if op == "-": return i64(a-b)
    if op == "*": return i64(a*b)
    if op == "/": return quot(a,b)
    if op == "//":
        if not b: raise WLangError("division by zero")
        return i64(a//b)
    if op == "c%": return i64(a-quot(a,b)*b)
    if op == "%":
        if not b: raise WLangError("division by zero")
        return i64(a%b)
    raise WLangError("unsupported operator")

class Runtime:
    def __init__(self, modules, fuel=10000, depth=32, output=None):
        if type(fuel) is not int or not 1 <= fuel <= 1000000 or type(depth) is not int or not 1 <= depth <= 32:
            raise WLangError("invalid resource limits")
        self.modules = modules
        self.fuel_limit = fuel
        self.depth_limit = depth
        self.output = output or (lambda _: None)

    def invoke(self, module, function, args=()):
        return _Invocation(self)._call(module, function, tuple(args), 0, public=True)

class _Invocation:
    def __init__(self, runtime):
        self.r = runtime
        self.fuel = runtime.fuel_limit

    def tick(self):
        self.fuel -= 1
        if self.fuel < 0:
            raise WLangError("instruction budget exhausted")

    def _call(self, module, func, args, depth, public=False):
        self.tick()
        if depth >= self.r.depth_limit:
            raise WLangError("call depth exceeded")
        m = self.r.modules.get(module)
        if m is None or func not in m.functions or (public and func not in m.exports):
            raise WLangError(f"unknown or non-exported function: {module}.{func}")
        fn = m.functions[func]
        if len(args) != len(fn.params): raise WLangError("argument count mismatch")
        env = dict(zip(fn.params, map(i64,args)))
        return i64(self._eval(module, fn.expr, env, depth))

    def _eval(self, module, expr, env, depth):
        self.tick()
        tag = expr[0]
        if tag == "int": return i64(expr[1])
        if tag == "var": return env[expr[1]]
        if tag == "neg": return i64(-self._eval(module,expr[1],env,depth))
        if tag == "bin":
            return arithmetic(expr[1], self._eval(module,expr[2],env,depth), self._eval(module,expr[3],env,depth))
        if tag == "call":
            return self._call(module,expr[1],tuple(self._eval(module,a,env,depth) for a in expr[2]),depth+1)
        if tag == "cross":
            target, func, args = expr[1:]
            if target not in self.r.modules[module].imports:
                raise WLangError(f"module {module} has no import permission for {target}")
            return self._call(target,func,tuple(self._eval(module,a,env,depth) for a in args),depth+1,public=True)
        if tag == "emit":
            if "console" not in self.r.modules[module].capabilities:
                raise WLangError("console capability denied")
            value = self._eval(module,expr[1],env,depth)
            self.r.output(value)
            return value
        raise WLangError("invalid expression")
