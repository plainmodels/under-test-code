"""Build ep05/data.json for the video from results.json plus a small traced BPE run and one example sentence."""
import json, pathlib, tiktoken
import bpe
HERE = pathlib.Path(__file__).resolve().parent; D = HERE / "data" / "flores_dev"
res = json.loads((HERE / "results.json").read_text())
en = D.joinpath("eng_Latn.dev").read_text().splitlines()[212]; hi = D.joinpath("hin_Deva.dev").read_text().splitlines()[212].strip()
ENC = {n: tiktoken.get_encoding(n) for n in ("gpt2", "cl100k_base", "o200k_base")}
def pieces(e, s):
    out = []
    for t in e.encode(s):
        b = e.decode_single_token_bytes(t)
        try: out.append([b.decode("utf-8"), len(b), True])
        except UnicodeDecodeError: out.append(["", len(b), False])      # a fragment of a character: not text on its own
    return out
ex = {n: {"en": pieces(e, en), "hi": pieces(e, hi)} for n, e in ENC.items()}
frag = {n: round(sum(1 for p in ex[n]["hi"] if not p[2]) / len(ex[n]["hi"]), 2) for n in ENC}
# BPE by hand on a tiny text
demo = "the cat and the hat and the bat"; merges = bpe.train(demo.encode(), 5); steps = []
for k in range(len(merges) + 1):
    ids = bpe.encode(demo.encode(), merges[:k]); steps.append({"tokens": [bpe.show(t, merges) for t in ids],
        "merge": None if k == 0 else [bpe.show(merges[k - 1][0], merges), bpe.show(merges[k - 1][1], merges)]})
word = "नहीं"
L = res["langs"]; order = sorted(L, key=lambda k: L[k]["gpt2_vs_english"])
data = {"example": {"en": en, "hi": hi, "tokens": ex, "fragment_share_hi": frag},
        "demo": {"text": demo, "steps": steps},
        "utf8": {"en": [[c, [f"{b:02x}" for b in c.encode()]] for c in "No"], "hi": [[c, [f"{b:02x}" for b in c.encode()]] for c in word], "hi_word": word},
        "langs": [{"name": L[k]["name"], "bpc": L[k]["bytes_per_char"], "gpt2": L[k]["gpt2_vs_english"], "cl100k_base": L[k]["cl100k_base_vs_english"], "o200k_base": L[k]["o200k_base_vs_english"]} for k in order],
        "hindi": {n: L["hin_Deva"][n + "_vs_english"] for n in ENC}, "hindi_tokens": {n: L["hin_Deva"][n] for n in ENC}, "english_tokens": {n: L["eng_Latn"][n] for n in ENC},
        "chars_per_token": {"en": round(L["eng_Latn"]["chars"] / L["eng_Latn"]["o200k_base"], 2), "hi": round(L["hin_Deva"]["chars"] / L["hin_Deva"]["o200k_base"], 2)},
        "own": res["own_bpe"]}
(HERE.parent.parent / "ep05" / "data.json").write_text(json.dumps(data, ensure_ascii=False))
print("fragments:", frag, "| chars/token:", data["chars_per_token"], "| demo:", [(s["merge"], len(s["tokens"])) for s in steps])
print("counts:", {n: (len(ex[n]["en"]), len(ex[n]["hi"])) for n in ENC}, "| o200k hi pieces:", [p[0] for p in ex["o200k_base"]["hi"]])
print("utf8:", data["utf8"]["hi"], len(hi.encode()), len(en.encode()))
