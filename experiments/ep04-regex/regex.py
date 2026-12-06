"""Two regular-expression matchers built from scratch, sharing one compiled program, with every step counted.

  backtrack()  tries one path at a time and backs up on failure (how PCRE-style engines work)
  simulate()   advances a set of states one character at a time (Thompson's method, as in RE2-style engines)

Supported syntax: literal characters, '.', '*', '+', '?', '|', and (groups). Search is unanchored, as in a firewall rule.
Design follows Russ Cox, "Regular Expression Matching: the Virtual Machine Approach" (instructions: char, any, split, jmp, match).

  python3 regex.py   -> results.json
"""
import json, math, pathlib, re, sys, time
sys.setrecursionlimit(1_000_000)
HERE = pathlib.Path(__file__).resolve().parent

# ---- parse to a tree: precedence  alternation < concatenation < repetition ----
def parse(p):
    pos = 0
    def alt():
        nonlocal pos
        left = cat()
        while pos < len(p) and p[pos] == "|":
            pos += 1; left = ("alt", left, cat())
        return left
    def cat():
        nonlocal pos
        items = []
        while pos < len(p) and p[pos] not in "|)":
            items.append(rep())
        node = items[0] if items else ("empty",)
        for it in items[1:]: node = ("cat", node, it)
        return node
    def rep():
        nonlocal pos
        a = atom()
        while pos < len(p) and p[pos] in "*+?":
            a = ({"*": "star", "+": "plus", "?": "opt"}[p[pos]], a); pos += 1
        return a
    def atom():
        nonlocal pos
        c = p[pos]; pos += 1
        if c == "(":
            node = alt(); pos += 1; return node          # skip ')'
        return ("any",) if c == "." else ("char", c)
    return alt()

# ---- compile the tree to a small instruction list ----
def compile_(node):
    prog = []
    def emit(n):
        k = n[0]
        if k == "char": prog.append(["char", n[1]])
        elif k == "any": prog.append(["any"])
        elif k == "empty": pass
        elif k == "cat": emit(n[1]); emit(n[2])
        elif k == "alt":
            s = len(prog); prog.append(["split", s + 1, None]); emit(n[1]); j = len(prog); prog.append(["jmp", None]); prog[s][2] = len(prog); emit(n[2]); prog[j][1] = len(prog)
        elif k == "star":
            s = len(prog); prog.append(["split", s + 1, None]); emit(n[1]); prog.append(["jmp", s]); prog[s][2] = len(prog)
        elif k == "plus":
            s = len(prog); emit(n[1]); prog.append(["split", s, len(prog) + 1])
        elif k == "opt":
            s = len(prog); prog.append(["split", s + 1, None]); emit(n[1]); prog[s][2] = len(prog)
    emit(node); prog.append(["match"]); return prog

# ---- engine 1: backtracking. Returns (matched, steps) ----
def backtrack(prog, text, limit=None, on_char=None):      # on_char(start, i): called at every literal-character test
    steps = 0
    class Stop(Exception): pass
    def run(pc, i):
        nonlocal steps
        while True:
            steps += 1
            if limit and steps > limit: raise Stop
            op = prog[pc]
            if op[0] == "match": return True
            if op[0] == "char":
                if on_char: on_char(cur_start[0], i)
                if i < len(text) and text[i] == op[1]: pc += 1; i += 1
                else: return False
            elif op[0] == "any":
                if i < len(text): pc += 1; i += 1
                else: return False
            elif op[0] == "jmp": pc = op[1]
            else:                                   # split: try the first branch, come back for the second
                if run(op[1], i): return True
                pc = op[2]
    cur_start = [0]
    try:
        for start in range(len(text) + 1):          # unanchored: try every starting position
            cur_start[0] = start
            if run(0, start): return True, steps
        return False, steps
    except Stop:
        return None, steps

# ---- engine 2: state-set simulation. Returns (matched, steps) ----
def simulate(prog, text):
    steps = 0
    def add(states, seen, pc):
        nonlocal steps
        stack = [pc]
        while stack:
            pc = stack.pop()
            if pc in seen: continue
            seen.add(pc); steps += 1; op = prog[pc]
            if op[0] == "jmp": stack.append(op[1])
            elif op[0] == "split": stack.append(op[2]); stack.append(op[1])
            else: states.append(pc)
    cur, seen = [], set(); add(cur, seen, 0)
    for i in range(len(text) + 1):
        nxt, seen = [], set()
        for pc in cur:
            steps += 1; op = prog[pc]
            if op[0] == "match": return True, steps
            if i < len(text) and (op[0] == "any" or (op[0] == "char" and text[i] == op[1])): add(nxt, seen, pc + 1)
        add(nxt, seen, 0)                           # unanchored: a new attempt may start at every position
        cur = nxt
    return False, steps

def slope(xs, ys):
    """Least-squares slope of log(y) against log(x): the growth exponent."""
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]; mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)

if __name__ == "__main__":
    FRAG = ".*.*=.*"                                   # the fragment analysed in Cloudflare's report
    prog = compile_(parse(FRAG)); res = {"pattern": FRAG, "program": prog}
    # sanity: both engines agree with Python's own engine on a set of small cases
    cases = ["", "=", "x", "x=x", "xx=", "xxxx", "a=b=c", "===", "xyz"]
    for pat in [FRAG, "(x+x+)+y", "a(b|c)*d", "ab?c+"]:
        pr = compile_(parse(pat))
        for s in cases + ["xxxxy", "xxxx", "abcbcd", "ad", "accc", "abc"]:
            want = re.search(pat, s) is not None
            assert backtrack(pr, s)[0] == want and simulate(pr, s)[0] == want, (pat, s)
    res["sanity_cases_checked"] = True
    ns = [1, 2, 3, 5, 10, 20, 40, 80, 160, 320]              # the backtracker needs about n^3 steps on the failing input: keep n small
    res["match"] = [{"n": n, "back": backtrack(prog, "x=" + "x" * n)[1], "sim": simulate(prog, "x=" + "x" * n)[1]} for n in ns]
    res["nomatch"] = [{"n": n, "back": backtrack(prog, "x" * n)[1], "sim": simulate(prog, "x" * n)[1]} for n in ns]
    big = [r for r in res["nomatch"] if r["n"] >= 40]
    res["growth_exponent"] = {"backtrack_nomatch": round(slope([r["n"] for r in big], [r["back"] for r in big]), 2),
                              "simulate_nomatch": round(slope([r["n"] for r in big], [r["sim"] for r in big]), 2)}
    # a pattern whose failure really is exponential, for contrast
    ex = compile_(parse("(x+x+)+y")); res["exponential"] = []
    for n in range(4, 27, 2):
        m, st = backtrack(ex, "x" * n, limit=5_000_000); res["exponential"].append({"n": n, "back": st if m is not None else None, "sim": simulate(ex, "x" * n)[1]})
    # wall time: our two engines, and Python's built-in (backtracking) engine on the same fragment, input with no '='
    wall = []
    for n in [250, 500, 1000, 2000]:      # Python's engine also needs about n^3 work here
        t = time.perf_counter(); re.search(FRAG, "x" * n); py = time.perf_counter() - t
        t = time.perf_counter(); simulate(prog, "x" * n); sim = time.perf_counter() - t
        row = {"n": n, "python_re_s": round(py, 4), "simulate_s": round(sim, 4)}
        wall.append(row)
    res["wall"] = wall
    res["growth_exponent"]["python_re_time"] = round(slope([r["n"] for r in wall], [r["python_re_s"] for r in wall]), 2)
    (HERE / "results.json").write_text(json.dumps(res, indent=1))
    print("program:", prog)
    print("match  :", [(r["n"], r["back"], r["sim"]) for r in res["match"]][:8])
    print("nomatch:", [(r["n"], r["back"], r["sim"]) for r in res["nomatch"]])
    print("exponent:", res["growth_exponent"]); print("exponential (x+x+)+y:", [(r["n"], r["back"], r["sim"]) for r in res["exponential"]])
    print("wall:", wall)
