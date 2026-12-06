"""Full published pattern on Python's engine, with inputs where many positions can start a match and none can finish.
python3 full_pattern2.py -> full_pattern2.json"""
import json, math, pathlib, re, time
from full_pattern import PATTERN
rx = re.compile(PATTERN); res = {}
def slope(rows):
    rows = [r for r in rows if r["seconds"] > 0.001]
    if len(rows) < 2: return None
    lx = [math.log(r["n"]) for r in rows]; ly = [math.log(r["seconds"]) for r in rows]; mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return round(sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx), 2)
for name, make in {"digits_only": lambda n: "1" * n, "digit_then_x_repeated": lambda n: "1x" * (n // 2), "one_digit_then_x": lambda n: "1" + "x" * n}.items():
    rows = []
    for n in [100, 200, 400, 800, 1600, 3200]:
        s = make(n); t = time.perf_counter(); m = rx.search(s); dt = time.perf_counter() - t
        rows.append({"n": n, "seconds": round(dt, 4), "matched": m is not None}); print(name, rows[-1], flush=True)
        if dt > 20: break
    res[name] = {"runs": rows, "growth_exponent": slope(rows)}; print(name, "exponent", res[name]["growth_exponent"], flush=True)
pathlib.Path(__file__).with_name("full_pattern2.json").write_text(json.dumps(res, indent=1))
