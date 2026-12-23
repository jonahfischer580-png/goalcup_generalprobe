# PLAN

Goal: see GOAL.md. Facts: see RESEARCH.md. Times are UTC, start 2026-12-23 16:50, hard stop 2026-12-24 04:50.

## Concept
A bright, precise architectural model of a tiny chip line. Warm white panels, brushed steel, graphite, one signal colour (melt orange). Resist and exposure stand in yellow light. The page is light like a museum plinth and turns dark for the mooD monitor.

## Structure
- `cad/` CadQuery sources, one file per station, `build.py` makes GLB, STEP, light maps and `manifest.json`
- `src/` page: `scene`, `scroll path`, `station 2 detail loader`, `cpu` (RV32IM emulator), `monitor`
- `game/` C source of the shooter, compiled to a RISC-V binary
- `tools/accept.mjs` all checks; `usage.py` cost

## Phases
| Phase | Window | Start | End |
|---|---|---|---|
| 0 Research | 2 h | 16:50 | 16:59 |
| A Hall and scroll | 4 h | 16:59 | 17:42 |
| B Station 2 | 2.5 h | 17:42 | 18:06 |
| C mooD test | 2 h | 18:06 | 18:30 |
| D Polish | 1.5 h | 18:30 | 19:30 |

## Gap list
**Before phase A** (GOAL.md reread): nothing built; decide framing so opened parts stay clear of text; decide draw-call method.
**Before phase B** (GOAL.md and PLAN.md reread): hall, scroll, phone view, baked light and acceptance script exist. Missing: detailed puller with load/free, STEP export, the game, Firefox/WebKit runs, README, LICENSE, REPORT, critique passes. Known weak: large blank panels, front row shows its back at the start, wafer small in the frame.
**Before phase C** (GOAL.md and PLAN.md reread): detailed puller has 127 parts, opens, grows, closes, is freed. Acceptance on Chromium desktop and phone passes for everything built. Missing: the game and its monitor, STEP export, Firefox/WebKit runs, README, LICENSE, REPORT, critique passes. Known weak: same as before phase B, plus the heater reads as flat orange.
**Before phase D** (GOAL.md and PLAN.md reread): the game runs as RISC-V code in three browsers, can be won and lost, keyboard and touch work. Missing: critique passes, STEP export, README, LICENSE, REPORT.

## Critique passes

**Pass 1** (all stations viewed on desktop and phone, after phase C)
| # | Weak point | Fix |
|---|---|---|
| 1 | The glow behind the monitor made the phone page wider than the screen; the Play button was cut off | section clips its overflow; all phone views fit again |
| 2 | Floor numbers 7 to 10 hidden behind the front machines at the start | numbers and arrows moved into the aisle |
| 3 | Large blank panels looked like plain boxes (3, 4, 7, 8, 9, 10) | panel frames, seams and service slots cut into the CAD parts; real window openings in the hoods of 3 and 10 |
| 4 | Station 6: the wafer rail ran right across the wafer | camera higher, wafer and rail apart |
| 5 | Station 8: a tall grey lock hid the chamber, beam hardly visible | lock lowered, chamber opening larger, beam thicker and up to the wafer |
| 6 | mooD: red flash and lose screen unreadable, first view was a dark wall | weaker red, darkened background, start in front of the yellow window |

**Pass 2** (same views again, looking at what the wafer does and at transitions)
| # | Weak point | Fix |
|---|---|---|
| 1 | The wafer was nearly always in flight, hardly ever seen being worked on | 60 % more time at the work points, longer rests at each one |
| 2 | Station 8 did not show what its text says; wafer edge-on and hidden | view along the beam, lid with side wall and oven fold open, wafer turned to the camera, low gas cabinet |
| 3 | Number plates on the phone covered the machines | plates sit on the outer edges of the hall |
| 4 | Heater and coils were one flat orange | glow depends on the viewing angle and fades to dark red at the ends |
| 5 | Text cards slid under the page header while fading | cards stand still until they are gone |
| 6 | Hard dark patch on the ground beside the hall (station 6) | softer, lighter shadow |
| 7 | Polished wafer hidden behind the saw at station 3 | polishing point moved to the visible side of the pad |


**Pass 3** (window sizes not looked at before: tablet, phone sideways, small laptop, large monitor)
| # | Weak point | Fix |
|---|---|---|
| 1 | Tablet upright: title ran into the text, machines squeezed into a strip | upright screens of any size use the phone arrangement, with larger type |
| 2 | Phone sideways: card number over the logo, text cut off, number plates on a heap | own compact arrangement, plates without words |
| 3 | Phone sideways: picture tiny and controls out of view in mooD | picture fills the height, thumbs left and right of it |
| 4 | Large monitor: small type in a huge picture | larger type, card and plates from 1800 px |
| 5 | Header height was a fixed number in the camera maths | measured from the page |

**Pass 4** (the movement itself, measured in 13,000 small steps)
| # | Weak point | Fix |
|---|---|---|
| 1 | Camera snapped back and repeated its move at the start of the loop and of the end view | one move per border, running from one section into the next |
| 2 | Half turn from station 6 to 7 took half a screen of scrolling, about 56 degrees per wheel notch | longer sections and longer moves, at most 29 degrees |
| 3 | Zoom out at the end was hurried | runs over 1.7 screens |
| 4 | Text cards popped in at 77 % | fade from zero |
| 5 | A rounding error could stop the picture just when the wafer arrived at a station with two stops | clamped; `accept` now walks the whole journey and fails on any jump |

**Pass 5** (close views at full resolution)
| # | Weak point | Fix |
|---|---|---|
| 1 | Glowing rods, coils and lamps were one flat orange without shape | dark red rim, yellower core, no daylight on top |
| 2 | Every operator screen showed the same bar pattern | title bar, curve and levels, different at each station |
| 3 | Station 6: grey slab on the empty ground beside the hall | shadow outside the hall much lighter |
| 4 | Station 6: the open door stood in front as a large blank wall | view turned so that the door is seen edge-on |
| 5 | Water tanks had visible corners | finer curves for these parts |
