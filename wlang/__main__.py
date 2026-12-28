import argparse
import sys
from . import __version__
from .core import WLangError
from .project import load_project
from .wgodot import roundtrip
from .native import BACKENDS, native_run, native_flow, native_status
from .web import serve

def main(argv=None):
    p=argparse.ArgumentParser(prog="wlang",description="Experimental WC/WPY reference runtime")
    p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="command",required=True)
    for command in ("check","run","godot-demo"):
        s=sub.add_parser(command)
        s.add_argument("manifest")
        if command in ("run","godot-demo"):
            s.add_argument("--fuel",type=int,default=10000)
            s.add_argument("--arg",type=int,action="append",default=[])
        if command=="godot-demo":
            s.add_argument("--engine",help="path to a trusted Godot 4 executable")
    n=sub.add_parser("native-run",help="run trusted local source using a real language toolchain")
    n.add_argument("language",choices=BACKENDS)
    n.add_argument("source")
    n.add_argument("--trusted-local",action="store_true")
    n.add_argument("--timeout",type=int,default=30)
    n.add_argument("--arg",action="append",default=[])
    n.add_argument("--stdin",default="")
    f=sub.add_parser("native-flow",help="run a trusted multi-language i64 pipeline")
    f.add_argument("manifest")
    f.add_argument("--input",type=int,required=True)
    f.add_argument("--trusted-local",action="store_true")
    f.add_argument("--timeout",type=int,default=30)
    sub.add_parser("native-status",help="list available native toolchains")
    w=sub.add_parser("serve",help="serve a trusted WPY-generated HTML page on loopback")
    w.add_argument("source")
    w.add_argument("--port",type=int,default=8000)
    w.add_argument("--trusted-local",action="store_true")
    options=p.parse_args(argv)
    try:
        if options.command=="serve":
            serve(options.source,options.port,trusted=options.trusted_local)
            return 0
        if options.command=="native-status":
            for lang,path in native_status().items(): print(f"{lang}: {path or 'not installed'}")
            return 0
        if options.command=="native-run":
            output,errors=native_run(options.language,options.source,args=options.arg,stdin=options.stdin.encode("utf-8"),trusted=options.trusted_local,timeout=options.timeout)
            sys.stdout.buffer.write(output); sys.stderr.buffer.write(errors)
            return 0
        if options.command=="native-flow":
            print(native_flow(options.manifest,options.input,trusted=options.trusted_local,timeout=options.timeout))
            return 0
        rt,entry=load_project(options.manifest,fuel=getattr(options,"fuel",10000),output=lambda value: print(f"[guest] {value}"))
        if options.command=="check":
            print(f"OK: {len(rt.modules)} modules, entry {'.'.join(entry)}")
        else:
            value=rt.invoke(*entry,args=options.arg)
            if options.command=="godot-demo":
                value=roundtrip(value,options.engine)
                print(f"[wgodot] node metadata round-trip: {value}")
            print(value)
        return 0
    except WLangError as exc:
        print(f"wlang: {exc}",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
