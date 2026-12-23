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
| A Hall and scroll | 4 h | 16:59 | |
| B Station 2 | 2.5 h | | |
| C mooD test | 2 h | | |
| D Polish | 1.5 h | | |

## Gap list
(updated before each phase)

## Critique passes
