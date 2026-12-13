"""Why the same text costs more tokens in some languages.

1. Count tokens for the same 997 sentences (FLORES-200 dev set, professionally translated) in 15 languages
   under three published tokenisers: gpt2 (2019), cl100k_base (2023), o200k_base (2024), via the tiktoken library.
2. Train byte-pair encoding from scratch (bpe.py) on English only, then on English + Hindi, and encode held-out
   English and Hindi with each.
python3 tokens.py -> results.json     (needs: pip install tiktoken; data in data/flores_dev/)
"""
import json, pathlib, tiktoken
import bpe
HERE = pathlib.Path(__file__).resolve().parent; D = HERE / "data" / "flores_dev"
LANGS = {"eng_Latn": "English", "fra_Latn": "French", "spa_Latn": "Spanish", "deu_Latn": "German", "rus_Cyrl": "Russian", "arb_Arab": "Arabic",
         "urd_Arab": "Urdu", "hin_Deva": "Hindi", "mar_Deva": "Marathi", "ben_Beng": "Bengali", "tam_Taml": "Tamil", "tel_Telu": "Telugu",
         "zho_Hans": "Chinese", "jpn_Jpan": "Japanese", "kor_Hang": "Korean"}
text = {k: (D / f"{k}.dev").read_text(encoding="utf-8").splitlines() for k in LANGS}
assert all(len(v) == 997 for v in text.values())
ENC = {n: tiktoken.get_encoding(n) for n in ("gpt2", "cl100k_base", "o200k_base")}
res = {"tiktoken_version": tiktoken.__version__, "sentences": 997, "langs": {}}
for k, name in LANGS.items():
    joined = "\n".join(text[k]); row = {"name": name, "chars": len(joined), "bytes": len(joined.encode("utf-8")), "words": len(joined.split())}
    for n, e in ENC.items(): row[n] = len(e.encode(joined))
    res["langs"][k] = row
eng = res["langs"]["eng_Latn"]
for k, row in res["langs"].items():
    row["bytes_per_char"] = round(row["bytes"] / row["chars"], 2)
    for n in ENC: row[n + "_vs_english"] = round(row[n] / eng[n], 2)
# one sentence pair in detail, for the animation
s_en, s_hi = text["eng_Latn"][3], text["hin_Deva"][3]
res["example"] = {"en": s_en, "hi": s_hi, "tokens": {n: {"en": [e.decode_single_token_bytes(t).decode("utf-8", "replace") for t in e.encode(s_en)],
                                                          "hi": [e.decode_single_token_bytes(t).decode("utf-8", "replace") for t in e.encode(s_hi)]} for n, e in ENC.items()}}
# our own BPE: train on 800 sentences, test on the other 197
tr_en, te_en = "\n".join(text["eng_Latn"][:800]), "\n".join(text["eng_Latn"][800:])
tr_hi, te_hi = "\n".join(text["hin_Deva"][:800]), "\n".join(text["hin_Deva"][800:])
res["own_bpe"] = {"merges": 2000, "test_bytes": {"en": len(te_en.encode()), "hi": len(te_hi.encode())}, "test_chars": {"en": len(te_en), "hi": len(te_hi)}}
for label, corpus in (("english_only", tr_en), ("english_and_hindi", tr_en + "\n" + tr_hi)):
    merges = bpe.train(corpus.encode("utf-8"), 2000)
    res["own_bpe"][label] = {"en_tokens": len(bpe.encode(te_en.encode("utf-8"), merges)), "hi_tokens": len(bpe.encode(te_hi.encode("utf-8"), merges)),
                             "first_merges": [[bpe.show(a, merges), bpe.show(b, merges)] for a, b in merges[:12]]}
    print(label, res["own_bpe"][label]["en_tokens"], res["own_bpe"][label]["hi_tokens"], flush=True)
(HERE / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(f"{'language':10} {'b/char':>6} {'gpt2':>8} {'cl100k':>8} {'o200k':>8}   vs English")
for k, r in res["langs"].items():
    print(f"{r['name']:10} {r['bytes_per_char']:6.2f} {r['gpt2']:8d} {r['cl100k_base']:8d} {r['o200k_base']:8d}   {r['gpt2_vs_english']:5.2f} {r['cl100k_base_vs_english']:5.2f} {r['o200k_base_vs_english']:5.2f}")
