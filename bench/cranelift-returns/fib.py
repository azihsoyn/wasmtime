#!/usr/bin/env python3
"""Interleaved `perf stat` of fib(42) across the engine variants, plus an
optional callgrind instruction count per variant.

usage: fib.py ENGINES_DIR ROUNDS EVENTS [--callgrind]
ENGINES_DIR/<variant>/wasmtime for each variant in VARIANTS; EVENTS is a
comma-separated perf event list such as `cycles:u,instructions:u`.
"""
import json, os, re, statistics, subprocess, sys

VARIANTS = os.environ.get("VARIANTS", "main dup epi both").split()
FLAGS = ["-W", "exceptions=y"]
HERE = os.path.dirname(os.path.abspath(__file__))
engines, rounds, events = sys.argv[1], int(sys.argv[2]), sys.argv[3]
callgrind = "--callgrind" in sys.argv[4:]
names = [e.split(":")[0] for e in events.split(",")]

def run_cmd(v):
    return [f"{engines}/{v}/wasmtime", "run", "--allow-precompiled", *FLAGS, f"{engines}/{v}/fib.cwasm"]

for v in VARIANTS:
    subprocess.run([f"{engines}/{v}/wasmtime", "compile", *FLAGS, f"{HERE}/fib.wat",
                    "-o", f"{engines}/{v}/fib.cwasm"], check=True)

def perf_stat(v):
    out = subprocess.run(["perf", "stat", "-x", ",", "-e", events, *run_cmd(v)],
                         capture_output=True, text=True, check=True).stderr
    vals = {}
    for line in out.splitlines():
        f = line.split(",")
        if len(f) > 2 and f[2].split(":")[0] in names:
            vals[f[2].split(":")[0]] = float(f[0])
    missing = [n for n in names if n not in vals]
    if missing:
        sys.exit(f"perf did not report {missing}:\n{out}")
    return vals

data = {v: {n: [] for n in names} for v in VARIANTS}
for r in range(rounds):
    k = r % len(VARIANTS)
    order = VARIANTS[k:] + VARIANTS[:k]
    load = os.getloadavg()[0]
    cols = []
    for v in order:
        vals = perf_stat(v)
        for n in names:
            data[v][n].append(vals[n])
        cols.append(f"{v}={vals[names[0]]:.4g}")
    print(f"round {r+1:2d} load1={load:.2f} {names[0]}: " + " ".join(cols), flush=True)

def valgrind(args):
    p = subprocess.run(["valgrind", *args], capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"valgrind {args} failed:\n{p.stderr[-4000:]}")
    return p.stderr

ir = {}
if callgrind:
    for v in VARIANTS:
        # Compile under valgrind too: it hides CPU features (e.g. AVX-512) it
        # can't run, so code compiled for the real host may not load under it.
        vg = f"{engines}/{v}/fib.vg.cwasm"
        valgrind(["--tool=none", f"{engines}/{v}/wasmtime", "compile", *FLAGS, f"{HERE}/fib.wat", "-o", vg])
        err = valgrind(["--tool=callgrind", "--smc-check=all-non-file",
                        f"--callgrind-out-file={engines}/{v}/callgrind.out",
                        f"{engines}/{v}/wasmtime", "run", "--allow-precompiled", *FLAGS, vg])
        ir[v] = int(re.search(r"Collected : (\d+)", err).group(1))
        print(f"callgrind {v}: {ir[v]} instructions", flush=True)

json.dump({"perf": data, "callgrind_ir": ir}, open(f"{engines}/fib.json", "w"))
head = "| variant | " + " | ".join(f"{n} (median) | vs main" for n in names)
if ir:
    head += " | instructions (callgrind) | vs main"
lines = [head + " |", "|---" + "|---:|---:" * (len(names) + bool(ir)) + "|"]
for v in VARIANTS:
    row = f"| {v} |"
    for n in names:
        m, b = statistics.median(data[v][n]), statistics.median(data["main"][n])
        row += f" {m:.6g} | {100*(m/b-1):+.1f}% |"
    if ir:
        row += f" {ir[v]} | {100*(ir[v]/ir['main']-1):+.2f}% |"
    lines.append(row)
print("\n".join(lines))
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        f.write(f"### fib(42), {rounds} interleaved rounds\n\n" + "\n".join(lines) + "\n\n")
