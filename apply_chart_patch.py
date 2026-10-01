"""Patches frontend/index.html in place: candles pinned to the right edge,
40 candles on screen, wider bodies. Safe to run more than once.

Usage (from the rng_platform folder):   python apply_chart_patch.py
Or with an explicit path:               python apply_chart_patch.py path\\to\\index.html
"""
import re, shutil, sys
from pathlib import Path

here = Path(__file__).resolve().parent
candidates = [Path(sys.argv[1])] if len(sys.argv) > 1 else [
    here / "frontend" / "index.html", Path.cwd() / "frontend" / "index.html",
    here / "index.html", Path.cwd() / "index.html"]
path = next((c for c in candidates if c.is_file()), None)
if not path:
    sys.exit("Could not find index.html. Pass its path as an argument.")

src = path.read_text(encoding="utf-8")
out = src
edits = [
    (r"const N=candle\?\d+:200",                               "const N=candle?40:200"),
    (r"const cx=L\+slot\*\((?:N-arr\.length\+)?i\+\.5\)",     "const cx=L+slot*(N-arr.length+i+.5)"),
    (r"L\+slot\*\((?:N-arr\.length\+)?i\+\.5\),Y\(v\)",       "L+slot*(N-arr.length+i+.5),Y(v)"),
    (r"x\.fillRect\(cx-slot\*[\d.]+,top,slot\*[\d.]+,bh\)",   "x.fillRect(cx-slot*.4,top,slot*.8,bh)"),
]
for pattern, new in edits:
    out, n = re.subn(pattern, new, out)
    print(f"{'ok  ' if n else 'MISS'} {pattern}")

if out == src:
    print("Nothing to change (already up to date, or patterns not found).")
else:
    shutil.copy(path, path.with_suffix(".html.bak"))
    path.write_text(out, encoding="utf-8")
    print(f"Patched {path}\nBackup saved as {path.with_suffix('.html.bak').name}")
if out.count("N-arr.length") != 3:
    print("Warning: expected 3 right-pinned positions, found", out.count("N-arr.length"))
