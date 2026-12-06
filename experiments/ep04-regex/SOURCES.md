# Episode 4 source notes (read 2026-11-15)

Cloudflare, "Details of the Cloudflare outage on July 2, 2019", published 2019-07-12:
https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/

Extracted through a page-reading tool (a summary, NOT yet checked word for word against the page; do that
before anything is quoted on screen):
- Critical fragment analysed in the post: `.*(?:.*=.*)`, simplified to `.*.*=.*`.
- Timeline (UTC): 13:31 change merged; 13:37 build and tests passed; 13:42 deployed; 14:00 WAF identified;
  14:02 global terminate proposed; 14:07 WAF terminated globally; 14:09 traffic and CPU back to normal;
  14:52 WAF re-enabled.
- 27 minutes; traffic dropped by 80%.
- The WAF used PCRE; the engine backtracks; a CPU-use protection had been removed by mistake in a refactoring
  weeks earlier; planned move to the re2 or Rust regex engine, "which both have run-time guarantees".
- Appendix step counts (their debugger, their engine): x=x 23; x=xx 33; x=xxx 45; 20 x's after the = : 555;
  20 x's with no "x=" : 4,067.

## Our measurements (regex.py, 2026-11-15; `results.json`)
- Fragment `.*.*=.*`, unanchored search, input of n x's with no `=` (cannot match):
  backtracking matcher steps grow with exponent 2.93 (n=80: 374,085; n=160: 2,860,165; n=320: 22,360,325);
  state-set matcher grows with exponent 0.99 (n=320: 3,213 steps).
- Python's built-in `re` (a backtracking engine) on the same fragment and input: time grows with exponent 2.95
  (n=1000: 0.13 s; n=2000: 0.99 s).
- So this fragment is cubic, not exponential. A genuinely exponential pattern for contrast, `(x+x+)+y` on n x's:
  steps roughly quadruple for every 2 extra characters (n=18: 2,097,073; the state-set matcher: 161).
- Both matchers agree with Python's `re` on 60 small pattern/input cases (sanity check in the script).
- Our step counts differ from the report's (their debugger, PCRE); do not present them as the same thing.
- To do before scripting: read the report word for word (what it says about the growth rate); time the full
  published pattern; decide the thesis wording. Do not call the fragment "exponential".
