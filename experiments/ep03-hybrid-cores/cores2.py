"""Performance cores versus efficiency cores on a hybrid Intel CPU: three workloads, with clock speed recorded.

For each workload in work2.c (int, mem, vec):
  1. the job pinned to every logical CPU in turn, 3 runs each, with that CPU's clock speed sampled every 20 ms
  2. throughput as 1..12 unpinned copies run together
For the integer job only:
  3. two copies at once (two threads of one P-core / two P-cores / two E-cores), clock speed sampled on both
  4. where the scheduler puts one unpinned job (CPU sampled every 10 ms, 20 runs)
Run on mains power, machine otherwise idle:  python3 cores2.py  ->  results2.json
"""
import collections, json, os, pathlib, statistics, subprocess, threading, time

HERE = pathlib.Path(__file__).resolve().parent
subprocess.run(["gcc", "-O3", "-mavx2", "-mfma", "-o", str(HERE / "work2"), str(HERE / "work2.c")], check=True)
WORK, MODES = str(HERE / "work2"), ["int", "mem", "vec"]

def cpulist(path):
    out = []
    for part in pathlib.Path(path).read_text().strip().split(","):
        a, _, b = part.partition("-"); out += list(range(int(a), int(b or a) + 1))
    return out
def read(p):
    try: return pathlib.Path(p).read_text().strip()
    except OSError: return None

P = cpulist("/sys/devices/cpu_core/cpus"); E = cpulist("/sys/devices/cpu_atom/cpus")
sib = {c: cpulist(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list") for c in P}
kind = {**{c: "P" for c in P}, **{c: "E" for c in E}}
env = {"kernel": os.uname().release, "governor": read("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
       "epp": read("/sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference"),
       "ac_online": read("/sys/class/power_supply/ACAD/online") or read("/sys/class/power_supply/AC/online") or read("/sys/class/power_supply/ADP1/online"),
       "max_mhz": {str(c): int(read(f"/sys/devices/system/cpu/cpu{c}/cpufreq/cpuinfo_max_freq") or 0) // 1000 for c in sorted(kind)},
       "highest_perf": {str(c): read(f"/sys/devices/system/cpu/cpu{c}/acpi_cppc/highest_perf") for c in (P[0], E[0])},
       "loadavg_start": os.getloadavg()[0], "started": time.strftime("%Y-%m-%d %H:%M:%S")}

class Freq:
    """Sample scaling_cur_freq (kHz) of some CPUs every 20 ms while a block runs; report the median in MHz."""
    def __init__(self, cpus): self.cpus, self.s, self.stop = cpus, {c: [] for c in cpus}, False
    def __enter__(self):
        def loop():
            while not self.stop:
                for c in self.cpus:
                    v = read(f"/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq")
                    if v: self.s[c].append(int(v) // 1000)
                time.sleep(0.02)
        self.t = threading.Thread(target=loop, daemon=True); self.t.start(); return self
    def __exit__(self, *a): self.stop = True; self.t.join()
    def mhz(self, c): return int(statistics.median(self.s[c][2:] or self.s[c] or [0]))   # drop the ramp-up samples

def run(mode, cpu=None):
    cmd = (["taskset", "-c", str(cpu)] if cpu is not None else []) + [WORK, mode]
    return float(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split()[0])

res = {"env": env, "P": P, "E": E, "siblings": {str(k): v for k, v in sib.items()}, "pinned": {}, "summary": {}, "scaling": {}}
for m in MODES:
    rows = {}
    for c in sorted(kind):
        runs = []
        for _ in range(3):
            with Freq([c]) as f: s = run(m, c)
            runs.append({"s": round(s, 4), "mhz": f.mhz(c)})
        rows[str(c)] = sorted(runs, key=lambda r: r["s"])
    res["pinned"][m] = rows
    best = lambda cs: [rows[str(c)][0] for c in cs]
    ps, es = statistics.median(r["s"] for r in best(P)), statistics.median(r["s"] for r in best(E))
    pf, ef = statistics.median(r["mhz"] for r in best(P)), statistics.median(r["mhz"] for r in best(E))
    res["summary"][m] = {"P_s": round(ps, 3), "E_s": round(es, 3), "E_over_P_time": round(es / ps, 2), "P_mhz": int(pf), "E_mhz": int(ef),
                         "P_over_E_clock": round(pf / ef, 2), "work_per_tick_P_over_E": round((es / ps) / (pf / ef), 2)}
    print(m, res["summary"][m], flush=True)

def together(cpus, mode="int"):
    with Freq(cpus) as f:
        ps = [subprocess.Popen(["taskset", "-c", str(c), WORK, mode], stdout=subprocess.PIPE, text=True) for c in cpus]
        times = [float(p.communicate()[0].split()[0]) for p in ps]
    return {"s": [round(t, 4) for t in times], "mhz": [f.mhz(c) for c in cpus]}
p0 = P[0]; s0 = [c for c in sib[p0] if c != p0][0]; p1 = [c for c in P if c not in sib[p0]][0]
res["pairs"] = {"alone_on_P": [together([p0]) for _ in range(3)], "same_P_core_two_threads": [together([p0, s0]) for _ in range(3)],
                "two_P_cores": [together([p0, p1]) for _ in range(3)], "two_E_cores": [together(E[:2]) for _ in range(3)],
                "cpus": {"p0": p0, "sibling": s0, "p1": p1, "e": E[:2]}}
print("pairs", {k: v[0] for k, v in res["pairs"].items() if k != "cpus"}, flush=True)

seen = collections.Counter(); runs = []
for _ in range(20):
    p = subprocess.Popen([WORK, "int"], stdout=subprocess.PIPE, text=True); here = collections.Counter()
    while p.poll() is None:
        try: here[kind[int(pathlib.Path(f"/proc/{p.pid}/stat").read_text().rsplit(")", 1)[1].split()[36])]] += 1
        except (OSError, IndexError, KeyError): pass
        time.sleep(0.01)
    runs.append({"s": float(p.communicate()[0].split()[0]), **here}); seen.update(here)
res["unpinned"] = {"samples_on_P": seen["P"], "samples_on_E": seen["E"], "share_on_P": round(seen["P"] / max(1, sum(seen.values())), 3),
                   "median_s": round(statistics.median(r["s"] for r in runs), 3), "runs": runs}
print("unpinned", {k: res["unpinned"][k] for k in ("samples_on_P", "samples_on_E", "share_on_P")}, flush=True)

for m in MODES:
    sc = {}
    for k in range(1, 13):
        with Freq(sorted(kind)) as f:
            ps = [subprocess.Popen([WORK, m], stdout=subprocess.PIPE, text=True) for _ in range(k)]
            times = [float(p.communicate()[0].split()[0]) for p in ps]
        # throughput from the timed sections themselves (job setup, such as building the mem table, is excluded)
        sc[str(k)] = {"jobs_per_s": round(sum(1 / t for t in times), 3), "slowest_s": round(max(times), 3), "fastest_s": round(min(times), 3),
                      "p_mhz": int(statistics.median(f.mhz(c) for c in P)), "e_mhz": int(statistics.median(f.mhz(c) for c in E))}
    res["scaling"][m] = sc
    print("scaling", m, {k: v["jobs_per_s"] for k, v in sc.items()}, flush=True)
res["env"]["loadavg_end"] = os.getloadavg()[0]
(HERE / "results2.json").write_text(json.dumps(res, indent=1))
