"""Write ep07/storyboard.json. Kept as a script so the beats stay readable and diffable."""
import json, pathlib
B = []
def beat(id, chapter, scene, p, text, visual, say=None, sfx=None):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    if say: b["say"] = say
    if sfx: b["sfx"] = sfx
    B.append(b)

beat("b01", "", "levels", {"upto": 1, "at": 0.3, "head": "add up the numbers that are 128 or more · 32,768 numbers · nanoseconds per number"},
     "This loop adds up the numbers in an array that are at least a hundred and twenty-eight. On thirty-two thousand random numbers it takes four point one nanoseconds per number. Sort the numbers first and change nothing else: one point two. Three and a half times faster, for the same numbers and the same answer.",
     "random against sorted, optimiser off", sfx=[[0.7, "hit"]])
beat("b02", "", "statement", {"lines": ["The famous answer:", "the branch predictor.", "With the optimiser on: no difference at all."], "accent": [2]},
     "That is one of the best-known questions ever asked about programming, and the famous answer is two words: branch prediction. It is a good answer. But on this laptop, with the compiler's optimiser switched on, the effect does not exist. Sorted and unsorted run at exactly the same speed. This video is about both halves of that.",
     "the two halves of the story")
beat("b03", "", "title", {"title": ["Does sorted data", "still run faster?"], "sub": "a famous question, re-run on one laptop with four compiler settings"},
     "Does sorted data still run faster?", "title card", sfx=[[0.1, "hit"]])
beat("b04", "The question", "bullets", {"head": "By the end you will be able to", "items": ["Explain what a branch predictor does", "Tell when a branch is expensive", "Check whether your branch even exists"]},
     "By the end, you will be able to explain what a branch predictor does, tell when a branch is expensive, and check in the machine code whether your branch even exists. And you will see why the famous answer is right, and still not the end of the story.",
     "three outcomes")

ch = "1 · The guess"
beat("b05", ch, "codehl", {"label": "branch.c · the loop", "lines": ["for (int r = 0; r < reps; r++)", "    for (int i = 0; i < N; i++)", "        if (data[i] >= 128)", "            sum += data[i];"], "hl": [2], "at": 0.4, "caption": "the “if” becomes a branch: a fork in the machine code"},
     "Here is the loop. For each number: if it is at least a hundred and twenty-eight, add it to the sum. That “if” becomes a branch: a fork in the machine code, where the processor has to go one of two ways.",
     "the loop with the if highlighted")
beat("b06", ch, "statement", {"lines": ["The processor does not wait to find out.", "It guesses, and keeps working.", "A wrong guess throws that work away."], "accent": [1], "sub": "general description of speculative execution; not measured here"},
     "And here is the catch. A modern processor does not wait to find out which way. It has many instructions in progress at once, so it guesses, and carries on down the guessed path. When the guess is right, nothing is lost. When it is wrong, everything it started after the guess is thrown away, and it begins again from the fork.",
     "what a misprediction costs")
beat("b07", ch, "predict", {"mode": "sorted"},
     "With sorted data, guessing is easy. A long run of small numbers: skip, skip, skip. Then one change, and a long run of large ones: add, add, add. Even the simplest possible rule, guess the same as last time, is wrong only once.",
     "a toy predictor on sorted data")
beat("b08", ch, "predict", {"mode": "random"},
     "With random data there is no pattern to find. About half the guesses are wrong, however clever the predictor is, because the next number really is a coin toss. And every wrong guess costs.",
     "the toy predictor on random data", sfx=[[0.8, "tick"]])

ch = "2 · Measuring the cost"
beat("b09", ch, "xy", {"kind": "frac", "cores": ["P"], "head": "share of the numbers that are random (the rest are always added)", "xlabel": "share of unpredictable numbers"},
     "If that story is right, the cost should rise smoothly as the data gets less predictable. So I mixed it: some share of the numbers random, the rest always large. On the performance core, with nothing random, one point nine nanoseconds per number. With half random, two point six. With everything random, four point three.",
     "time against the share of random numbers, performance core")
beat("b10", ch, "xy", {"kind": "frac", "cores": ["P", "E"], "head": "share of the numbers that are random (the rest are always added)", "xlabel": "share of unpredictable numbers"},
     "The efficient core pays more for the same coin tosses: six point one nanoseconds when everything is random, against four point three. On fully random data it is the slower core by forty percent.",
     "the same sweep on the efficient core")
beat("b11", ch, "levels", {"upto": 1, "core": "E", "at": 0.2},
     "And the headline result holds on both. Efficient core, random: six point one. Sorted: one point nine. A little over three times faster, just as on the performance core.",
     "random against sorted on the efficient core")
beat("b11a", ch, "statement", {"lines": ["random − sorted = 2.9 ns per number", "about half the guesses are wrong", "≈ 6 ns per wrong guess"], "accent": [2], "sub": "an estimate: assumes half the branches are mispredicted · about 25 clock ticks at 4.4 GHz"},
     "From those two numbers you can estimate what one wrong guess costs. Random data takes two point nine nanoseconds longer per number than sorted. If about half the guesses on random data are wrong, each wrong guess costs about six nanoseconds. At this core's top speed, that is around twenty-five ticks of its clock, thrown away each time. That is an estimate, not a measurement, but it is the right size.",
     "an estimate of the cost of one misprediction")

ch = "3 · How much can it learn?"
beat("b12", ch, "xy", {"kind": "period", "cores": ["P"], "head": "a random pattern of adds and skips, of fixed length, repeated to fill the array", "xlabel": "length of the repeating pattern (numbers)"},
     "Random data never repeats. So how long a pattern can the predictor learn? I filled the array with a random sequence of adds and skips of a fixed length, repeated over and over. A pattern two numbers long, or four thousand numbers long: it makes little difference. Between about half a nanosecond and one and a half. The predictor has learned it.",
     "time against pattern length, performance core")
beat("b13", ch, "xy", {"kind": "period", "cores": ["P", "E"], "head": "a random pattern of adds and skips, of fixed length, repeated to fill the array", "xlabel": "length of the repeating pattern (numbers)", "big": "learned up to a few thousand; lost by 16,000"},
     "At eight thousand it begins to slip. At sixteen thousand: three point six nanoseconds. At thirty-two thousand the pattern still repeats on every pass through the array, and the predictor no longer keeps up: four point four, the same as random. The efficient core gives way at the same place. So this processor can, in effect, memorise a random sequence of several thousand branches.",
     "both cores; the point where learning fails", sfx=[[0.6, "hit"]])
beat("b13a", ch, "statement", {"lines": ["Most real branches are patterns:", "loops that end, checks that never fire."], "accent": [1], "sub": "which is why prediction usually works, and why random data is the worst case"},
     "This is why branch prediction works so well in ordinary programs. Most real branches are not coin tosses. They are loops that run a hundred times and then stop, or error checks that almost never fire. Patterns. Random data is the worst case, not the normal one.",
     "why prediction usually works")
beat("b14", ch, "statement", {"lines": ["Measured: time.", "Not measured: mispredictions."], "accent": [1], "sub": "the counters need administrator rights on this machine (perf_event_paranoid = 4)"},
     "I have to be careful here. This machine does not let an ordinary user read its misprediction counters, so everything you have seen is time, not a count of wrong guesses. The times fit the story very well. They are not the same thing as counting.",
     "what was and was not measured")

ch = "4 · Turn the optimiser on"
beat("b15", ch, "levels", {"upto": 2, "at": 0.3},
     "Everything so far was compiled with the optimiser off, which nobody ships. So turn it on, at the first level. Random data: zero point four eight nanoseconds per number. Sorted: zero point four seven. The famous difference is gone.",
     "level 1 added: the two bars are equal", sfx=[[0.6, "hit"]])
beat("b16", ch, "codehl", {"label": "objdump -d · the inner loop, optimiser off", "lines": ["mov    (%rdx,%rax,1),%eax", "cmp    $0x7f,%eax", "jle    15df <main+0x2da>", "...", "add    %rax,-0x20(%rbp)"], "hl": [1, 2], "at": 0.3, "caption": "compare, then a conditional jump: this is the branch"},
     "Here is why. This is the machine code with the optimiser off. Load the number. Compare it with a hundred and twenty-seven. Then a conditional jump: if it is less or equal, skip over the addition. That jump is the branch the processor has to guess.",
     "the unoptimised machine code")
beat("b17", ch, "codehl", {"label": "objdump -d · the inner loop at -O1", "lines": ["mov    (%rax),%ecx", "movslq %ecx,%rdx", "add    %r12,%rdx", "cmp    $0x80,%ecx", "cmovge %rdx,%r12"], "hl": [4], "at": 0.3, "caption": "conditional move: nothing to guess, so nothing to get wrong"},
     "And this is the same loop at the first optimisation level. Load the number. Work out what the sum would be if we added it. Compare. Then a conditional move: keep the new sum, or keep the old one. There is no jump. Both outcomes take the same path, so there is nothing to guess, and nothing to get wrong.",
     "the -O1 machine code with the conditional move")
beat("b18", ch, "levels", {"upto": 4, "at": 0.25, "foot": "level 2 and 3: 0.245 ns per number, sorted or not"},
     "At levels two and three the compiler goes further and rewrites the loop with vector instructions. Zero point two four five nanoseconds per number, sorted or not. That is seventeen times faster than the unoptimised loop on random data, and sorting had nothing to do with it.",
     "all four optimisation levels")
beat("b18a", ch, "statement", {"lines": ["The conditional move is not free:", "it does the addition every time."], "accent": [1], "sub": "cheap work behind the “if”: remove the branch · expensive work: the compiler may keep it"},
     "The trick is not free. The conditional move does the addition every single time, even when the result is about to be discarded. For one cheap addition that is a bargain. If the work behind the “if” were expensive, the compiler might well keep the branch, and then the order of your data would matter again.",
     "the price of removing a branch")
beat("b19", ch, "statement", {"lines": ["The explanation is right.", "For this loop, with this compiler,", "the branch no longer exists."], "accent": [2]},
     "So is the famous answer wrong? No. The explanation is right, and you have just watched it work. What has changed is that for this particular loop, with this compiler, the branch no longer exists. The question to ask is not whether your data is sorted. It is whether your branch survived.",
     "the conclusion of the section")

ch = "5 · What to do with this"
beat("b20", ch, "bullets", {"head": "In practice", "numbered": True, "items": ["A branch is cheap when predictable, expensive when a coin toss", "Look at the machine code, or measure both ways", "Benchmark with the flags you ship"]},
     "Three practical things. One: a branch is cheap when it is predictable and expensive when it is a coin toss, and patterns count as predictable, even long ones. Two: do not assume. Look at the machine code, or measure both ways. Three: benchmark with the flags you actually ship. An unoptimised test can show you an effect your real program does not have.",
     "three practical points")
beat("b21", ch, "terminal", {"label": "is the branch still there?", "big": True, "lines": ["$ gcc -O1 -o branch_O1 branch.c", "$ objdump -d branch_O1 | grep cmov", "    140e:  cmovge %rdx,%r12"], "hl": "cmovge", "note": "a cmov in the hot loop means the compiler removed the branch"},
     "Checking takes one line. Disassemble the program and look for a conditional move in the loop you care about. If it is there, the compiler has already removed the branch for you.",
     "the command that finds the conditional move")
beat("b22", ch, "bullets", {"head": "Limits", "numbered": True, "items": ["One laptop, one compiler: gcc 15.2", "One run per point, best of 3 timings", "Time measured; mispredictions not counted"]},
     "And the limits. One laptop and one compiler, gcc fifteen point two. Another compiler, or another version, may keep the branch where this one removed it. One run per point, best of three timings. And time, not misprediction counts.",
     "limits of the measurement")

ch = "What to remember"
beat("b23", ch, "bullets", {"head": "Three things", "numbered": True, "items": ["The processor guesses at every branch", "Unoptimised: sorted is 3.5 times faster", "Optimised: the branch is gone, and so is the effect"]},
     "Three things. One: the processor guesses at every branch, and a wrong guess is expensive. Two: with the optimiser off, sorted data really is three and a half times faster on this laptop. Three: with it on, the branch is gone, and so is the effect.",
     "three numbered points")
beat("b24", ch, "terminal", {"label": "everything in this video", "big": True, "lines": ["$ python3 branches.py"], "note": "branch.c: the loop and its four kinds of data · branches.py: every timing shown here"},
     "The loop and the script that timed it are two short files. Run them on your machine, with your compiler, and see which of your branches survive. The whole thing takes about three minutes.",
     "the command")
beat("b25", "", "endcard", {"next_label": "Next on Under Test", "next": ["Linux is not eating your RAM"]},
     "Thanks for watching. This is Under Test: real systems, measured. Next time: Linux is not eating your RAM.",
     "end card with space for YouTube end-screen elements", say="Thanks for watching. This is Under Test: real systems, measured. Next time: Linux is not eating your ram.")

sb = {"episode": "ep07", "title": "Does sorted data still run faster?", "voice": "af_heart", "lang": "en-us", "speed": 0.93, "gap": 0.6, "tail": 11, "beats": B}
pathlib.Path(__file__).with_name("storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(B), "beats", sum(len(b["text"].split()) for b in B), "words")
