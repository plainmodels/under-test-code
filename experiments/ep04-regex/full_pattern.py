"""Time the full pattern published in Cloudflare's report on Python's built-in (backtracking) engine.
Input: one character the first group accepts, then n x's and no '=' (so the tail .*(?:.*=.*) cannot match).
python3 full_pattern.py -> full_pattern.json"""
import json, math, pathlib, re, time
PATTERN = r"""(?:(?:\"|'|\]|\}|\\|\d|(?:nan|infinity|true|false|null|undefined|symbol|math)|\`|\-|\+)+[)]*;?((?:\s|-|~|!|{}|\|\||\+)*.*(?:.*=.*)))"""
if __name__ == "__main__":
  rx = re.compile(PATTERN); out = []
  assert rx.search("1 x=x") is not None and rx.search("1 xxxx") is None
  for n in [250, 500, 1000, 2000, 4000]:
      s = "1" + "x" * n; t = time.perf_counter(); m = rx.search(s); dt = time.perf_counter() - t
      out.append({"n": n, "seconds": round(dt, 4), "matched": m is not None}); print(out[-1], flush=True)
  lx = [math.log(r["n"]) for r in out[1:]]; ly = [math.log(r["seconds"]) for r in out[1:]]; mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
  exp = sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)
  pathlib.Path(__file__).with_name("full_pattern.json").write_text(json.dumps({"pattern": PATTERN, "runs": out, "growth_exponent": round(exp, 2)}, indent=1))
  print("exponent", round(exp, 2))
