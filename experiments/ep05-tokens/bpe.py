"""Byte-pair encoding from scratch, on raw UTF-8 bytes.

train(data, n)  ->  list of n merges, each a pair of token ids; token ids 0..255 are the bytes, 256+i is merge i
encode(data, merges) -> list of token ids
The idea is from Sennrich, Haddow and Birch (2016); working on bytes is how GPT-style tokenisers do it.
"""
import collections

def _count_pairs(seqs):
    c = collections.Counter()
    for ids, n in seqs.items():
        for p in zip(ids, ids[1:]): c[p] += n
    return c

def _merge(ids, pair, new):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and ids[i] == pair[0] and ids[i + 1] == pair[1]: out.append(new); i += 2
        else: out.append(ids[i]); i += 1
    return tuple(out)

def train(data: bytes, n_merges: int):
    """Count over distinct words (split at spaces and newlines, the separator kept with the word) so training stays fast."""
    words = collections.Counter()
    for line in data.split(b"\n"):
        for w in line.split(b" "):
            if w: words[tuple(b" " + w)] += 1
    seqs, merges = dict(words), []
    for i in range(n_merges):
        pairs = _count_pairs(seqs)
        if not pairs: break
        best = max(pairs, key=lambda p: (pairs[p], -p[0], -p[1]))     # most frequent pair; ties broken deterministically
        new = 256 + i; merges.append(best)
        seqs2 = collections.Counter()
        for ids, n in seqs.items(): seqs2[_merge(ids, best, new)] += n
        seqs = dict(seqs2)
    return merges

def encode(data: bytes, merges):
    rank = {p: i for i, p in enumerate(merges)}; out = []
    for line in data.split(b"\n"):
        for w in line.split(b" "):
            if not w: continue
            ids = tuple(b" " + w)
            while len(ids) > 1:
                cand = min(zip(ids, ids[1:]), key=lambda p: rank.get(p, 1 << 60))
                if cand not in rank: break
                ids = _merge(ids, cand, 256 + rank[cand])
            out.extend(ids)
    return out

def token_bytes(t, merges):
    return bytes([t]) if t < 256 else token_bytes(merges[t - 256][0], merges) + token_bytes(merges[t - 256][1], merges)

def show(t, merges):
    return token_bytes(t, merges).decode("utf-8", "replace")
