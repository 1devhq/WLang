"""Read a host-trusted manifest and link a fixed set of guest modules."""
import json
from pathlib import Path
from .core import Module, Runtime, WLangError, name_ok, MAX_SOURCE
from .frontends import parse_source

def read_limited(path, limit):
    try:
        with path.open("rb") as f: data=f.read(limit+1)
        if len(data)>limit: raise WLangError(f"file exceeds size limit: {path.name}")
        return data.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise WLangError(f"cannot read {path.name}") from exc

def unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise WLangError(f"duplicate JSON key: {k}")
        result[k]=v
    return result

def names(values, label):
    if not isinstance(values,list) or not all(map(name_ok,values)) or len(values)!=len(set(values)):
        raise WLangError("invalid "+label)
    return frozenset(values)

def load_project(manifest, *, fuel=10000, depth=32, output=None):
    manifest=Path(manifest).resolve()
    root=manifest.parent
    try:
        data=json.loads(read_limited(manifest,65536),object_pairs_hook=unique_object)
    except (ValueError,RecursionError) as exc:
        raise WLangError("invalid project JSON") from exc
    if not isinstance(data,dict) or set(data)!={"abi","modules","entry"} or data["abi"]!="wlang/0.1":
        raise WLangError("expected ABI wlang/0.1 manifest")
    configs=data["modules"]
    if not isinstance(configs,dict) or not 1<=len(configs)<=32:
        raise WLangError("invalid module count")
    modules={}
    for name,c in configs.items():
        if not name_ok(name) or not isinstance(c,dict) or set(c)!={"language","source","exports","imports","capabilities"}:
            raise WLangError("invalid module declaration")
        if c["language"] not in ("WC","WPY") or not isinstance(c["source"],str):
            raise WLangError("invalid module source or language")
        p=Path(c["source"])
        if p.is_absolute() or ".." in p.parts:
            raise WLangError("source must be relative to project")
        try: p=(root/p).resolve(strict=True)
        except (OSError,RuntimeError,ValueError) as exc: raise WLangError("invalid source path") from exc
        if not p.is_relative_to(root) or not p.is_file():
            raise WLangError("source path escapes project or is not a regular file")
        funcs=parse_source(c["language"],read_limited(p,MAX_SOURCE))
        exports=names(c["exports"],"exports")
        imports=names(c["imports"],"imports")
        caps=names(c["capabilities"],"capabilities")
        if not exports<=funcs.keys() or not imports<=configs.keys() or not caps<={"console"}:
            raise WLangError("invalid exports, imports or capabilities")
        modules[name]=Module(funcs,exports,imports,caps)
    # Statically link all cross-module calls and reject undeclared capabilities,
    # even in functions not reached by the entry point.
    def link(module, expr):
        tag=expr[0]
        if tag=="cross":
            target,fn,args=expr[1:]
            if target not in module.imports:
                raise WLangError("cross-module import denied: "+target)
            m=modules[target]
            if fn not in m.exports or len(args)!=len(m.functions[fn].params):
                raise WLangError("cross-module export or signature mismatch")
            for a in args: link(module,a)
        elif tag=="call":
            for a in expr[2]: link(module,a)
        elif tag=="bin":
            link(module,expr[2]); link(module,expr[3])
        elif tag in ("emit","neg"):
            if tag=="emit" and "console" not in module.capabilities:
                raise WLangError("console capability denied")
            link(module,expr[1])
    for module in modules.values():
        for fn in module.functions.values(): link(module,fn.expr)
    entry=data["entry"]
    if not isinstance(entry,list) or len(entry)!=2 or not all(map(name_ok,entry)):
        raise WLangError("invalid entry point")
    if entry[0] not in modules or entry[1] not in modules[entry[0]].exports:
        raise WLangError("entry must reference an exported function")
    return Runtime(modules,fuel=fuel,depth=depth,output=output),tuple(entry)
