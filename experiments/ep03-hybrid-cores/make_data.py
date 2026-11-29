"""Build ep03/data.json for the video from results2.json and vec_scaling_repeat.json."""
import json, pathlib, statistics
HERE = pathlib.Path(__file__).resolve().parent
r = json.loads((HERE / "results2.json").read_text()); rep = json.loads((HERE / "vec_scaling_repeat.json").read_text())
ks = ["1", "2", "4", "6", "8", "10", "12"]
vec_rep = {k: round(statistics.mean(x["k"][k]["jobs_per_s"] for x in rep), 3) for k in ks}
data = {"summary": r["summary"], "env": r["env"],
        "pinned": {m: [r["pinned"][m][str(c)][0] for c in range(12)] for m in r["pinned"]},
        "pairs": {k: {"s": round(statistics.median(x["s"][0] for x in v), 3), "mhz": int(statistics.median(x["mhz"][0] for x in v))} for k, v in r["pairs"].items() if k != "cpus"},
        "unpinned": {k: r["unpinned"][k] for k in ("samples_on_P", "samples_on_E", "share_on_P")},
        "scaling": {m: [r["scaling"][m][str(k)]["jobs_per_s"] for k in range(1, 13)] for m in r["scaling"]},
        "scaling_mhz": {m: {k: [r["scaling"][m][k]["p_mhz"], r["scaling"][m][k]["e_mhz"]] for k in ("1", "2", "4", "8", "12")} for m in r["scaling"]},
        "vec_repeat": {"k": [int(k) for k in ks], "mean": [vec_rep[k] for k in ks], "runs": [[x["k"][k]["jobs_per_s"] for k in ks] for x in rep],
                       "temp_start_c": [x["temp_start_c"] for x in rep]}}
sc = data["scaling"]
data["times"] = {"int12": round(sc["int"][11] / sc["int"][0], 2), "mem12": round(sc["mem"][11] / sc["mem"][0], 2), "vec12_hot": round(sc["vec"][11] / sc["vec"][0], 2),
                 "vec12_rested": round(vec_rep["12"] / vec_rep["1"], 2), "vec10_rested": round(vec_rep["10"] / vec_rep["1"], 2)}
(HERE.parent.parent / "ep03" / "data.json").write_text(json.dumps(data))
print(data["times"], data["pairs"], data["unpinned"], data["summary"])
