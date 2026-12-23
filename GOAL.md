Rehearsal for "Sand to mooD", an English scroll-driven 3D website about a complete, compact line that makes chips from scratch in one small building. Build only what is listed; it tests look, method, pace and cost for a later full build. Finished only when all of DONE is proven by output shown here.

HALL
All 10 stations, rough, 8-25 parts each: 1 sand to pure silicon; 2 crystal pulling; 3 wafer sawing and polishing; 4 thin-film deposition; 5 resist coating; 6 exposure; 7 develop and etch; 8 doping; 9 metal wiring and polishing; 10 test, dice, package.
Layout: a U with a loop, as wafers repeat 4-9 many times. As small as plausible: plan machine sizes, wafer transport, clean zones, power, gas, water, exhaust; state floor area. Call it a model factory; real steps happen in separate plants.

STATION 2 IN DETAIL
A crystal puller, 80+ parts, that opens to show the crystal growing from the melt, then closes. It loads only when near and is freed after; the hall uses a simple version.
All models: parametric CAD in code, exported as STEP and compressed GLB. Original designs, no logos, one real high-tech style.

SCROLL
Start: the whole hall, no roof, all stations recognizable. The camera flies to station 1, then follows one wafer through all, and zooms out to the whole line. Scrolling back reverses all. 2-3 plain sentences per station. Phone: hall turned 90 degrees; opened parts stay centered, in frame, clear of text; metal stays brushed, shadows baked.

MOOD TEST
Below the hall, a virtual monitor runs a small original 90s-style shooter (nothing taken from Doom) on a small CPU emulated in-browser: one room, one enemy type, win and lose, keyboard and touch. The game must really run as code on that CPU. Report its frame rate and what a full level would need.

PACE
You have 12 hours: never rush, finishing early earns nothing. Log start and end of each phase. Windows are generous guides, not deadlines. Never skip research, checks or a second look. Leave a phase only after viewing it closely and fixing what you found.

ORDER (the page always runs)
0. RESEARCH.md, thorough, up to 2 h, no product code: per station function, parts, dimensions, 2+ sources; layout; tools; triangle budget; risks. Mark confirmed or assumed.
A. Hall and full scroll: 4 h. B. Station 2: 2.5 h. C. mooD test: 2 h. D. Polish the weakest, repeat: 1.5 h.

RULES
Save this prompt verbatim as GOAL.md. Reread it and PLAN.md before each phase and after context summaries; list gaps. Never ask; decide. Give simple jobs to Sonnet subagents; check them. This machine is temporary: commit and push to your working branch after every step, STEP files only at the end. Do not merge, open a pull request or publish. Fix the checks before phase B; never weaken them. View screenshots of each station, desktop and phone; fix what looks cheap.
Cost: usage.py sums this session's .jsonl logs under ~/.claude/projects, subagents included: each message id once (last entry), skip entries without id or model; input, cache write 5m and 1h, cache read, output per model. Append totals and time to USAGE.md after every phase. Never commit logs.

DONE
1. `npm run build` and `npm run accept` exit 0, results printed.
2. accept proves: 10 stations, part counts, all 10 visible at 1440x900 at the start, parts return within 0.1 mm, station 2 detail freed when far, an automated run wins the mooD room, no console errors in Chromium, Firefox and WebKit.
3. Every view under 500k triangles and 400 draw calls, on phones 160k and 60; 50+ fps if there is a GPU.
4. 2+ critique passes in PLAN.md, each fixing 5 weak points.
5. All pushed, with README (how to open it locally), MIT LICENSE and REPORT.md: time and tokens per phase, what went wrong, what to change in the prompt for the full build.
Or stop after 12 hours, page working and pushed.
