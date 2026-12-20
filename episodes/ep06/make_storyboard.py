"""Write ep06/storyboard.json. Kept as a script so the beats stay readable and diffable."""
import json, pathlib
B = []
def beat(id, chapter, scene, p, text, visual, say=None, sfx=None):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    if say: b["say"] = say
    if sfx: b["sfx"] = sfx
    B.append(b)

beat("b01", "", "staircase", {"runs": ["P_random"], "drawTo": 0.7},
     "This graph has four steps in it. I did not draw them. They are the shape of the processor in this laptop: three caches and then main memory, showing up as four different prices for the same operation. Reading one number.",
     "the measured curve drawn point by point", sfx=[[0.7, "hit"]])
beat("b02", "", "ladder", {"foot": "same instruction, same program: only the amount of data changed"},
     "One point four nanoseconds. Three point nine. About seventeen. Ninety-five. Same instruction, same program. The only thing I changed was how much data the program was hopping around in.",
     "the four plateau levels as bars")
beat("b03", "", "title", {"title": ["You can see your CPU's caches", "in a single graph"], "sub": "one loop, two kinds of core, four speeds of memory"},
     "You can see your CPU's caches in a single graph.", "title card", say="You can see your C P U's caches in a single graph.", sfx=[[0.1, "hit"]])
beat("b04", "The question", "bullets", {"head": "By the end you will be able to", "items": ["Run this benchmark on your own machine", "Read your cache sizes off the graph", "Tell in advance when code will be 60 times slower"]},
     "By the end, you will be able to run this benchmark yourself, read your own cache sizes off the graph, and tell in advance whether a piece of code is going to be fast, or more than sixty times slower.",
     "three outcomes")

ch = "1 · The benchmark"
beat("b05", ch, "codehl", {"label": "chase.c · the whole measurement", "lines": ["typedef struct { uint64_t next; uint64_t pad[7]; } node;   // 64 bytes", "", "uint64_t k = 0;", "for (size_t i = 0; i < steps; i++)", "    k = a[k].next;"], "hl": [4], "at": 0.4, "caption": "each step needs the result of the step before"},
     "The whole benchmark is one line in a loop. There is an array of nodes, each exactly sixty-four bytes, each holding the position of the next node to visit. Follow the chain. Because every step needs the result of the one before, the processor cannot work ahead.",
     "the node type and the loop")
beat("b06", ch, "hop", {"mode": "random", "foot": "64 bytes is one cache line on this chip: every hop touches a new one"},
     "The order is random: one big shuffled loop through every node, so the next address is a surprise every time. Why sixty-four bytes? Because that is the unit this processor's caches work in. The kernel reports a line size of sixty-four bytes, so every hop lands on a line it has not just used.",
     "a pointer hopping at random around a grid of nodes")
beat("b07", ch, "terminal", {"label": "running it, pinned to one performance core", "big": True, "lines": ["$ gcc -O2 -o chase chase.c", "$ taskset -c 0 ./chase random", "4096       1.44", "53248      3.77", "4366336    16.53", "377528320  98.40"], "hl": "1.44|3.77|16.53|98.40", "note": "columns: bytes of data, nanoseconds per access · 4 of the 28 sizes shown"},
     "I pinned the program to one performance core, so the measurement stays on one core and its caches. Then I timed millions of hops for twenty-eight sizes of data, from four kilobytes up to three hundred and eighty megabytes. For each size I kept the best of three timings.",
     "the command and four of the output lines")

ch = "2 · Four prices"
beat("b07a", ch, "statement", {"lines": ["Main memory: big, and slow.", "So the processor keeps copies", "in three small, fast caches."], "accent": [2], "sub": "each one larger, and slower, than the one before"},
     "First, what we are looking for. Main memory is big but, as you are about to see, slow. So the processor keeps copies of recently used data in small, fast memories right beside each core. Smaller is faster, so there is not one of them. There are three, each larger and slower than the one before. When the data is in none of them, the core has to go all the way out to main memory.",
     "what a cache is")
beat("b08", ch, "staircase", {"runs": ["P_random"], "static": True, "lines": [["P", 1]], "lineAt": 0.3},
     "Up to thirty-six kilobytes, every access costs one point four nanoseconds. At the next size, fifty-three kilobytes, it has jumped to three point eight. The kernel says this core's first-level data cache is forty-eight kilobytes. The step is exactly where the data stops fitting.",
     "the first step, with the kernel's L1 size marked")
beat("b09", ch, "staircase", {"runs": ["P_random"], "static": True, "lines": [["P", 1], ["P", 2], ["P", 3]], "lineAt": 0.2},
     "Each plateau is one cache. The second plateau runs out to about a megabyte. The second-level cache on this core is one and a quarter megabytes. Past it, about seventeen nanoseconds, until the data outgrows the third-level cache: twelve megabytes, shared by every core on the chip.",
     "all three cache sizes marked on the curve")
beat("b10", ch, "ladder", {"foot": "from the first step to the last: 67 times slower"},
     "And then the cliff. Past twelve megabytes, nearly every hop goes all the way to main memory: about ninety-five nanoseconds. Sixty-seven times the price of the first step. Nothing in the program changed.",
     "the four levels again, ratio stated", sfx=[[0.5, "hit"]])
beat("b10a", ch, "statement", {"lines": ["At 4.4 GHz, one clock tick", "is under a quarter of a nanosecond.", "95 ns is more than 400 ticks."], "accent": [2], "sub": "4.4 GHz is this core's top speed; the clock was not recorded during this test"},
     "To feel that number: at this core's top speed, one tick of its clock is under a quarter of a nanosecond. An access that hits the first cache costs about six ticks. One that goes to main memory costs more than four hundred. Four hundred ticks in which the core can do nothing with this chain but wait.",
     "nanoseconds converted to clock ticks")
beat("b11", ch, "terminal", {"label": "the sizes the kernel reports for this core", "big": True, "lines": ["$ cd /sys/devices/system/cpu/cpu0/cache", "$ cat index0/size index2/size index3/size", "48K", "1280K", "12288K"], "hl": "48K|1280K|12288K", "note": "index0 = first-level data cache, index2 = second level, index3 = third level"},
     "You do not have to take my word for those sizes. The kernel publishes them, one small file per cache, for every processor. Forty-eight kilobytes. Twelve hundred and eighty. Twelve thousand two hundred and eighty-eight. The graph agrees with all three.",
     "the sysfs files and their contents")
beat("b11a", ch, "bullets", {"head": "What fits where, in 8-byte numbers", "items": ["48 KB: about 6,000 numbers", "1.25 MB: about 160,000 numbers", "12 MB: about 1.5 million numbers"], "note": "a table of a million numbers: third-level cache, about 17 ns per random lookup"},
     "Turn those sizes into something you can count. Forty-eight kilobytes is about six thousand eight-byte numbers. One and a quarter megabytes is a hundred and sixty thousand. Twelve megabytes is a million and a half. So a table of a million numbers does not fit in the second-level cache. It lives in the third, and a random lookup in it costs about seventeen nanoseconds, not four.",
     "cache sizes as counts of numbers")

ch = "3 · The other kind of core"
beat("b12", ch, "staircase", {"runs": ["P_random", "E_random"], "lines": [["E", 1], ["E", 2]], "lineAt": 0.55, "head": "the same test on an efficient core"},
     "This laptop has two kinds of core, so it draws two staircases. Same program, same sizes, pinned to an efficient core instead. The efficient core's first cache is smaller, thirty-two kilobytes, and its first step comes earlier. Its second level is bigger, two megabytes, but slower: about seven and a half nanoseconds against three point nine. And in main memory it pays about a hundred and fifteen nanoseconds, against ninety-five.",
     "the efficient core's curve drawn over the first")
beat("b12a", ch, "statement", {"lines": ["That 2 MB second-level cache", "is shared by four efficient cores."], "accent": [1], "sub": "shared_cpu_list: 4-7 · this test ran alone on one of them"},
     "One catch in that two megabytes. The kernel says four efficient cores share it. I ran this test alone on one of them. With the three neighbours busy, expect less.",
     "the sharing caveat")

ch = "4 · Order beats size"
beat("b13", ch, "hop", {"mode": "seq", "foot": "same nodes, same sizes: visited in order"},
     "Now one change. The same data, the same sizes, the same sixty-four-byte nodes. But visit them in order instead of at random.",
     "the pointer walking the grid in order")
beat("b14", ch, "staircase", {"runs": ["P_random", "P_seq"], "big": "22 times faster, on identical data"},
     "The staircase is gone. At three hundred and eighty megabytes, thirty times bigger than the largest cache, each access costs four and a half nanoseconds. Not ninety-eight. Twenty-two times faster, on identical data. The efficient core, in order: under six.",
     "the in-order curve, nearly flat, under the random one", sfx=[[0.6, "hit"]])
beat("b15", ch, "statement", {"lines": ["Predictable order:", "the processor fetches ahead.", "Random order: it cannot."], "accent": [1], "sub": "measured: the effect · not measured: the prefetcher itself"},
     "The usual explanation is that the processor notices the pattern and fetches the next lines before the program asks. I measured the effect, not that mechanism. But the practical lesson does not depend on it. An array you walk in order will beat a linked structure scattered across memory, even when both hold exactly the same items.",
     "the lesson, with what was and was not measured")
beat("b15a", ch, "terminal", {"label": "sumorder.c · add up the same 50 million numbers, two ways", "big": True, "lines": ["$ taskset -c 0 ./sumorder", "in order:      0.033 s", "random order:  0.442 s", "same total both times"], "hl": "0.033 s|0.442 s", "note": "400 MB of numbers · output reformatted · efficient core: 0.039 s and 1.289 s"},
     "Here is that lesson as a program anyone might write. Fifty million numbers, four hundred megabytes of them. Add them up in order: three hundredths of a second. Add up the very same numbers in a shuffled order: forty-four hundredths. Thirteen times slower, for the same total. On an efficient core, thirty-three times slower.",
     "summing in order against summing in random order")
beat("b15b", ch, "statement", {"lines": ["The textbook counts steps.", "The machine charges", "by where the steps land."], "accent": [1, 2]},
     "If a hash table or a linked list has ever felt slower than the textbook promised, this is usually why. The textbook counts steps. The machine charges by where those steps land.",
     "the point of the section")

ch = "5 · Not only caches"
beat("b16", ch, "staircase", {"runs": ["P_random", "P_random_huge"], "head": "ordinary 4 KB pages against huge pages"},
     "One more test, because caches are not the whole story. Every access also needs its address translated, and the processor keeps only a small table of recent translations. So I asked the kernel for huge pages, which need far fewer entries. Look around one megabyte. With ordinary pages, ten and a half nanoseconds. With huge pages, four. That bump was never the cache. It was address translation. The efficient core gained more: in main memory it went from about a hundred and twenty-five nanoseconds to about a hundred and five.",
     "the same curve with huge pages")
beat("b17", ch, "bullets", {"head": "What I did not do", "numbered": True, "items": ["One run per configuration, best of 3 timings per size", "The laptop was not perfectly idle", "The clock speed was not recorded this time"], "note": "the steps are far larger than the noise; the small wiggles are not"},
     "And the limits. This is one run per configuration, the best of three timings at each size, on a laptop that was not perfectly idle, and this time I did not record the clock speed. The steps are far too large for any of that to matter. The small wiggles between them are not to be trusted.",
     "limits of the measurement")

ch = "6 · What to do with this"
beat("b18", ch, "bullets", {"head": "In practice", "numbered": True, "items": ["Know your sizes: 48 KB, 1.25 MB, 12 MB on this chip", "Walk memory in order when you can", "Benchmark at the size you will really run"]},
     "What to do with it. One: know your sizes. Forty-eight kilobytes, one and a quarter megabytes, twelve megabytes on this chip. If the data your code keeps touching fits under one of those lines, you are on that step. Two: walk memory in order whenever you can. Three: benchmark at the size you will really run. A test that fits in cache tells you nothing about one that does not.",
     "three practical points")

ch = "What to remember"
beat("b19", ch, "bullets", {"head": "Three things", "numbered": True, "items": ["Memory has four speeds, not one", "The steps sit at the cache sizes the kernel reports", "Order beats size"]},
     "Three things. One: memory is not one speed. On this laptop it is four, from one and a half nanoseconds to nearly a hundred. Two: the steps sit exactly where the kernel says the caches end. Three: order beats size. In order, a third of a gigabyte was cheap.",
     "three numbered points")
beat("b20", ch, "terminal", {"label": "draw your own staircase", "big": True, "lines": ["$ gcc -O2 -o chase chase.c", "$ taskset -c 0 ./chase random", "$ taskset -c 0 ./chase seq"], "note": "chase.c is under 50 lines of C · caches.py runs every configuration shown here"},
     "The benchmark is under fifty lines of C. Compile it, pin it to a core, and draw your own staircase. I would like to see what your machine draws.",
     "the commands")
beat("b21", "", "endcard", {"next_label": "Next on Under Test", "next": ["Does sorted data still run faster?", "A famous question, re-run"]},
     "Thanks for watching. This is Under Test: real systems, measured. Next time: does sorted data still run faster? A famous question, re-run on this laptop.",
     "end card with space for YouTube end-screen elements")

sb = {"episode": "ep06", "title": "You can see your CPU's caches in a single graph", "voice": "af_heart", "lang": "en-us", "speed": 0.93, "gap": 0.6, "tail": 11, "beats": B}
pathlib.Path(__file__).with_name("storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(B), "beats", sum(len(b["text"].split()) for b in B), "words")
