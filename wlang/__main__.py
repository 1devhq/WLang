import argparse
import sys
from . import __version__
from .core import WLangError
from .project import load_project

def main(argv=None):
    p=argparse.ArgumentParser(prog="wlang",description="Experimental WC/WPY reference runtime")
    p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="command",required=True)
    for command in ("check","run"):
        s=sub.add_parser(command)
        s.add_argument("manifest")
        if command=="run":
            s.add_argument("--fuel",type=int,default=10000)
            s.add_argument("--arg",type=int,action="append",default=[])
    options=p.parse_args(argv)
    try:
        rt,entry=load_project(options.manifest,fuel=getattr(options,"fuel",10000),output=lambda value: print(f"[guest] {value}"))
        if options.command=="check":
            print(f"OK: {len(rt.modules)} modules, entry {'.'.join(entry)}")
        else:
            print(rt.invoke(*entry,args=options.arg))
        return 0
    except WLangError as exc:
        print(f"wlang: {exc}",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
