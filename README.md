# Sand to mooD (rehearsal)

A scroll-driven 3D website about a model factory that turns sand into chips in ten stations on 131 m². The camera follows one wafer through the line. At the end of the page a virtual monitor runs mooD, a small original shooter, as machine code on an emulated RISC-V processor.

## Open it locally

You need [Node.js](https://nodejs.org) 22 or newer. In the project folder:

```bash
npm install
```

```bash
npm run build
```

```bash
npm run preview
```

Then open the address it prints, normally http://localhost:4173. Opening `index.html` directly from disk does not work, because browsers do not load the models that way. `npm run dev` starts a version that updates while you edit.

Controls in the game: Enter starts, arrow keys move and turn, A and D sidestep, Space fires, Esc gives the keys back to the page. On a touch screen, buttons appear.

## Check it

```bash
npx playwright install chromium firefox webkit
```

```bash
npm run build && npm run accept
```

`accept` opens the page in Chromium, Firefox and WebKit, scrolls through it and back, counts parts and triangles, checks that nothing jumps and has an automated player win the game. It takes about five minutes. Firefox needs a screen; on a server use `xvfb`.

`node tools/cpu-test.mjs` compares the emulated processor with exact arithmetic, instruction by instruction.

## Where things are

| Folder | Content |
|---|---|
| `cad/` | All machines as parametric CAD in Python (CadQuery), layout, light baking |
| `step/` | The same models as STEP files, one per station, plus the detailed crystal puller |
| `public/models/` | Compressed GLB files and baked light, used by the page |
| `src/` | The page: journey, camera, materials, monitor |
| `game/` | mooD and the processor, both in C |
| `tools/` | Acceptance check and screenshot tools |

The built models are included, so CAD tools are only needed to change them: Python with `cadquery`, `xatlas`, `embreex`, `numpy`, `scipy` and `pillow`, then `PYTHON=python3 ./build.sh hall`, `./build.sh detail` and `./build.sh step`. `game/build.sh` rebuilds the game with clang.

## More

[RESEARCH.md](RESEARCH.md) sources and dimensions, [PLAN.md](PLAN.md) decisions and critique passes, [USAGE.md](USAGE.md) tokens per phase, [REPORT.md](REPORT.md) what was learned.

This is a model factory. Real chip production spreads these steps over separate plants. All machines are original designs. License: [MIT](LICENSE). The typeface Archivo is under the SIL Open Font License.
