import argparse
import sys
from . import __version__
from .core import WLangError
from .project import load_project
from .wgodot import roundtrip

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
    options=p.parse_args(argv)
    try:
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
