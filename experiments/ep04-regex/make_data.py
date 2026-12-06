"""Build ep04/data.json for the video from results.json, full_pattern2.json and a traced run of both matchers."""
import json, pathlib
import regex
HERE = pathlib.Path(__file__).resolve().parent
res = json.loads((HERE / "results.json").read_text()); fp = json.loads((HERE / "full_pattern2.json").read_text())
prog = regex.compile_(regex.parse(".*.*=.*")); N = 5; text = "x" * N
# every time the backtracker tests for '=': (start, position). Then rebuild which part each .* held at that moment.
tests = []; regex.backtrack(prog, text, on_char=lambda s, i: tests.append((s, i)))
tries = [(s, a, b) for s in range(N + 1) for a in range(N, s - 1, -1) for b in range(N, a - 1, -1)]   # greedy order: first .* ends at a, second at b
assert [(s, b) for s, a, b in tries] == tests, "enumerated order does not match the engine"
data = {"n": N, "tries": tries,
        "nomatch": res["nomatch"], "match": res["match"], "exponent": res["growth_exponent"], "exponential": [r for r in res["exponential"] if r["back"]],
        "frag_wall": res["wall"], "full": fp["digits_only"],
        "timeline": [["13:42", "rule change deployed worldwide"], ["14:09", "traffic back to normal"], ["14:52", "firewall re-enabled with a fix"]],
        "pattern": ["(?:(?:\\\"|'|\\]|\\}|\\\\|\\d|(?:nan|infinity|true|false|null|undefined|symbol|math)|\\`|\\-|\\+)+[)]*;?", "((?:\\s|-|~|!|{}|\\|\\||\\+)*.*(?:.*=.*)))"]}
(HERE.parent.parent / "ep04" / "data.json").write_text(json.dumps(data))
print("tries for n=5:", len(tries), "| nomatch:", [(r["n"], r["back"], r["sim"]) for r in res["nomatch"][-4:]], "| full:", [(r["n"], r["seconds"]) for r in fp["digits_only"]["runs"]])
