"""Write ep04/storyboard.json. Kept as a script so the beats stay readable and diffable."""
import json, pathlib
B = []
def beat(id, chapter, scene, p, text, visual, say=None, sfx=None):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    if say: b["say"] = say
    if sfx: b["sfx"] = sfx
    B.append(b)

beat("b01", "", "walltime", {"all": True, "head": "one regular expression · one input: a string of digits · the answer is “no match”", "foot": "one processor core, fully busy, the whole time"},
     "This is a string of sixteen hundred digits. Nothing else. I asked one regular expression whether the string matches. The answer is no. It took three minutes and six seconds to say so, with a processor core pinned the whole time.",
     "time to reject 200 to 1,600 digits", sfx=[[0.7, "hit"]])
beat("b02", "", "incident", {},
     "On the second of July 2019, that regular expression was deployed to Cloudflare's servers around the world, all at once. In the words of their own report, it exhausted every processor core handling web traffic on their network. The outage lasted twenty-seven minutes. Everything I say about that day comes from that report.",
     "the incident timeline from the report")
beat("b03", "", "title", {"title": ["The regex that took Cloudflare offline,", "reproduced on a laptop"], "sub": "two engines built from scratch, every step counted"},
     "The regex that took Cloudflare offline, reproduced on a laptop.", "title card",
     say="The regular expression that took Cloudflare offline, reproduced on a laptop.", sfx=[[0.1, "hit"]])
beat("b04", "The question", "bullets", {"head": "By the end you will be able to", "items": ["Explain exactly why it was slow", "Test your own patterns for the same weakness", "Say what a different engine guarantees"], "note": "and one surprise: it was not exponential"},
     "By the end, you will be able to explain exactly why it was slow, test your own patterns for the same weakness, and say what a different kind of engine guarantees. And one thing surprised me. I expected the textbook story, exponential blow-up. That is not what the numbers show.",
     "three outcomes and one surprise")

ch = "1 · The day"
beat("b05", ch, "quote", {"lines": ["…a regular expression", "that backtracked enormously", "and exhausted CPU used for", "HTTP/HTTPS serving."], "hl": [1], "src": "Cloudflare, “Details of the Cloudflare outage on July 2, 2019”", "foot": "and a CPU-time protection had been “removed by mistake” weeks earlier"},
     "The report is direct about the cause: a regular expression that backtracked enormously. And about a second failure. A protection that would have limited the processor time of a runaway expression had been removed by mistake, during a refactoring a few weeks earlier. One slow pattern, one missing limit, and a deploy that went everywhere at once.",
     "the report's own sentence")

ch = "2 · The pattern"
beat("b06", ch, "regexshow", {},
     "Here is the whole expression, as published. It was written to spot one kind of attack hidden in a web request. Most of it is harmless. The trouble is at the end. And the report itself boils that part down to this: dot star, dot star, equals, dot star.",
     "the full pattern, the dangerous part highlighted, then the simplification", sfx=[[0.7, "hit"]])
beat("b07", ch, "readpattern", {"foot": "“find an equals sign, with anything around it”"},
     "Read it aloud. Dot star means any characters, as many as you like. Then again, any characters. Then an equals sign. Then any characters. In plain words: find an equals sign, with anything around it. A person does that by looking for the equals sign. The engine does not.",
     "the four parts of the pattern, labelled")

ch = "3 · One path at a time"
beat("b08", ch, "backtrk", {"from": 0, "to": 5},
     "This engine works by trial and error. The first dot star is greedy: it takes everything. The second gets nothing. Now the pattern needs an equals sign, and there isn't one. So the engine backs up. The first gives back one character, the second takes it, and it looks again. Still no equals sign.",
     "the first few tries on five characters")
beat("b09", ch, "backtrk", {"from": 5, "to": 55},
     "It tries every way of dividing the text between the two. When all of those have failed, it starts again from the second character, and does the whole thing over. Then from the third. For five characters, that is fifty-six separate looks for an equals sign that was never there.",
     "all 56 tries, accelerating", sfx=[[0.95, "tick"]])
beat("b09a", ch, "statement", {"lines": ["where to start", "× where the first part ends", "× where the second part ends"], "accent": [1, 2], "sub": "three choices, each growing with the length of the text"},
     "Why so many? With five characters there are six places to start. For each start, the first part can end in several places. And for each of those, the second part can end in several more. Three choices, each growing with the length of the text, multiplied together.",
     "the three nested choices")
beat("b10", ch, "doubling", {"foot": "double the input: nearly eight times the work"},
     "Now count the steps as the input grows. Forty characters: fifty-one thousand steps. Eighty: three hundred and seventy-four thousand. A hundred and sixty: two point nine million. Three hundred and twenty: twenty-two million. Every time the input doubles, the work is multiplied by nearly eight.",
     "steps for 40, 80, 160 and 320 characters")
beat("b11", ch, "growth", {"mode": "frag", "big": "a cube, not an exponential"},
     "Eight times per doubling is the signature of a cube. Three nested choices: where to start, where the first part ends, and where the second part ends. That is steep. But it is not exponential, and the report does not say it is. Its word is super-linear, which is exactly right.",
     "steps against input length on logarithmic axes")
beat("b12", ch, "growth", {"mode": "exp"},
     "For contrast, here is a pattern that really is exponential. With this one, every extra character doubles the work. Eighteen characters already cost two million steps. That is the famous worst case, and it is far worse than a cube.",
     "an exponential pattern for comparison")
beat("b13", ch, "statement", {"lines": ["The outage did not need", "the famous worst case.", "A cube was enough."], "accent": [2], "sub": "in the path of live traffic · on every server · with the limit gone"},
     "So the outage did not need the famous worst case. A cube was enough, because of where it ran: in the path of live traffic, on every server at once, with the safety limit gone.",
     "the point of the section", sfx=[[0.5, "hit"]])

ch = "4 · All paths at once"
beat("b14", ch, "stateset", {},
     "There is another way to run the very same pattern, and it is old: Ken Thompson published it in 1968. Do not pick one path and back up. Instead, keep track of every place in the pattern you could be, all at once, and read the text one character at a time, never going back.",
     "the state-set engine reading the same input once")
beat("b15", ch, "stateset", {},
     "For this pattern there are only a handful of places to be. Each character updates that small set, and the engine moves on. Five characters, five updates. There is nothing to retry, because nothing was ever guessed.",
     "the active set stays small")
beat("b16", ch, "doubling", {"sim": True, "foot": "double the input, double the work"},
     "Same pattern, same inputs, counted the same way. At three hundred and twenty characters, the backtracking engine needs twenty-two million steps. This one needs three thousand two hundred. Double the input, and the work doubles. Always.",
     "the same table with the second engine's steps", sfx=[[0.55, "tick"]])
beat("b16a", ch, "terminal", {"label": "input that does match: x= followed by 80 x's", "big": True, "lines": ["backtracking:       14,021 steps", "all paths at once:      44 steps"], "hl": "14,021 steps|44 steps", "note": "the second engine stops as soon as a match is certain"},
     "And when the text does contain an equals sign? Both engines find it, but not at the same price. On x, equals, and then eighty more x's, the backtracking engine needs fourteen thousand steps. The other needs forty-four, because it can stop the moment a match is certain.",
     "the matching case, both engines")
beat("b17", ch, "terminal", {"label": "regex.py · both engines share one compiled program", "big": True, "lines": ["$ python3 regex.py", "exponent, backtracking:      2.93", "exponent, all paths at once: 0.99", "exponent, Python's re:       2.95"], "hl": "2.93|0.99|2.95", "note": "exponent = slope of log(steps or time) against log(length), input with no equals sign"},
     "I built both engines for this video, in about a hundred and fifty lines of Python. They share one compiled program, and I checked them against Python's own engine on sixty small cases. The step counts are mine. They are not the same units as the numbers in Cloudflare's report, which came from their own tools.",
     "the script's summary lines")

ch = "5 · The real pattern, a real engine"
beat("b18", ch, "walltime", {"foot": "each doubling costs about sixteen times"},
     "Back to the opening. That was not my toy engine. That was the full published pattern, on Python's built-in engine, which also backtracks. Two hundred digits: six hundredths of a second. Four hundred: nearly a second. Eight hundred: twelve seconds. Sixteen hundred: three minutes. Here, each doubling costs about sixteen times. That fits a fourth nested choice from the front of the pattern, though I did not trace it step by step.",
     "the four timings appearing one by one", sfx=[[0.72, "hit"]])
beat("b19", ch, "bullets", {"head": "Two cautions", "numbered": True, "items": ["Python's engine is not the one Cloudflare ran", "The input decides everything"], "note": "same pattern, 3,200 characters of ordinary text with one digit: 0.003 s"},
     "Two cautions. Python's engine is not the one Cloudflare ran, and I did not test theirs. And the input decides everything. The same pattern, on thousands of characters of ordinary text with a single digit in front, answered in three thousandths of a second. A dangerous pattern can pass every normal test you give it.",
     "limits of the reproduction")

ch = "6 · What to do"
beat("b20", ch, "quote", {"lines": ["Switching to either the re2", "or Rust regex engine", "which both have", "run-time guarantees."], "hl": [3], "src": "Cloudflare's report, from its list of follow-up actions"},
     "Cloudflare's own list of fixes included this one: switch to an engine with run-time guarantees. They name two. Both are built on the all-paths-at-once idea, which is why they can promise time in proportion to the input. The same list says they went back through all three thousand eight hundred and sixty-eight firewall rules by hand, looking for the same weakness.",
     "the report's follow-up action")
beat("b21", ch, "compare", {"left": {"head": "Backtracking engine", "items": ["More features (backreferences)", "Usually fast", "Some inputs cost a cube, or worse"]}, "right": {"head": "Guaranteed engine", "items": ["A few features left out", "Time in proportion to the input", "No input can change that"]}, "foot": "Pattern or text from someone else? Use a guarantee, or a time limit."},
     "The guarantee has a price. Those engines leave out a few features, such as backreferences, that need backtracking. For a firewall, that is a good trade. For your own code, the rule is simple. If the pattern or the text comes from someone else, use an engine with a guarantee, or set a time limit.",
     "the trade, side by side")
beat("b22", ch, "statement", {"lines": ["Long input that almost matches.", "Double the length.", "Watch the time."], "accent": [1], "sub": "more than double? you have found one"},
     "And test your patterns the way I did here. Give them a long input that almost matches. Double the length, and watch the time. If doubling the input costs more than double, you have found one.",
     "how to test a pattern")

ch = "What to remember"
beat("b23", ch, "bullets", {"head": "Three things", "numbered": True, "items": ["Two “match anything” parts in a row is enough", "The outage needed a cube, a global deploy and a missing limit", "An all-paths engine cannot be made slow this way"]},
     "Three things. One: a backtracking engine can be made very slow by patterns that look innocent, and two match-anything parts in a row is enough. Two: this outage needed only a cube, a global deploy, and a missing limit. Three: an engine that tracks all paths at once cannot be made slow this way.",
     "three numbered points")
beat("b24", ch, "terminal", {"label": "everything in this video", "big": True, "lines": ["$ python3 regex.py", "$ python3 full_pattern2.py"], "note": "two engines, the step counts and the timings: Python 3, no other dependencies"},
     "Both engines and every measurement are in two short scripts. They need Python and nothing else. The slowest test takes about three minutes, for a reason you now understand. Run them, then point them at your own patterns.",
     "the two commands")
beat("b25", "", "endcard", {"next_label": "Next on Under Test", "next": ["Why the same sentence costs more", "in Hindi than in English"]},
     "Thanks for watching. This is Under Test: real systems, measured. Next time: why the same sentence costs a language model more in Hindi than in English.",
     "end card with space for YouTube end-screen elements")

sb = {"episode": "ep04", "title": "The regex that took Cloudflare offline, reproduced on a laptop", "voice": "af_heart", "lang": "en-us", "speed": 0.93, "gap": 0.6, "tail": 11, "beats": B}
pathlib.Path(__file__).with_name("storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(B), "beats", sum(len(b["text"].split()) for b in B), "words")
