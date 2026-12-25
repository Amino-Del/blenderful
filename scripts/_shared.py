"""Shared by the helper scripts. Exit codes: 0 done, 1 unexpected error, 2 bad input, 3 tool missing,
4 unreadable file, 5 incomplete, 6 busy or already running."""
import json, os, sys, tempfile, traceback

IN_BLENDER = not sys.argv[0].lower().endswith(".py")

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")      # Windows pipes are not UTF-8 by default
    except (AttributeError, ValueError): pass


def arguments():
    """The script's own arguments, with plain Python or through `blender --python script.py -- ...`."""
    if not IN_BLENDER: return sys.argv[1:]
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def finish(code, **data):
    """Print one JSON line and leave with the exit code."""
    print(json.dumps({"ok": code == 0, "exit": code, **data}, ensure_ascii=False), flush=True)
    sys.stderr.flush()
    if IN_BLENDER: os._exit(code)          # Blender can otherwise report success after a failed script
    sys.exit(code)


def guard(main):
    try: main()
    except SystemExit as e:
        if e.code not in (0, None) and not isinstance(e.code, int): finish(2, problem=str(e.code))
        if IN_BLENDER: os._exit(e.code or 0)
        raise
    except Exception as e:
        traceback.print_exc()
        finish(1, problem="%s: %s" % (type(e).__name__, e))


def write_json(path, data):
    """Write completely, then swap in, so a crash never leaves half a file."""
    folder = os.path.dirname(os.path.abspath(path)); os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".partial")
    with os.fdopen(fd, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def read_json(path):
    try:
        with open(path, encoding="utf-8-sig") as f: return json.load(f)
    except FileNotFoundError: finish(2, problem="no such file: " + path)
    except (OSError, ValueError) as e: finish(4, problem="can't read %s: %s" % (path, e))
