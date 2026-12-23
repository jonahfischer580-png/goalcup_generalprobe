# Report on the rehearsal

All points of DONE are met, with one that could not be tested: frame rate on a graphics card, because this machine has none. `npm run accept`: 99 of 99 checks passed.

## Time and tokens per phase

Main model and helper model are added up. Input includes no cache. Details per model are in USAGE.md. Work after the last entry (this report, the final check) is not counted.

| Phase | Planned | Used | Messages | Input | Cache written | Cache read | Output |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 Research | 2 h | 9 min | 39 | 78 | 421,455 | 4,277,163 | 69,883 |
| A Hall and scroll | 4 h | 43 min | 21 | 41 | 157,696 | 5,321,317 | 110,165 |
| B Station 2 | 2.5 h | 25 min | 7 | 12 | 112,344 | 1,684,168 | 28,429 |
| C mooD test | 2 h | 24 min | 16 | 29 | 112,176 | 3,310,506 | 66,366 |
| D Polish | 1.5 h | 60 min | 47 | 84 | 281,761 | 10,360,799 | 51,899 |
| **Total** | 12 h | **2 h 40 min** | 130 | 244 | 1,085,432 | 24,953,953 | 326,742 |

The work took under a quarter of the time allowed. The extra time was not used up: work ended after five critique passes and a clean check, not at the 12-hour limit.

## What was built

| | Result | Limit |
|---|---|---|
| Hall | 10 stations of 8 to 25 parts on 15.2 × 8.6 m, 131 m² | |
| Station 2 in detail | 127 parts, 42,800 triangles, loaded near and freed far | 80+ parts |
| Heaviest view, desktop | about 152,000 triangles, 22 draw calls | 500,000 / 400 |
| Heaviest view, phone | about 150,000 triangles, 22 draw calls | 160,000 / 60 |
| Built page | 4.6 MB | |

## mooD

The game is C code compiled to 22.5 KB of RISC-V machine code. A processor emulator, written in C and compiled to WebAssembly (2.7 KB), runs it one instruction at a time.

| Browser on this machine, no graphics card | Pictures per second |
|---|---:|
| Chromium | 60 |
| WebKit | 53 to 59 |
| Firefox | 31 (20 to 31 over several runs) |

- One picture takes 1.1 to 2.2 million instructions. The emulator can do about 350 to 410 million per second in all three browsers, so the processor is not what holds Firefox back. The likely cause is drawing the page without a graphics card.
- **A full level** would need about 80 million instructions per second at 35 pictures and about 2 MB of memory instead of 512 KB. This is an estimate from the one-room game, not a measurement. The emulator has four to five times that in reserve here; a cheap phone was not tested.
- What is missing for a full level: a map format with rooms of different height, more enemy types, sound and saving.

## What went wrong

1. **The checks passed while the camera visibly jumped.** At the start of the loop and of the end view it snapped back and repeated its move. `accept` only looked at single stops. It now walks the journey in 13,000 steps and fails on any jump.
2. **The same walk found a rare crash** when the wafer arrived at a station with two stops.
3. **Firefox and WebKit failed at first.** Late scroll events left the picture one step behind, and the game reported ready before its first picture.
4. **I blamed the wrong part for the slow game in Firefox** and rewrote the emulator in WebAssembly. That made it about 2.5 times faster but hardly changed Firefox.
5. **Tablets and phones held sideways were broken** until pass 3, because the prompt and the checks name only one desktop and one phone size.
6. **Station 8 did not show what its text said.** The wafer was hidden and edge-on. Checks on framing and part counts cannot see this; only looking does.
7. **Frame rate of the 3D view is unknown.** Drawing on the processor reaches 1 to 9 pictures per second here, which says nothing about a real device.

## What to change in the prompt for the full build

1. **Require a run on real devices** with a graphics card: one laptop and one mid-range phone, with the frame rate written down. This is the largest open risk.
2. **Name four window sizes** instead of two: add tablet upright and phone sideways.
3. **Ask for a check of the movement**, not only of stops: "nothing visible may jump, at most 35 degrees per wheel notch".
4. **State the purpose of each view**: "the picture must show what the text says". Then a view that is framed correctly but shows the wrong thing counts as a fault.
5. **Set phases by result, not by hours.** All phases ended early. Better: "leave a phase after two passes in a row find nothing worth fixing".
6. **Raise the phone budget or split the hall.** The rough hall already uses 150,000 of 160,000 triangles. Ten detailed stations need a lighter hall for phones or loading by section.
7. **Plan station detail one by one.** Station 2 took 25 minutes and 28,000 output tokens. Nine more of the same kind would be about 4 hours and 250,000 output tokens, if they go equally well.
8. **Say how STEP files should be stored.** They take 44 MB for the rough hall and one detailed station. For ten detailed ones, use Git LFS or a release download.
