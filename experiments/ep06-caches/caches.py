"""See the CPU's caches as steps in a graph: time per memory access against the size of the data.

Runs chase.c pinned to one performance core and one efficiency core, three ways each:
  random order, sequential order, and random order with huge pages (to separate address-translation cost from cache cost).
Also records the cache sizes the kernel reports for those two cores.
python3 caches.py -> results.json      (about 8 minutes; run on mains power with the machine idle)
"""
import json, os, pathlib, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent
subprocess.run(["gcc", "-O2", "-o", str(HERE / "chase"), str(HERE / "chase.c")], check=True)
def rd(p):
    try: return pathlib.Path(p).read_text().strip()
    except OSError: return None
def first(path): return int(rd(path).split(",")[0].split("-")[0])
CPUS = {"P": first("/sys/devices/cpu_core/cpus"), "E": first("/sys/devices/cpu_atom/cpus")}
def caches(c):
    out = []
    for i in range(4):
        d = f"/sys/devices/system/cpu/cpu{c}/cache/index{i}"
        if rd(d + "/type") == "Instruction": continue
        out.append({"level": int(rd(d + "/level")), "kb": int(rd(d + "/size").rstrip("K")), "shared": rd(d + "/shared_cpu_list")})
    return out
res = {"env": {"kernel": os.uname().release, "thp": rd("/sys/kernel/mm/transparent_hugepage/enabled"), "loadavg_start": os.getloadavg()[0],
               "started": time.strftime("%Y-%m-%d %H:%M:%S"), "governor": rd("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor")},
       "cpus": CPUS, "caches": {k: caches(c) for k, c in CPUS.items()}, "runs": {}}
for k, c in CPUS.items():
    for mode, args in (("random", ["random"]), ("seq", ["seq"]), ("random_huge", ["random", "huge"])):
        out = subprocess.run(["taskset", "-c", str(c), str(HERE / "chase")] + args, capture_output=True, text=True, check=True).stdout
        res["runs"][f"{k}_{mode}"] = [[int(a), float(b)] for a, b in (l.split() for l in out.splitlines())]
        print(k, mode, res["runs"][f"{k}_{mode}"][0], res["runs"][f"{k}_{mode}"][-1], flush=True)
res["env"]["loadavg_end"] = os.getloadavg()[0]
(HERE / "results.json").write_text(json.dumps(res, indent=1))
