"""One command: python3 code/run_all.py <inputs folder> [<out folder>]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stara

if len(sys.argv) < 2:
    sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
inp = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
if not os.path.isdir(inp):
    sys.exit(f"STOP: inputs folder not found: {inp}")
r = stara.run(inp, out)
t3 = r["t3"]
print(f"files stacked: {len(r['files'])}, rows {len(r['raw'])}")
print(t3[t3.row.isin(["stara", "N"])].pivot(index="outcome", columns="row", values="coef").round(3).to_string())
