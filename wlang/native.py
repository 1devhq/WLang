"""Trusted-local toolchain adapters; deliberately NOT an untrusted-code sandbox."""
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from .core import WLangError, i64
from .project import read_limited, unique_object

MAX_OUTPUT = 1024 * 1024
MAX_STAGES = 32
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
INTEGER = re.compile(rb"-?(?:0|[1-9][0-9]{0,18})\n?\Z")

@dataclass(frozen=True)
class Backend:
    candidates: tuple
    extension: str
    flags: tuple = ()
    compiled: bool = False

BACKENDS = {
    "WC": Backend(("gcc","clang","cc"), ".c", ("-std=c17","-O2"), True),
    "WCPP": Backend(("g++","clang++","c++"), ".cpp", ("-std=c++20","-O2"), True),
    "WRS": Backend(("rustc",), ".rs", ("--edition=2021","-O"), True),
    "WPY": Backend((sys.executable,), ".py"),
    "WLUA": Backend(("lua5.4","lua5.5","lua","lua5.3"), ".lua"),
}

def tool_for(language):
    if language not in BACKENDS:
        raise WLangError("no native backend for " + str(language))
    backend = BACKENDS[language]
    for candidate in backend.candidates:
        tool = shutil.which(candidate)
        if tool:
            return str(Path(tool).resolve())
    raise WLangError(f"{language} toolchain not installed: {', '.join(backend.candidates)}")

def _kill(proc):
    try:
        if os.name == "posix":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()
    except (ProcessLookupError, PermissionError):
        pass

def _run(argv, *, cwd, data=b"", timeout=30):
    """Bound captured output and elapsed time, not OS permissions."""
    try:
        proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=(os.name=="posix"))
    except OSError as exc:
        raise WLangError(f"cannot start tool: {exc}") from exc
    buffers = [bytearray(), bytearray()]
    overflow = threading.Event()
    lock = threading.Lock()
    def read(stream, buffer):
        try:
            while True:
                block=stream.read(8192)
                if not block: break
                with lock:
                    room=MAX_OUTPUT-sum(map(len,buffers))
                    if len(block)>room:
                        buffer.extend(block[:max(0,room)])
                        overflow.set()
                        _kill(proc)
                        break
                    buffer.extend(block)
        except OSError:
            pass
    def write():
        try:
            proc.stdin.write(data)
            proc.stdin.close()
        except (BrokenPipeError, OSError):
            pass
    threads=[threading.Thread(target=read,args=(proc.stdout,buffers[0]),daemon=True),
             threading.Thread(target=read,args=(proc.stderr,buffers[1]),daemon=True),
             threading.Thread(target=write,daemon=True)]
    for t in threads: t.start()
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        _kill(proc)
        proc.wait()
        raise WLangError(f"tool timed out after {timeout} seconds") from exc
    finally:
        # Clean up descendants that retain pipes; trusted mode is not a containment boundary.
        if os.name=="posix": _kill(proc)
        for t in threads: t.join(timeout=1)
        for pipe in (proc.stdin,proc.stdout,proc.stderr):
            if not pipe.closed: pipe.close()
    if overflow.is_set():
        raise WLangError("tool output limit exceeded")
    if proc.returncode!=0:
        error=bytes(buffers[1] or buffers[0]).decode("utf-8",errors="replace")
        raise WLangError(f"tool exited with {proc.returncode}: {error[-3000:].strip()}")
    return bytes(buffers[0]),bytes(buffers[1])

def source_path(root, source, language):
    if not isinstance(source,str) or not source or "\0" in source:
        raise WLangError("invalid source path")
    p=Path(source)
    if p.is_absolute() or ".." in p.parts:
        raise WLangError("manifest source must be relative to its directory")
    try: absolute=(root/p).resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as exc: raise WLangError("source missing") from exc
    if not absolute.is_relative_to(root) or not absolute.is_file():
        raise WLangError("source escapes project or is not a file")
    return absolute

def prepare(language, source, build, *, timeout):
    """Return a command for the original source using an existing toolchain."""
    backend=BACKENDS.get(language)
    if backend is None: raise WLangError("unsupported native backend")
    tool=tool_for(language)
    source=Path(source).resolve()
    if not source.is_file(): raise WLangError("source file does not exist")
    if backend.compiled:
        artifact=build / ("module.exe" if os.name=="nt" else "module")
        if language=="WRS":
            cmd=[tool,*backend.flags,"--crate-name","wlang_module",str(source),"-o",str(artifact)]
        else:
            # -x is needed for WLang extensions such as .wc and .wcpp.
            cmd=[tool,*backend.flags,"-x","c" if language=="WC" else "c++",str(source),"-o",str(artifact)]
        _run(cmd,cwd=source.parent,timeout=timeout)
        return [str(artifact)]
    return [tool,str(source)]

def native_run(language, source, *, args=(), stdin=b"", trusted=False, timeout=30):
    if trusted is not True:
        raise WLangError("native execution requires explicit --trusted-local; never run untrusted web code")
    if type(timeout) is not int or not 1<=timeout<=120:
        raise WLangError("timeout must be 1–120 seconds")
    if not isinstance(stdin,bytes) or len(stdin)>65536:
        raise WLangError("stdin exceeds 64 KiB")
    if len(args)>64 or any(not isinstance(x,str) or len(x)>4096 or "\0" in x for x in args):
        raise WLangError("invalid program arguments")
    try: path=Path(source).resolve(strict=True)
    except (OSError,RuntimeError,ValueError) as exc: raise WLangError("native source missing") from exc
    with tempfile.TemporaryDirectory(prefix="wlang-native-") as tmp:
        command=prepare(language,path,Path(tmp),timeout=timeout)
        return _run([*command,*args],cwd=path.parent,data=stdin,timeout=timeout)

def native_flow(manifest, value, *, trusted=False, timeout=30):
    """Process-level i64 interoperability between full-language programs."""
    if trusted is not True:
        raise WLangError("native flow requires explicit --trusted-local")
    value=i64(value)
    path=Path(manifest).resolve()
    try: config=json.loads(read_limited(path,65536),object_pairs_hook=unique_object)
    except (ValueError,RecursionError) as exc: raise WLangError("invalid native flow manifest") from exc
    if not isinstance(config,dict) or set(config)!={"abi","stages"} or config["abi"]!="wlang/native-flow/0.1":
        raise WLangError("expected wlang/native-flow/0.1 manifest")
    stages=config["stages"]
    if not isinstance(stages,list) or not 1<=len(stages)<=MAX_STAGES:
        raise WLangError("invalid stage count")
    validated=[]
    names=set()
    # Validate the entire manifest before starting any guest process.
    for stage in stages:
        if not isinstance(stage,dict) or set(stage)!={"name","language","source"}:
            raise WLangError("invalid flow stage")
        name,lang=stage["name"],stage["language"]
        if not isinstance(name,str) or not NAME.fullmatch(name) or name in names:
            raise WLangError("invalid or duplicate stage name")
        if not isinstance(lang,str) or lang not in BACKENDS:
            raise WLangError("unsupported native flow language")
        names.add(name)
        validated.append((name,lang,source_path(path.parent,stage["source"],lang)))
    for name,lang,source in validated:
        try:
            output,_=native_run(lang,source,stdin=f"{value}\n".encode("ascii"),trusted=True,timeout=timeout)
            if not INTEGER.fullmatch(output):
                raise WLangError("expected exactly one i64 line on stdout")
            value=i64(int(output))
        except WLangError as exc:
            raise WLangError(f"stage {name} ({lang}): {exc}") from exc
    return value

def native_status():
    result={}
    for lang in BACKENDS:
        try: result[lang]=tool_for(lang)
        except WLangError: result[lang]=None
    return result
