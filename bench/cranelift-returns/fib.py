#!/usr/bin/env python3
"""Interleaved `perf stat` of fib(42) across the engine variants.

usage: fib.py ENGINES_DIR ROUNDS
ENGINES_DIR/<variant>/wasmtime for each variant in VARIANTS.
"""
import json, os, statistics, subprocess, sys

VARIANTS = ["main", "dup", "epi", "both"]
FLAGS = ["-W", "exceptions=y"]
HERE = os.path.dirname(os.path.abspath(__file__))
engines, rounds = sys.argv[1], int(sys.argv[2])

for v in VARIANTS:
    subprocess.run([f"{engines}/{v}/wasmtime", "compile", *FLAGS, f"{HERE}/fib.wat",
                    "-o", f"{engines}/{v}/fib.cwasm"], check=True)

def perf_stat(v):
    out = subprocess.run(
        ["perf", "stat", "-x", ",", "-e", "cycles:u,instructions:u",
         f"{engines}/{v}/wasmtime", "run", "--allow-precompiled", *FLAGS, f"{engines}/{v}/fib.cwasm"],
        capture_output=True, text=True, check=True).stderr
    vals = {}
    for line in out.splitlines():
        f = line.split(",")
        if len(f) > 2 and f[0].isdigit():
            vals[f[2].split(":")[0]] = int(f[0])
    return vals["cycles"], vals["instructions"]

data = {v: {"cycles": [], "instructions": []} for v in VARIANTS}
for r in range(rounds):
    order = VARIANTS[r % 4:] + VARIANTS[:r % 4]
    load = os.getloadavg()[0]
    cols = []
    for v in order:
        c, i = perf_stat(v)
        data[v]["cycles"].append(c)
        data[v]["instructions"].append(i)
        cols.append(f"{v}={c/1e9:.3f}G")
    print(f"round {r+1:2d} load1={load:.2f} " + " ".join(cols), flush=True)

json.dump(data, open(f"{engines}/fib.json", "w"))
base_c = statistics.median(data["main"]["cycles"])
base_i = statistics.median(data["main"]["instructions"])
lines = ["| variant | cycles (median) | vs main | instructions (median) | vs main |",
         "|---|---:|---:|---:|---:|"]
for v in VARIANTS:
    c = statistics.median(data[v]["cycles"])
    i = statistics.median(data[v]["instructions"])
    lines.append(f"| {v} | {c/1e9:.3f} G | {100*(c/base_c-1):+.1f}% | {i/1e9:.3f} G | {100*(i/base_i-1):+.1f}% |")
print("\n".join(lines))
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        f.write(f"### fib(42), {rounds} interleaved rounds\n\n" + "\n".join(lines) + "\n\n")
