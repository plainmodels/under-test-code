"""Write ep03/storyboard.json. Kept as a script so the beats stay readable and diffable."""
import json, pathlib
B = []
def beat(id, chapter, scene, p, text, visual, say=None, sfx=None):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    if say: b["say"] = say
    if sfx: b["sfx"] = sfx
    B.append(b)

beat("b01", "", "scaling", {"modes": ["int"]},
     "The box says twelve threads. So I ran twelve copies of the same job at once, expecting something near twelve times the work of one. I got six point three.",
     "scaling curve for the integer job against the ideal line", sfx=[[0.85, "hit"]])
beat("b02", "", "scaling", {"modes": ["int", "vec"]},
     "Then I changed the job. Same laptop, same twelve copies, different arithmetic. This time twelve threads did the work of about three. Nothing is wrong with the laptop. The number on the box counts things that are not equal, and how unequal they are depends on what you ask them to do.",
     "second curve for the vector job, far below the first")
beat("b03", "", "title", {"title": ["Your laptop has two kinds of core.", "Does Linux use them well?"], "sub": "three workloads, twelve threads, every clock speed recorded"},
     "Your laptop has two kinds of core. Does Linux use them well?", "title card", sfx=[[0.1, "hit"]])
beat("b04", "The question", "bullets", {"head": "By the end you will be able to", "items": ["Find out which of your cores are which", "Measure the difference with one small program", "Read a scaling curve without being fooled"]},
     "By the end, you will be able to find out which of your own cores are which, measure the difference yourself with one small program, and read a scaling curve like that one without being fooled by it.",
     "three outcomes")

ch = "1 · What is in the chip"
beat("b05", ch, "chip", {},
     "This is an Intel Core i5-1235U. Intel's specification lists two performance cores and eight efficient cores, twelve threads in total. Each performance core presents two hardware threads to the operating system. Each efficient core presents one. Two times two, plus eight. Twelve.",
     "diagram: two large cores split in two, eight small cores", say="This is an Intel Core i5, twelve thirty-five U. Intel's specification lists two performance cores and eight efficient cores, twelve threads in total. Each performance core presents two hardware threads to the operating system. Each efficient core presents one. Two times two, plus eight. Twelve.")
beat("b06", ch, "terminal", {"label": "sysfs on this laptop", "big": True, "lines": ["$ cat /sys/devices/cpu_core/cpus", "0-3", "$ cat /sys/devices/cpu_atom/cpus", "4-11"], "hl": "0-3|4-11"},
     "Linux tells you which is which, if you ask. Two files list the processor numbers of each kind. On this machine, zero to three are the performance threads, and four to eleven are the efficient cores.",
     "the two sysfs files and their contents")
beat("b07", ch, "terminal", {"label": "sysfs on this laptop · paths shortened", "big": True, "lines": ["$ cat cpu0/cpufreq/cpuinfo_max_freq", "4400000", "$ cat cpu4/cpufreq/cpuinfo_max_freq", "3300000"], "hl": "4400000|3300000", "note": "kilohertz: 4.4 GHz and 3.3 GHz"},
     "And the system reports a different top clock speed for each. Four point four gigahertz for the performance cores. Three point three for the efficient ones. A third faster, on paper.",
     "maximum clock speed of CPU 0 and CPU 4")

ch = "2 · One simple job"
beat("b08", ch, "codehl", {"label": "work2.c · the integer job", "lines": ["uint64_t x = 88172645463325252ULL;", "for (uint64_t i = 0; i < 600000000ULL; i++) {", "    x ^= x << 13;", "    x ^= x >> 7;", "    x ^= x << 17;", "    sum += x & 0xff;", "}"], "hl": [2, 3, 4], "at": 0.3, "caption": "each step needs the result of the step before"},
     "Here is the first test. A fixed amount of integer arithmetic on one thread: shifts and exclusive-ors, each step needing the result of the one before. No memory traffic, and nothing a clever core can do ahead of time.",
     "the integer loop from work2.c")
beat("b08a", ch, "terminal", {"label": "pinning a program to one processor", "big": True, "lines": ["$ taskset -c 0 ./work2 int", "0.8548 s on cpu 0", "$ taskset -c 4 ./work2 int", "1.1002 s on cpu 4"], "hl": "0.8548 s|1.1002 s", "note": "output reformatted; the program prints seconds, cpu and a checksum"},
     "Pinning is one command. Taskset, a processor number, and then the program. The kernel keeps it on that processor and nowhere else. I did that for each of the twelve processors in turn, three runs each, and recorded the clock speed while each one ran.",
     "taskset on CPU 0 and CPU 4 with the measured times", say="Pinning is one command. Task set, a processor number, and then the program. The kernel keeps it on that processor and nowhere else. I did that for each of the twelve processors in turn, three runs each, and recorded the clock speed while each one ran.")
beat("b09", ch, "corebars", {"mode": "int", "big": "29% longer", "sub": "on an efficient core"},
     "On a performance core: zero point eight five seconds. On an efficient core: one point one. Twenty-nine percent longer.",
     "twelve bars, one per processor", sfx=[[0.72, "tick"]])
beat("b10", ch, "worktable", {"rows": ["int"], "foot": "33% faster clock, 29% faster result: per tick, the small core keeps up"},
     "Now compare that with the clocks. During these runs the performance cores sat at four point four gigahertz and the efficient cores at three point three. A clock that is thirty-three percent faster, for a result that is twenty-nine percent faster. Per tick of its clock, the small core did just as much of this work as the big one.",
     "time ratio beside clock ratio")

ch = "3 · Change the job"
beat("b11", ch, "worktable", {"rows": ["int", "mem"], "foot": "a job that mostly waits for memory: almost the same gap"},
     "A second job. This one follows pointers through a quarter of a gigabyte of memory in random order, so almost every step has to wait for memory. The efficient core is twenty-eight percent slower. Almost the same gap again.",
     "second row: the memory job")
beat("b12", ch, "codehl", {"label": "work2.c · the vector job", "lines": ["static void axpy(float *restrict y, const float *restrict x,", "                 float a, int n) {", "    for (int i = 0; i < n; i++)", "        y[i] = a * x[i] + y[i] * 0.5f;", "}"], "hl": [3], "at": 0.35, "caption": "gcc report: “loop vectorized using 32 byte vectors” · 8 numbers per instruction"},
     "A third job. Plain arithmetic on arrays of numbers: multiply, add, repeat. The compiler turns this loop into wide vector instructions that handle eight numbers at a time.",
     "the vector loop and the compiler's report")
beat("b13", ch, "corebars", {"mode": "vec", "max": 2.7, "big": "2.7× longer", "sub": "on an efficient core"},
     "On a performance core: zero point eight nine seconds. On an efficient core: two point four. Look at the shape: the four performance threads are short, and the eight efficient cores tower over them. Not twenty-nine percent slower. Two point seven times slower.",
     "twelve bars for the vector job", sfx=[[0.72, "hit"]])
beat("b14", ch, "worktable", {"rows": ["int", "mem", "vec"], "foot": "same two cores, same clocks: only the job changed"},
     "Same two cores. Nearly the same clocks. The gap went from under a third to nearly three times, only because the job changed. On vector arithmetic the big core does about twice the work per tick. So the question, how much slower is an efficient core, has no single answer.",
     "all three jobs side by side")
beat("b14a", ch, "statement", {"lines": ["Measured: times and clock speeds.", "Not measured: what happens", "inside each core."], "accent": [1, 2]},
     "I should be careful about why. I measured times and clock speeds. I did not measure what happens inside each core, so I am not going to tell you which part of the design is responsible. That would be a guess.",
     "what was and was not measured")

ch = "4 · What the scheduler does"
beat("b15", ch, "placement", {},
     "Given a faster core and a slower one, where does Linux put a single job? I ran the integer job twenty times without pinning it, and checked which processor it was on, a hundred times a second. Ninety-three percent of the time, it was on a performance thread.",
     "a dot hopping across twelve processors; the split of samples")
beat("b16", ch, "quote", {"lines": ["…better performance can be achieved", "by making the scheduler prefer to run tasks", "on the CPUs with higher max turbo frequencies."], "hl": [1], "src": "Linux kernel, arch/x86/kernel/itmt.c (GPL-2.0), header comment", "foot": "firmware on this laptop: performance level 56 for big cores, 33 for small"},
     "How does it know? The kernel source describes one mechanism: where some cores can reach a higher frequency than others, the scheduler is told to prefer the faster ones. And the firmware on this laptop advertises a performance level of fifty-six for the big cores and thirty-three for the small. I have not confirmed that this is the exact mechanism at work on this machine. It exists, and the behaviour matches.",
     "the kernel's own comment and the two firmware values")

ch = "5 · Company has a cost"
beat("b17", ch, "pairs", {"rows": ["alone_on_P", "two_P_cores"], "foot": "both cores busy: the clock fell from 4.4 to 4.0 GHz"},
     "Now two jobs at once. Alone on a performance core, the integer job takes zero point eight six seconds. Put a second copy on a different performance core, and each takes zero point nine four. They share no work at all. But look at the clock. With both cores busy, it fell from four point four gigahertz to four point zero.",
     "one copy alone against two copies on two cores, with clock speeds")
beat("b18", ch, "pairs", {"rows": ["alone_on_P", "two_P_cores", "same_P_core_two_threads"], "foot": "sharing one core cost this job about 1% more than sharing the chip"},
     "And the two hardware threads of a single core? Zero point nine five seconds each. For this job, sharing a core cost barely more than sharing the chip. That is a fact about this workload, not about hardware threads in general. I did not test a job that fills a whole core, and I would expect a very different number there.",
     "third row: two threads of one core")
beat("b18a", ch, "pairs", {"rows": ["alone_on_P", "two_P_cores", "same_P_core_two_threads", "two_E_cores"], "at": 0.1, "foot": "two efficient cores: 1.10 s each, the same as one alone, clock unchanged"},
     "For completeness: two copies on two efficient cores take one point one seconds each. That is the same as one copy alone on an efficient core, and their clock did not move. The small cores did not slow each other down.",
     "fourth row: two efficient cores")

ch = "6 · The curve"
beat("b19", ch, "scaling", {"modes": ["int"], "note": "with 12 copies: performance cores at 2.6 GHz, efficient cores at 2.4 GHz"},
     "Now the opening graph makes sense. Two copies give almost double. From there, each extra copy lands on a shared thread or an efficient core, and the clock keeps falling. With twelve copies running, the performance cores were at two point six gigahertz, not four point four. Twelve copies, six point three times the work.",
     "integer curve again, with the clock speeds at 12 copies")
beat("b20", ch, "scaling", {"modes": ["int", "mem", "vec"]},
     "The dotted line is what twelve equal threads would give. The memory job scales worse: four point three times. The vector job, worse again. Across three repeated runs, twelve copies delivered about three point two times the work of one. And in every one of those runs, ten copies did more work than twelve.",
     "all three curves", sfx=[[0.5, "tick"]])
beat("b21", ch, "statement", {"lines": ["Warm laptop: 12 copies = 2.4×", "After a minute's rest: 3.2×"], "accent": [0], "sub": "first run: clock at 1.6 GHz · temperature not recorded on that run"},
     "One thing I did not expect. The first time I ran the vector test, straight after the others, twelve copies managed only two point four times the work of one, with the clock down at one point six gigahertz. After a minute's rest, the same test gave three point two. On a thin laptop, the answer depends on how warm it already is.",
     "the first vector run against the rested runs")
beat("b21a", ch, "compare", {"left": {"head": "Tempting", "items": ["Size parallel jobs by thread count", "Trust one benchmark for every job", "Test on a laptop that is already warm"]}, "right": {"head": "Better", "items": ["Run your real job at 1, 2, 4, 8, 12", "Pin one copy to each kind of core", "Let the machine rest between runs"]}, "foot": "The label counts threads. Only a measurement counts work."},
     "So what do you do with this? If you choose how many parallel jobs to run, for a build, a test suite, a batch of anything, do not use the thread count. Run your real job with one, two, four, eight and twelve copies, and look where the curve bends. For the vector job here, the best setting was ten, not twelve. And let the machine cool between runs, or the last test pays for the first.",
     "what to do instead, side by side")

ch = "7 · What this does not show"
beat("b22", ch, "bullets", {"head": "Limits", "numbered": True, "items": ["One laptop chip, mains power, one kernel", "Three workloads; yours is a fourth", "Times and clocks measured, not causes"], "note": "memory-job scaling is from a single run"},
     "Three limits. This is one laptop chip, on mains power, on one kernel. Three workloads are three workloads, and yours is a fourth. And I measured times and clock speeds, not the cause inside the core. The method is the point. Pin it, time it, and believe your own numbers over the label.",
     "three limits")

ch = "What to remember"
beat("b23", ch, "bullets", {"head": "Three things", "numbered": True, "items": ["Threads are not equal units", "The scheduler sends a lone job to the fast cores", "How much slower a small core is depends on the job"]},
     "Three things. One: threads are not equal units. On this chip, twelve of them did the work of six, or four, or three, depending on the job. Two: the scheduler knows the difference, and sends a lone job to the fast cores. Three: how much slower a small core is depends on the job. Twenty-nine percent for one. Two point seven times for another.",
     "three numbered points")
beat("b24", ch, "terminal", {"label": "output shortened", "big": True, "lines": ["$ python3 cores2.py", "int  P 0.855 s   E 1.100 s", "mem  P 1.038 s   E 1.326 s", "vec  P 0.894 s   E 2.406 s"], "hl": "2.406 s"},
     "The program and the script that produced every number take about five minutes to run, and need nothing but a C compiler and Python. If your laptop has two kinds of core, I would like to know what it says.",
     "the command and its summary lines")
beat("b25", "", "endcard", {"next_label": "Next on Under Test", "next": ["One regular expression,", "one very large outage"]},
     "Thanks for watching. This is Under Test: real systems, measured. Next time: a single regular expression that caused a very large outage, reproduced on this laptop.",
     "end card with space for YouTube end-screen elements")

sb = {"episode": "ep03", "title": "Your laptop has two kinds of core. Does Linux use them well?", "voice": "af_heart", "lang": "en-us", "speed": 0.93, "gap": 0.6, "tail": 11, "beats": B}
pathlib.Path(__file__).with_name("storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(B), "beats", sum(len(b["text"].split()) for b in B), "words")
