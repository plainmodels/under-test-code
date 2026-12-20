"""Build ep06/data.json from results.json: the raw curves plus the plateau levels quoted in the video."""
import json, pathlib, statistics
HERE = pathlib.Path(__file__).resolve().parent; r = json.loads((HERE / "results.json").read_text())
def med(run, lo, hi): return round(statistics.median(v for b, v in r["runs"][run] if lo <= b <= hi), 2)
K, M = 1024, 1024 * 1024
lv = {"P": {"L1": med("P_random", 0, 40 * K), "L2": med("P_random", 50 * K, 600 * K), "L3": med("P_random", 2.5 * M, 7 * M), "RAM": med("P_random", 45 * M, 1e12)},
      "E": {"L1": med("E_random", 0, 30 * K), "L2": med("E_random", 50 * K, 1.4 * M), "L3": med("E_random", 2.5 * M, 7 * M), "RAM": med("E_random", 45 * M, 1e12)}}
last = lambda run: r["runs"][run][-1]
at = lambda run, b: min(r["runs"][run], key=lambda x: abs(x[0] - b))
data = {"runs": r["runs"], "caches": r["caches"], "env": r["env"], "levels": lv,
        "seq_last": last("P_seq"), "rand_last": last("P_random"), "huge_1mb": [at("P_random", 1.29 * M), at("P_random_huge", 1.29 * M)],
        "huge_ram": med("P_random_huge", 45 * M, 1e12)}
(HERE.parent.parent / "ep06" / "data.json").write_text(json.dumps(data))
print(lv, data["seq_last"], data["rand_last"], data["huge_1mb"], data["huge_ram"], round(lv["P"]["RAM"] / lv["P"]["L1"], 1), round(last("P_random")[1] / last("P_seq")[1], 1))
