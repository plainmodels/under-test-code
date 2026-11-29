"""Performance cores versus efficiency cores on a hybrid Intel CPU, measured.

1. The same fixed work pinned to every logical CPU in turn (3 runs each).
2. Two copies at once: on the two hyper-threads of one P-core, on two different P-cores, on two E-cores.
3. Where the scheduler puts one unpinned job: the CPU is sampled every 10 ms for 20 runs.
4. Throughput as 1..12 unpinned copies run together.
Run on mains power with the machine otherwise idle: python3 cores.py -> results.json
"""
import collections, json, os, pathlib, statistics, subprocess, time

HERE = pathlib.Path(__file__).resolve().parent
subprocess.run(["gcc", "-O2", "-o", str(HERE / "work"), str(HERE / "work.c")], check=True)
WORK, N = str(HERE / "work"), "600000000"

def cpulist(path):
    out = []
    for part in pathlib.Path(path).read_text().strip().split(","):
        a, _, b = part.partition("-"); out += list(range(int(a), int(b or a) + 1))
    return out

P = cpulist("/sys/devices/cpu_core/cpus"); E = cpulist("/sys/devices/cpu_atom/cpus")
sib = {c: cpulist(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list") for c in P}
kind = {**{c: "P" for c in P}, **{c: "E" for c in E}}
def read(p):
    try: return pathlib.Path(p).read_text().strip()
    except OSError: return None
env = {"governor": read("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
       "epp": read("/sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference"),
       "ac_online": read("/sys/class/power_supply/ACAD/online") or read("/sys/class/power_supply/AC/online") or read("/sys/class/power_supply/ADP1/online"),
       "max_mhz": {str(c): int(read(f"/sys/devices/system/cpu/cpu{c}/cpufreq/cpuinfo_max_freq") or 0) // 1000 for c in sorted(kind)},
       "loadavg_start": os.getloadavg()[0]}

def one(cpu=None):
    cmd = (["taskset", "-c", str(cpu)] if cpu is not None else []) + [WORK, N]
    return float(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split()[0])

res = {"env": env, "P": P, "E": E, "siblings": {str(k): v for k, v in sib.items()}}
res["pinned"] = {str(c): sorted(one(c) for _ in range(3)) for c in sorted(kind)}
pm = statistics.median(min(res["pinned"][str(c)]) for c in P); em = statistics.median(min(res["pinned"][str(c)]) for c in E)
res["pinned_summary"] = {"P_best_s": round(pm, 3), "E_best_s": round(em, 3), "E_over_P": round(em / pm, 2)}

def pair(a, b):
    ps = [subprocess.Popen(["taskset", "-c", str(c), WORK, N], stdout=subprocess.PIPE, text=True) for c in (a, b)]
    return [float(p.communicate()[0].split()[0]) for p in ps]
p0 = P[0]; s0 = [c for c in sib[p0] if c != p0][0]; p1 = [c for c in P if c not in sib[p0]][0]
res["pairs"] = {"same_P_core_two_threads": [pair(p0, s0) for _ in range(3)], "two_P_cores": [pair(p0, p1) for _ in range(3)],
                "two_E_cores": [pair(E[0], E[1]) for _ in range(3)], "cpus": {"p0": p0, "sibling": s0, "p1": p1, "e": E[:2]}}

seen = collections.Counter(); runs = []
for _ in range(20):
    p = subprocess.Popen([WORK, N], stdout=subprocess.PIPE, text=True); here = collections.Counter()
    while p.poll() is None:
        try: here[kind[int(pathlib.Path(f"/proc/{p.pid}/stat").read_text().rsplit(")", 1)[1].split()[36])]] += 1
        except (OSError, IndexError, KeyError): pass
        time.sleep(0.01)
    runs.append({"s": float(p.communicate()[0].split()[0]), **here}); seen.update(here)
res["unpinned"] = {"samples_on_P": seen["P"], "samples_on_E": seen["E"], "share_on_P": round(seen["P"] / max(1, sum(seen.values())), 3),
                   "median_s": round(statistics.median(r["s"] for r in runs), 3), "runs": runs}

scale = {}
for k in range(1, 13):
    t0 = time.perf_counter(); ps = [subprocess.Popen([WORK, N], stdout=subprocess.PIPE, text=True) for _ in range(k)]
    times = [float(p.communicate()[0].split()[0]) for p in ps]; wall = time.perf_counter() - t0
    scale[str(k)] = {"wall_s": round(wall, 3), "jobs_per_s": round(k / wall, 3), "slowest_s": round(max(times), 3), "fastest_s": round(min(times), 3)}
res["scaling"] = scale; res["env"]["loadavg_end"] = os.getloadavg()[0]
(HERE / "results.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: res[k] for k in ("env", "pinned_summary", "pairs")}, indent=1)); print("unpinned", {k: res["unpinned"][k] for k in ("share_on_P", "median_s")})
print("scaling jobs/s:", {k: v["jobs_per_s"] for k, v in scale.items()})
