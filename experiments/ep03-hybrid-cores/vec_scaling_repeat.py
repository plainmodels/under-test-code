"""Repeat the vector-workload scaling test three times, after a cool-down, to check that the fall beyond 6 copies is repeatable.
python3 vec_scaling_repeat.py -> vec_scaling_repeat.json"""
import json, pathlib, statistics, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent; WORK = str(HERE / "work2")
def temp():
    for z in pathlib.Path("/sys/class/thermal").glob("thermal_zone*"):
        if (z / "type").read_text().strip() == "x86_pkg_temp": return int((z / "temp").read_text()) / 1000
out = []
for rep in range(3):
    time.sleep(60); row = {"temp_start_c": temp(), "k": {}}
    for k in (1, 2, 4, 6, 8, 10, 12):
        ps = [subprocess.Popen([WORK, "vec"], stdout=subprocess.PIPE, text=True) for _ in range(k)]
        t = [float(p.communicate()[0].split()[0]) for p in ps]
        row["k"][str(k)] = {"jobs_per_s": round(sum(1 / x for x in t), 3), "slowest_s": round(max(t), 3), "temp_c": temp()}
    out.append(row); print(rep, {k: v["jobs_per_s"] for k, v in row["k"].items()}, row["temp_start_c"], flush=True)
(HERE / "vec_scaling_repeat.json").write_text(json.dumps(out, indent=1))
