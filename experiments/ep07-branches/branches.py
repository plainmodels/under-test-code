"""Does sorted data still run faster? The famous loop at four optimisation levels, on both kinds of core.

1. random against sorted data, gcc -O0 to -O3, on a performance core and an efficiency core
2. at -O0 (where the branch survives): sweep the share of unpredictable elements from 0 to 100%
3. at -O0: a repeating random pattern of period K, K from 2 to 32,768, to see how long a pattern the predictor learns
python3 branches.py -> results.json     (about 3 minutes)
"""
import json, os, pathlib, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent
for o in range(4): subprocess.run(["gcc", f"-O{o}", "-o", str(HERE / f"branch_O{o}"), str(HERE / "branch.c")], check=True)
def first(path): return int(pathlib.Path(path).read_text().strip().split(",")[0].split("-")[0])
CPUS = {"P": first("/sys/devices/cpu_core/cpus"), "E": first("/sys/devices/cpu_atom/cpus")}
def run(cpu, o, *args):
    out = subprocess.run(["taskset", "-c", str(cpu), str(HERE / f"branch_O{o}")] + [str(a) for a in args], capture_output=True, text=True, check=True).stdout.split()
    return float(out[0])
res = {"env": {"kernel": os.uname().release, "gcc": subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0],
               "loadavg_start": os.getloadavg()[0], "started": time.strftime("%Y-%m-%d %H:%M:%S")}, "cpus": CPUS, "levels": {}, "frac": {}, "period": {}}
for k, c in CPUS.items():
    res["levels"][k] = {f"O{o}": {"random": run(c, o, "random"), "sorted": run(c, o, "sorted")} for o in range(4)}
    print(k, res["levels"][k], flush=True)
    res["frac"][k] = [[f / 10, run(c, 0, "frac", f / 10)] for f in range(11)]
    res["period"][k] = [[2 ** e, run(c, 0, "period", 2 ** e)] for e in range(1, 16)]
    print(k, "frac", res["frac"][k]); print(k, "period", res["period"][k], flush=True)
res["env"]["loadavg_end"] = os.getloadavg()[0]
(HERE / "results.json").write_text(json.dumps(res, indent=1))
