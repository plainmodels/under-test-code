"""Write ep05/storyboard.json. Kept as a script so the beats stay readable and diffable."""
import json, pathlib
B = []
SAY = [("GPT-2", "G P T two"), ("GPT-4o", "G P T four oh"), ("GPT-4", "G P T four"), ("UTF-8", "U T F eight"), ("API", "A P I"), ("Devanagari", "Dayva-nah-gah-ree")]
def beat(id, chapter, scene, p, text, visual, say=None, sfx=None):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    s = say or text
    for a, r in SAY: s = s.replace(a, r)
    if s != text: b["say"] = s
    if sfx: b["sfx"] = sfx
    B.append(b)

beat("b01", "", "tokchips", {"enc": "gpt2"},
     "Here is one short sentence. No one was inside the apartment. A language model does not read letters or words. It reads tokens, and this sentence is seven of them. Here is the same sentence in Hindi. Same meaning. Forty-eight tokens.",
     "the example sentence in English and Hindi, split into tokens by the 2019 tokeniser", sfx=[[0.8, "hit"]])
beat("b02", "", "gens", {"upto": 1},
     "You pay for a language model by the token, and it can only hold so many tokens at once. On this tokeniser, the one released with GPT-2 in 2019, saying the same thing in Hindi takes seven times the tokens. I measured that on a thousand translated sentences. Then I measured how much of it has been fixed since, and built a tokeniser of my own to find out where the penalty comes from.",
     "the Hindi-to-English token ratio for the 2019 tokeniser")
beat("b03", "", "title", {"title": ["Why the same sentence costs more", "in Hindi than in English"], "sub": "three tokenisers, fifteen languages, and one built from scratch"},
     "Why the same sentence costs more in Hindi than in English.", "title card", sfx=[[0.1, "hit"]])
beat("b04", "The question", "bullets", {"head": "By the end you will be able to", "items": ["Run the tokenising algorithm by hand", "Predict which text will be expensive", "Explain why “characters ÷ 4” only works for English"], "note": "and the penalty turns out to have nothing to do with Hindi being difficult"},
     "By the end, you will be able to run the tokenising algorithm by hand, predict which text will be expensive, and explain why the rule of thumb, characters divided by four, only works for English. And you will see that the penalty has nothing to do with Hindi being a difficult language.",
     "three outcomes")

ch = "1 · Text is bytes"
beat("b05", ch, "utf8", {"foot": "across the 997 sentences: 2.56 bytes per character in Hindi, 1.00 in English"},
     "Start underneath the model. To a computer, text is a row of bytes. In the usual encoding, UTF-8, each English letter is one byte. Each Devanagari letter or vowel sign is three. So before any model is involved, the Hindi is already longer: across my thousand sentences, about two and a half bytes per character, against one.",
     "an English word and a Hindi word as UTF-8 bytes")

ch = "2 · Compress it, by hand"
beat("b06", ch, "bpedemo", {"from": 0, "to": 1},
     "A model could read the bytes directly, but then every text would be very long. So tokenisers compress. The method is called byte-pair encoding, and you can do it by hand. Take some text. Find the pair of neighbouring symbols that occurs most often. Replace every occurrence with one new symbol. That is one merge.",
     "a short English phrase as bytes, then the first merge")
beat("b07", ch, "bpedemo", {"from": 2, "to": 5},
     "Then do it again. And again. Common letter pairs become single tokens, then common syllables, then whole words. After five merges this phrase has gone from thirty-two tokens to eighteen, and the word “the” with its space is one token.",
     "four more merges", sfx=[[0.9, "tick"]])
beat("b08", ch, "terminal", {"label": "bpe.py · first merges learned from 800 English sentences", "big": True, "lines": ["merge 1:  “␣” + “t”", "merge 2:  “h” + “e”", "merge 3:  “␣” + “a”", "merge 4:  “i” + “n”", "merge 5:  “␣t” + “he”   =  “␣the”"], "hl": "“␣the”", "note": "␣ marks a space · 2,000 merges in total"},
     "I wrote that in under sixty lines of Python, and ran two thousand merges on eight hundred English sentences. The first things it learned: space t. H e. Space a. I n. And the fifth merge joins two earlier ones into space-the. Nobody told it what a word is. It found the most common English word by counting.",
     "the first five merges from the real training run")
beat("b08a", ch, "statement", {"lines": ["To tokenise new text:", "start from its bytes,", "apply the same merges, in the same order."], "accent": [2], "sub": "the list of merges is the tokeniser"},
     "And that list of merges is the tokeniser. To tokenise new text, start from its bytes and apply the same merges in the same order. Text that looks like the training text collapses into a few tokens. Text that does not, stays as bytes.",
     "how encoding works")

ch = "3 · What it never saw"
beat("b09", ch, "ownbpe", {"rows": 1, "foot": "English: 3.2 bytes per token · Hindi: 1.0 byte per token"},
     "Now the test. I gave my English-trained tokeniser text it had never seen. Held-out English: twenty-five thousand seven hundred bytes became seven thousand nine hundred tokens. More than three bytes per token. Held-out Hindi, the same sentences in translation: sixty-seven thousand bytes became sixty-six thousand nine hundred tokens. One token per byte. It compressed nothing.",
     "tokens for held-out English and Hindi from the English-only tokeniser", sfx=[[0.6, "hit"]])
beat("b10", ch, "statement", {"lines": ["A tokeniser is a compressor.", "It only knows the patterns", "it was trained on."], "accent": [1, 2], "sub": "8.5 times the tokens for the same meaning"},
     "That is the whole mechanism. A tokeniser is a compressor, and a compressor only knows the patterns it was trained on. Mine had never seen a Devanagari byte, so every byte stayed a token of its own. Eight and a half times the tokens, for the same meaning.",
     "the mechanism in one sentence")
beat("b11", ch, "ownbpe", {"rows": 2, "foot": "same algorithm, same 2,000 merges: only the training text changed"},
     "So I trained it again. Same algorithm, same two thousand merges, but on the English and the Hindi together. Hindi dropped from sixty-seven thousand tokens to nine thousand six hundred. English got a little worse, nine thousand one hundred instead of seven thousand nine hundred, because the two languages now share one budget of merges. They come out within about five percent of each other.",
     "second row: trained on both languages")
beat("b11a", ch, "statement", {"lines": ["2019 tokeniser: 50,257 entries", "2023 tokeniser: 100,277 entries", "2024 tokeniser: 200,019 entries"], "accent": [2], "sub": "vocabulary sizes as reported by the tiktoken library"},
     "This is the trade every tokeniser makes. The vocabulary is a fixed budget, and every entry spent on one language is an entry not spent on another. One way out is a bigger budget. The 2019 tokeniser has about fifty thousand entries. The 2023 one, a hundred thousand. The 2024 one, two hundred thousand.",
     "vocabulary sizes of the three published tokenisers")

ch = "4 · The real tokenisers"
beat("b12", ch, "gens", {"upto": 3},
     "The published tokenisers tell the same story at full size. On the same thousand sentences, GPT-2's tokeniser needs seven point two times as many tokens for Hindi as for English. The one used by GPT-4: four point eight times. The one used by GPT-4o: one point six.",
     "the ratio for three generations of tokeniser", sfx=[[0.75, "tick"]])
beat("b13", ch, "tokchips", {"enc": "gpt2", "note": "red = a fragment of a letter: 96% of the Hindi tokens here"},
     "Look closely at the 2019 tokens. Almost none of the Hindi ones are letters. They are thirds of letters: single bytes that mean nothing on their own. The model had to assemble every Hindi character from pieces before it could even begin on the words.",
     "the 2019 tokens again, fragments marked")
beat("b14", ch, "tokchips", {"enc": "o200k_base"},
     "And here is the same sentence on the newest of the three. Seven tokens in English. Ten in Hindi. Whole Hindi words are single tokens now. I cannot see what this tokeniser was trained on. But its vocabulary is the evidence: it has clearly seen a great deal of Hindi.",
     "the same sentence under the 2024 tokeniser")
beat("b15", ch, "langbars", {"enc": "gpt2", "max": 16, "hl": ["Hindi", "Tamil"]},
     "It was never only Hindi. Here are fifteen languages on the 2019 tokeniser. French and Spanish, about double. Russian, five and a half times. Hindi, seven. Bengali, nine. Telugu, twelve and a half. Tamil, nearly fifteen times the tokens of the English.",
     "fifteen languages under the 2019 tokeniser")
beat("b16", ch, "langbars", {"enc": "o200k_base", "max": 16, "hl": ["Hindi", "Tamil"]},
     "And the same fifteen on the 2024 tokeniser, drawn on the same scale. Everything has collapsed toward one. But not to one. French and German, about thirty percent more. Chinese, the closest, still needs twenty-seven percent more tokens than English. Hindi, fifty-eight percent more. Tamil and Telugu, nearly double.",
     "the same languages under the 2024 tokeniser, same scale", sfx=[[0.3, "whoosh"]])
beat("b17", ch, "bullets", {"head": "What this comparison is, and is not", "numbered": True, "items": ["The cost of saying the same thing, not the cost per word", "One set of 997 translated sentences", "Token counts only: prices and model quality not measured"]},
     "Three cautions. These are translations, and languages differ in how many words they use, so this is the cost of saying the same thing, not the cost per word. It is one set of a thousand sentences. And I counted tokens only. I did not measure prices, and I did not measure how well any model understands Hindi.",
     "limits of the comparison")

ch = "5 · What to do with this"
beat("b18", ch, "bullets", {"head": "In practice", "numbered": True, "items": ["“Characters ÷ 4” is an English rule: 4.9 here, 3.1 for Hindi", "Count, don't guess: it is one line of code", "The tokeniser matters as much as the language"], "note": "same Hindi text: 124,021 tokens on the 2023 tokeniser, 40,290 on the 2024 one"},
     "Three practical things. One: characters divided by four is an English rule of thumb. On these sentences, English came to four point nine characters per token on the newest tokeniser, and Hindi to three point one. Two: count, don't guess. The library is free, and counting takes one line. Three: the tokeniser matters as much as the language. The same Hindi text needs three times fewer tokens on the 2024 tokeniser than on the 2023 one. And the limit on how much a model can read at once is counted in tokens too, so the same document in Hindi fills it sooner.",
     "three practical points")
beat("b19", ch, "terminal", {"label": "counting tokens yourself", "big": True, "lines": [">>> import tiktoken", ">>> enc = tiktoken.get_encoding(\"o200k_base\")", ">>> len(enc.encode(\"No one was inside the apartment.\"))", "7"], "hl": "^7$", "note": "tiktoken 0.14 · runs offline once the vocabulary file is downloaded · no API key"},
     "Here it is. Load the tokeniser, encode your text, take the length. It runs on your own machine, with no model and no API key. If your prompts are in another language, or full of numbers or code, measure them before you estimate a bill.",
     "three lines of Python that count tokens")

ch = "What to remember"
beat("b20", ch, "bullets", {"head": "Three things", "numbered": True, "items": ["A tokeniser is a compressor trained on text", "For Hindi: 7.2× in 2019, 1.6× in 2024", "The penalty was never the language"]},
     "Three things. One: a tokeniser is a compressor trained on text, and it charges more for whatever it saw less of. Two: for Hindi, that penalty was seven times in 2019 and is about one and a half now. Three: the penalty was never the language. I removed it on my own laptop, by changing nothing but the training text.",
     "three numbered points")
beat("b21", ch, "terminal", {"label": "everything in this video", "big": True, "lines": ["$ pip install tiktoken", "$ python3 tokens.py"], "note": "bpe.py: byte-pair encoding in under 60 lines · tokens.py: every count shown here"},
     "The tokeniser I wrote and the script behind every number are two short files. The sentences come from FLORES-200, a freely licensed set of professional translations, linked in the description. Run the scripts, and try your own language.",
     "the two commands")
beat("b22", "", "endcard", {"next_label": "Next on Under Test", "next": ["You can see your CPU's caches", "in a single graph"]},
     "Thanks for watching. This is Under Test: real systems, measured. Next time: you can see your processor's caches in a single graph.",
     "end card with space for YouTube end-screen elements")

sb = {"episode": "ep05", "title": "Why the same sentence costs more in Hindi than in English", "voice": "af_heart", "lang": "en-us", "speed": 0.93, "gap": 0.6, "tail": 11, "beats": B}
pathlib.Path(__file__).with_name("storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(B), "beats", sum(len(b["text"].split()) for b in B), "words")
