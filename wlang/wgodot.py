"""Optional, host-invoked Godot 4 bridge. Never executes guest-owned scripts."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from .core import WLangError, i64

# Keep the script fixed and separate from data passed through the protocol.
_PROJECT = """config_version=5
[application]
config/name="WLang WGODOT smoke"
[rendering]
renderer/rendering_method="gl_compatibility"
"""
_SCRIPT = '''extends SceneTree

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() != 1 or not args[0].is_valid_int():
        quit(2)
        return
    var value: int = args[0].to_int()
    var node := Node.new()
    node.name = "WLangBridge"
    node.set_meta("wlang_value", value)
    root.add_child(node)
    print("WLANG_GODOT_V1:" + str(node.get_meta("wlang_value")))
    node.free()
    quit(0)
'''
_MARKER = "WLANG_GODOT_V1:"

def find_engine(executable=None):
    # Only host CLI options/environment and PATH may select an executable.
    chosen = executable or os.environ.get("GODOT4")
    path = shutil.which(chosen) if chosen else (shutil.which("godot4") or shutil.which("godot"))
    if not path:
        raise WLangError("Godot 4 not found; install the upstream engine or set GODOT4")
    return str(Path(path).resolve())

def _execute(argv, timeout):
    try:
        result = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True,
                                text=True, encoding="utf-8", errors="replace",
                                timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise WLangError(f"Godot host process failed: {error}") from error
    if result.returncode != 0:
        detail = (result.stderr or result.stdout)[-500:].strip()
        raise WLangError(f"Godot exited with status {result.returncode}: {detail}")
    return result.stdout

def engine_version(executable):
    version = _execute([executable, "--version"], 10).strip()
    if not re.match(r"^4\.\d+(?:\.\d+)?(?:[.\s-]|$)", version):
        raise WLangError("WGODOT requires Godot 4; found " + version[:150])
    return version

def roundtrip(value, executable=None):
    """Pass a checked ABI integer to a real Godot node and read it back."""
    value = i64(value)
    engine = find_engine(executable)
    engine_version(engine)
    with tempfile.TemporaryDirectory(prefix="wlang-godot-") as directory:
        project = Path(directory)
        (project / "project.godot").write_text(_PROJECT, encoding="utf-8")
        (project / "bridge.gd").write_text(_SCRIPT, encoding="utf-8")
        output = _execute([engine, "--headless", "--path", str(project),
                           "--script", "res://bridge.gd", "--", str(value)], 30)
    responses = [line[len(_MARKER):] for line in output.splitlines() if line.startswith(_MARKER)]
    if len(responses) != 1 or not re.fullmatch(r"-?(0|[1-9][0-9]{0,18})", responses[0]):
        raise WLangError("invalid WGODOT response")
    result = i64(int(responses[0]))
    if result != value:
        raise WLangError("WGODOT value round-trip mismatch")
    return result
