# RESEARCH: Sand to mooD rehearsal

Written in phase 0, before any product code. **C** = confirmed by a cited source. **A** = assumed (my estimate).
Search and reading were done on 2026-12-23. Station chapters 1, 3-10 and utilities were gathered by two Sonnet subagents and then checked.

## 1. Decisions that follow from the research

| Question | Decision | Why |
|---|---|---|
| Wafer size | **150 mm** | Tools at US university fabs handle 150 mm (C, [MIT](https://usmicroelectronics.mit.edu/?p=120)). Half-inch "Minimal Fab" tools are far smaller, 294 x 450 x 1440 mm each (C, [Aerosol Research 2016](https://www.jstage.jst.go.jp/article/jar/31/2/31_81/_article), [Yokogawa](https://www.yokogawa.com/us/industries/semiconductor/minimal-fab/)), but a 12.5 mm wafer cannot be followed by eye. |
| Is one building real? | **No, call it a model factory** | Pure silicon, crystals, wafers, chips and packages come from separate plants. Even the smallest known full wafer line (Minimal Fab) starts from finished wafers (C, same sources). The site says so. |
| Loop count | **about 11 passes** | A plain one-poly one-metal CMOS process used eleven photomasks (C, [US5032530](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5032530)); a Stanford student NMOS process used six (C, [EE412](https://snfguide.stanford.edu/files/sections/diplayfiles/ee412_project_report.pdf)); modern CMOS 25 or more (C, [KMITL lecture](https://www.ami.kmitl.ac.th/wp-content/uploads/2018/02/12026118_Lecture5.pdf)). |
| Not every pass visits every station | say it plainly | One pass either etches or implants (A, standard process knowledge). |

## 2. Station 2 in depth: Czochralski crystal puller

**Function (C):** Pure silicon is melted in a quartz crucible under argon with a resistance heater, a rotating seed touches the melt at about 1412 degC, a slight temperature drop starts the crystal ([PVA TePla](https://www.pvatepla.com/products-technologies/crystal-growth/czochralski-process/)). First the seed is pulled fast to a neck a few mm thick (Dash process, no dislocations), then slower so the shoulder widens, then the body at constant diameter, then an end cone to avoid thermal shock ([Uni Kiel](https://www.tf.uni-kiel.de/matwis/amat/semitech_en/kap_4/illustr/i4_1_5.html)). Pull rate usually a few mm/min ([Uni Kiel](https://www.tf.uni-kiel.de/matwis/amat/semitech_en/kap_4/backbone/r4_1_3.html)). Note: the first Kiel page says "mm/second"; that is a slip, mm/min is right. Seed and crucible turn in opposite directions; example pressure 4 kPa ([US11401626](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11401626)).

**Real machines used as size anchors**

| | PVA CGS-Lab (C) | Kayex CG3000 (C, dealer) | PVA EKZ 2700 (C, dealer) | **Our puller** |
|---|---|---|---|---|
| Crystal | 100 x 300 mm | 125 mm, up to 1320 long | 230 x 2500 mm | **150 x 420 mm body (A)** |
| Crucible | 254 mm | 14 x 10 in | 559 x 390 mm | **14 in = 356 mm, 250 high** |
| Charge | 5 kg | not found | 150 kg | **about 28 kg (A)** |
| Main chamber | d 590 x 1000 | d 762 inside | d 884 x 1450 | **d 800 x 900 (A)** |
| Throat | not found | 178 mm | not found | **190 mm (A)** |
| Overall W x D x H | 4500 x 2100 x 3400 with cabinets | not found | 3600 x 4500 x 9200 | **1700 x 1900 x 4300 (A)** |
| Power | up to 50 kW | not found | up to 220 kVA | **75 kW (A)** |
| Water / argon | 120 / 100 l/min | not found | 180 / 100 l/min | **120 / 60 l/min (A)** |

Sources: [CGS-Lab brochure](https://www.pvatepla-cgs.com/fileadmin/user_upload/CGS/Mediathek/crystal-growing-system-lab-en.pdf), [CG3000 listing](https://caeonline.com/buy/crystal-growing-sawing-slicing/kayex-hamco-cg-3000/9227920), [EKZ 2700 listing](https://ckto-promproekt.ru/%D0%BE%D0%B1%D0%BE%D1%80%D1%83%D0%B4%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5-2/%D1%80%D0%BE%D1%81%D1%82-%D1%81%D0%BB%D0%B8%D1%82%D0%BA%D0%BE%D0%B2-2/pva-tepla/pva-tepla-ekz-2700/). A 150 mm x 1 m, 30 kg crystal class was shown on a modified CG2000 around 1981 (C, [JPL/NASA](https://ntrs.nasa.gov/api/citations/19820024987/downloads/19820024987.pdf)).

Check of the numbers: a 150 mm body of 420 mm weighs pi/4 x 15^2 x 42 x 2.33 g = 17.3 kg, plus cones about 2 kg, plus 15-25 % left in the crucible: 28 kg charge is consistent. At 1.2 mm/min the body takes about 6 h; with melting, necking and cooling the run takes about a day (A).

**Hot zone parts (C):** quartz crucible, graphite susceptor, meandering graphite heater around it, insulation cylinder, heat shield above the melt, pedestal on a rotating lower shaft, seed holder on shaft or cable, water-cooled steel lower and upper chamber, isolation valve between them, vacuum pipe, pyrometer window, operator and camera window ([US6146459](https://patents.google.com/patent/US6146459A/en), [US20160083864](https://patents.google.com/patent/US20160083864), [US10982350](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10982350), [InTech chapter](https://cdn.intechopen.com/pdfs/26201/InTech-Defect_engineering_during_czochralski_crystal_growth_and_silicon_wafer_manufacturing.pdf)). Electrodes, spill tray and bolt counts are A.

**Planned part list, 80+ separate solids:** base frame 6, lift columns and carriages 8, lower chamber (base plate, two half shells, flanges, cooling ribs) 12, dome and throat 6, isolation valve 5, pull chamber with door 7, pull head (cable drum, two motors, bellows, slip ring, cover) 8, hot zone (crucible, susceptor segments, heater, 2 electrodes, insulation halves, heat shield, spill tray, pedestal) 14, crucible drive 7, vacuum line and argon line 9, windows, camera, pyrometer 6, console and power cabinet 6, melt, seed, chuck, cable, crystal 5. Sum 99.

**Opening:** real pullers lift the upper chamber and swing it aside. Ours is a model: the two front half shells swing out like doors, the insulation splits, the dome lifts. Nobody could open a real one while it is hot. The site says that.

## 3. Layout of the model factory

Building **15.2 x 8.6 m = 131 m2** gross, one floor, no roof in the view. For comparison, real 200 mm lines use 750 m2 of class 10 plus 930 m2 of class 100 (C, [MIT Lincoln Lab](https://www.ll.mit.edu/mission/electronics/ML/microelectronics-lab.html)) or 1,500 m2 (C, [Fraunhofer IPMS](https://www.ipms.fraunhofer.de/en/cleanrooms/mems-technologies-dresden/200-mm-cleanroom-infrastructure.html)). 131 m2 is a model, not an engineering proposal (A).

Plan (x to the right, z towards the viewer, metres). The U lies on its side and opens to the left; its bend is the loop.

```
z 0.0  +---------------- back chase 0.7 m: gas, exhaust, power ---------------------+
z 0.7  | 1 SAND TO SILICON | 2 PULLER | 3 SAW+POLISH || 4 FURNACE | 5 RESIST | 6 EXPOSE |
z 3.0  | ====rail====>====>====>====>====>====>===||=>=+=========>=========>====+     |
       |        clean aisle 2.8 m                 ||  ^      loop, ~11 passes   v     |
z 5.8  | <===============<==============<=========||==+====<=========<==========+     |
       | UTILITIES |  10 TEST, DICE, PACKAGE      ||  9 METAL+CMP | 8 DOPING | 7 ETCH |
z 7.9  +---------------- front chase 0.7 m: water, drain, compressed air -----------+
       x 0.3      3.2                          7.4 8.3                              15.2
```

| Station | Machine box W x D x H (m) | Size anchor | Power kW (A) | Needs (A) |
|---|---|---|---|---|
| 1 | 3.4 x 2.1 x 3.4 | none; real furnaces and columns are 10 to 20 m tall (C), strongly shrunk | 250 | hydrogen, HCl, cooling water, scrubbed exhaust |
| 2 | 1.7 x 1.9 x 4.3 | between CGS-Lab and EKZ 2700 | 75 | argon, cooling water, vacuum |
| 3 | 2.8 x 1.9 x 2.2 | saw 1.95 x 2.6 x 2.7 (C) reduced; polisher 1.1 x 1.15 x 1.88 (C) | 55 | water, slurry, drain |
| 4 | 2.2 x 1.3 x 2.2 | real tube stacks about 4.5 m long (A); shortened | 50 | oxygen, silane, nitrogen, heat exhaust |
| 5 | 1.8 x 1.05 x 2.1 | EVG120, under 1.9 m2 (C) | 12 | nitrogen, vacuum, solvent exhaust |
| 6 | 1.44 x 2.29 x 2.1 | Nikon NES2W, same size (C) | 8 | clean air, vacuum, cooling water |
| 7 | 1.9 x 1.2 x 1.8 | AD12 1.2 x 0.8 (C, snippet); etcher 1.0 x 1.2 (A) | 12 | fluorine gases, developer, water, toxic exhaust |
| 8 | 2.6 x 2.0 x 2.1 | real medium-current tool 5.8 x 2.9 (C, listing); shrunk to a research layout | 38 | dopant gases, cooling water, toxic exhaust |
| 9 | 2.4 x 1.15 x 1.9 | Lesker PVD 75 1.19 x 0.89 x 1.91 (C, datasheet re-read); POLI-500 1.1 x 1.15 x 1.88 (C) | 14 | argon, water, slurry |
| 10 | 3.9 x 1.1 x 1.8 | UF200 1.09 x 1.10 x 0.89; DAD3350 0.9 x 1.05 x 1.8; HB16 0.68 x 0.64 x 0.49; sf40 1.2 x 1.1 x 1.82 (all C) | 19 | water, compressed air, fume exhaust |
| Utilities | 2.7 x 2.1 x 2.4 | scrubber 1.5 x 1.53 x 2.4 (C); gas cabinet 0.61 x 0.48 x 1.83 (C) | 60 + air handling 80 | |

Sum about **670 kW connected (A)**. More than a third is station 1, which no chip plant contains.

* **Transport:** a bench-height rail with one shuttle carrying one wafer in a clear box (A). Real small fabs carry 25-wafer cassettes by hand or cart; SMIF pods measure 283 x 292 x 254 mm (C, [Entegris](https://www.entegris.com/content/dam/product-assets/a200wafersmifpods/datasheet-a200-wafer-smif-pods-7679.pdf)).
* **Clean zones:** stations 1-3 and 10 ISO 7, 4 and 7-9 ISO 6, 5-6 ISO 5 with yellow light (levels A; litho light must block below 470 nm, C, [ASU guide](https://www.asu.edu/fm/documents/project_guidelines/Semiconductor-Cleanroom-Facility-Guidelines.pdf)). Glass partition between 3 and 4.
* **Air:** fan filter units in the removed ceiling blow down, air returns through the chases behind the machines (bay and chase principle C, ASU and [MIT.nano](https://mitnano.mit.edu/node/529)).
* **Media:** back chase carries gases, power and the exhaust duct; front chase water, drain, compressed air. The two are split so water never runs above gas or power (A).

## 4. Tools checked on this machine

| Need | Choice | Test done here |
|---|---|---|
| CAD in code | CadQuery 2.8 (OpenCascade), writes STEP with names and colours | box with chamfers and hole: tessellated and STEP written in 0.06 s |
| GLB compression | glTF-Transform with meshopt, decoder inside three.js | version 4.5.1 available |
| Baked shadows | xatlas for UVs, Embree (embreex) for rays, own Python baker | both install |
| Web | three.js 0.188, Vite 8 | available |
| CPU for the game | RISC-V RV32IM, game in C, clang 18 + lld | `riscv32` target builds an ELF here |
| Browsers | Playwright 1.63: Chromium 159, Firefox 155, WebKit 26.6 | WebGL2 works in all three; Firefox only with `webgl.force-enabled` under xvfb |
| GPU | none, SwiftShader and llvmpipe | frame rate on real GPUs cannot be measured here |

Interpreter speed: caching decoded instructions is the known route to fast emulators in JavaScript (C, [8bitworkshop](https://8bitworkshop.com/docs/posts/2021/webassembly-vs-javascript-emulator-performance.html)). References for a full level: Doom's first map has 486 linedefs, 88 sectors, 143 things (C, [Doom Wiki](https://doomwiki.org/wiki/List_of_stock_level_statistics)); Doom reached 15-20 fps on a 100-125 MHz student RISC-V core (C, [Hackster](https://www.hackster.io/news/armaan-gomes-and-friends-deliver-playable-doom-on-a-whole-new-platform-a-custom-risc-v-cpu-811757ad0c1f.amp)); 8.1 fps on a 486-25 laptop (C as one forum post, [VOGONS](https://www.vogons.org/viewtopic.php?p=780322)).

## 5. Triangle and draw-call budget

| Item | Triangles | Draw calls |
|---|---:|---:|
| 10 hall stations, 5-7k each | 60k | 10 solid + 10 glass at most |
| Building, pipes, rail, utilities | 20k | 4 |
| Traveller (sand, chunks, crystal, wafer, chips) | 5k | 3 |
| Station 2 in detail | 60k | 4 |
| **Worst view** | **about 145k** | **about 32** |
| Limit phone / desktop | 160k / 500k | 60 / 400 |

How: every CAD part stays a named node in the GLB, but at load time all parts of a station are joined into one mesh whose vertices know their part number; a small matrix table moves the parts. One draw call per station, any part can still move. General advice for low-end phones is 100-200 draw calls (C, [PlayCanvas](https://developer.playcanvas.com/user-manual/optimization/guidelines/)), so 60 is strict but fine.

## 6. Risks

| Risk | Answer |
|---|---|
| CAD boxes look cheap | chamfers everywhere, baked light, real brushed-metal shader, seams, panel gaps |
| 150 mm wafer too small to follow | shuttle with orange ring, camera close, stations open to show it |
| Front row turns its back at the start | camera looks steeply down, machines have open tops and marked floors; test counts visible pixels per station |
| Hall squeezed on phones | hall turned 90 degrees, text at the bottom, picture shifted up |
| Lightmap seams | padded atlas, bake at double size, view every station |
| Emulator too slow on weak phones | small frame buffer, speed measured and shown |
| Losing the machine | push after every step |
| Agents repeat unverified numbers | everything not read in a source is marked A; "snippet" means seen only in search results |

## 7. Second look: what I corrected or do not trust

* Kiel page: "mm/second" for body growth is an error in the source; mm/min used.
* Station 1 note in the annex says the study deck names tungsten seed rods; thin silicon rods are usual. The site only says "hot silicon rods".
* The Takatori sheet prints 1,954 x 2,745 x 2,632; the axis order is not stated, so depth and height may be swapped.
* Lesker PVD 75 and Takatori sheets were re-read by me and match. The EVG120 page confirms "under 1.9 m2".
* The implanter, the tube furnace and all of station 1 are much smaller than anything on the market. The site calls the hall a model factory.
* The wet bench is left out: only one source and not on the station list.

---

# Annex A: stations 1, 3, 4, 5, 6

Key: **C** = CONFIRMED (linked source says so). **A** = ASSUMED (my estimate). Part lists: every shape, size and part choice is **A** unless tagged C. Sizes in mm; D = diameter, H = height. "(snippet)" = seen only in search results, page not opened. Function sentences are general textbook knowledge unless tagged.

## 1. Sand to pure silicon
**Function.** An electric furnace strips the oxygen from quartz using carbon, leaving impure silicon. That silicon is turned into a liquid chemical (trichlorosilane, TCS), which is purified by repeated boiling and condensing. Hot silicon rods then pull ultra-pure silicon back out of the gas. (Note: feedstock is lump quartz, not beach sand, **A**.)
This is a plant, not a small-line tool; model it as a scaled backdrop.

**Parts, arc furnace (SAF):** furnace shell (steel cylinder D7000 x 3500); refractory lining (ring 800 thick); crucible cavity (D5000); 3 carbon electrodes (cylinders D1200 x 3000; large furnaces about 1500 D, **C** (snippet) [NTNU](https://ntnu.no/trykk/publikasjoner/Silicon%20for%20the%20chemical%20and%20solar%20industry%20XIII/HTML/files/assets/basic-html/page-72.html), link 404'd on direct fetch); electrode clamps (collars D1600); water-cooled hood (cone D7500 x 2500); raw-material bins (boxes 2000); feed chutes (tubes D400); tap hole and spout (600); ladle (bucket D1500); off-gas duct (D1500); 3 transformers (boxes 2500 x 2000 x 3000).
**Parts, FBR + distillation + CVD:** fluidised-bed reactor (vertical vessel D1500 x 8000); gas distributor cone (D1500 x 800); cyclone (cone D800 x 2000); condenser (horizontal cylinder D800 x 3000); columns (D2400 x 21000 and 17000, **C**); reboilers (D1000 x 3000); storage tanks (D2500 x 4000); CVD base plate (disc D2000); bell jar (domed double-wall steel cylinder D1800 x 2500); U-rods (two legs plus bridge, leg 2000-2500, D8 growing to 150); electrodes/chucks (D100 x 150); sight glass (D150); power supply cabinets (2000 x 800 x 2200).

**Footprint / power / utilities.**
- SAF cell 15000 x 15000 x 15000, 10-25 MW (**A**). Energy 11-13 MWh per tonne of metal (**C**, snippet, [NTNU proceedings search set](https://www.ntnu.edu/documents/1284051995/0/2018_Silicon%2Bfor%2Bthe%2Bchemical%2Band%2Bsolar%2Bindustry%2BXIV.pdf/80cfab09-e51f-f25a-4184-e3bb970317cb?t=1745837860749)). Needs cooling water, off-gas filtering (**A**).
- Columns: three main ones 70, 70, 55 ft tall x 8 ft D (21.3, 21.3, 16.8 m x 2.4 m), 24/24/20 sieve trays; recovery columns 55 ft x 8 ft and 40 ft x 6.5 ft (**C**, a design-study deck for one plant, [AIChE](https://www.aiche.org/sites/default/files/community/278666/aiche-community-site-newsletter/541841/aiche24feb2022presentation2.pdf)).
- CVD reactor: base plate about 1-3 m D, bell jar 1.5-3.5 m high (**C**, snippet, [US9394606](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9394606)); power about 45 kWh/kg Si (**C**, AIChE above). Model cell 3000 x 3000 x 4500, 1-3 MW (**A**).
- Gases/utilities: HCl, H2, TCS, N2 purge, cooling water, chlorosilane scrubber (need list **A**; HCl feed and H2+TCS feed **C**, sources below).

**Process.** SAF hot zone about 1300-2000 C (**C**, snippet, [Springer](https://link.springer.com/article/10.1007/s11663-011-9529-y)). Si + HCl in fluidised bed at 290-400 C (**C**, snippet, [TCS patent search set, US9643851](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9643851); exact patent for the figure not verified). TCS boils at 31.8 C (**A**). CVD rods about 1100 C, inverted-U rods, up to 180 mm ingot D (**C**, AIChE above; that deck calls the seed rods tungsten, whereas silicon slim rods are usual, **A**). Deposition run 3-5 days (**A**).

## 3. Wafer sawing and polishing
**Function.** A web of fine moving wire slices a silicon crystal into many thin discs at once. The edges are rounded so they do not chip, and both faces are ground flat. Polishing with a fine chemical slurry then makes the surface mirror-smooth.

**Parts:** saw frame (box 2200 x 3900 x 3000); wire guide rollers x2-3 (grooved cylinders D180 x 300, **C** Takatori); wire web (thin sheet 450 x 300; roller spacing 450 **C**); ingot (cylinder D200 x 400); ingot table/feed slide (plate 500 x 300); wire supply and take-up spools (D300 x 250); tension dancer arms (pulleys D120); slurry/coolant tank (box 900 x 700 x 600); edge grinder cabinet (2115 x 1410 x 2000, **C**); grinding wheel (disc D200-202 x 20, **C**); vacuum chuck (D150); 4 cassettes (boxes 250 x 250 x 250; count 4 **C**); lapper lower and upper plates (rings OD1125, ID393 x 50, **C** [used listing](https://caeonline.com/buy/wafer-grinding-lapping-polishing/speedfam-dsm-16b-5l/9276479), snippet); 5 wafer carriers (toothed discs D400); polisher platen (disc D508, **C** POLI-500, snippet); polishing head (cylinder D250 x 150); slurry arm (tube D20 x 400); pad conditioner (arm with D100 disc).

**Real machines.**
| Step | Model | W x D x H | Power |
|---|---|---|---|
| Saw, 200 mm | Komatsu ND200, diamond wire | 2250 x 3955 x 3070 (**C** [Komatsu](https://www.komatsu.com/en-us/products/equipment/machine-tools/wafer-manufacturing-equipment/nd200)) | 132 kVA, air 600 NL/min at 0.4 MPa (**C**) |
| Saw, 150 mm | Takatori MWS-612DD | 1954 wide x 2632 long x 2745 high, 6000 kg (**C** [Takatori](https://www.takatori-g.co.jp/products/products_mws/MWS-612DD.pdf)) | 40-80 kW (**A**) |
| Edge grinder | Accretech W-GM-4200, up to 200 mm | 2115 x 1410 x 2000, 3000 kg (**C** [Accretech](https://www.accretech.com/en/assets/w-gm-4200_e.pdf)) | about 5 kVA (**C**, snippet, used listing) |
| Double-side lapper | SpeedFam 16B | 2000 x 1700 x 2600 (**A**; larger 20B is 2210 x 1829 plan, **C** snippet [catalog](https://pdf.directindustry.com/pdf/lapmaster-wolters-gmbh/dsm-20b/24664-579025.html)) | drives 7.5 + 2.2 + 1.5 kW (**C**, snippet, listing above) |
| CMP | G&P POLI-500, 150/200 mm | 1100 x 1150 x 1880 (**C**, snippet, [Purdue](https://purdue.atlassian.net/wiki/spaces/BNCWiki/pages/735379461/G+P+Technology+POLI-500+Chemical+Mechanical+Polishing+System)) | 5-8 kW (**A**) |

Utilities (**A**): DI water, cooling water, clean dry air, slurry, drain, wet exhaust.

**Process.** Wire speed up to 2200 m/min (ND200) and 700 m/min (612DD); feed 0.1-5 mm/min (ND200) (**C**, above). One 200 mm cut 3-10 h (**A**). Wire core 0.13-0.2 mm (**C** Takatori). Grinding spindle 4000 rpm, wafer 0.4-1.0 mm thick (**C** Accretech). Finished 200 mm wafer 0.725 mm thick (**A**). Lap/grind removes about 10-100 um per side; double-side polish about 5-10 um; slurry is colloidal silica at pH 9-12 (**C**, snippet, patent set incl. [US6861360](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6861360), figure-to-patent match not verified). Room temperature to 40 C (**A**).

## 4. Thin-film deposition
**Function.** These machines add very thin layers of insulator or metal onto the wafer. A hot furnace can grow glass from the silicon itself or coat it from gases, and a plasma chamber does the coating at lower temperature. A sputter tool knocks atoms off a metal target so they land on the wafer.

**Parts, horizontal furnace:** cabinet (box 4000 x 900 x 2200); 4 stacked tube modules (pitch 450; four tubes **C** [NIST manual](https://www.nist.gov/document/tystartytan2000generalthermaloxusermanualv1pdf)); 3-zone heater coil (cylinder D450 x 1500; 3 zones **C**); quartz tube (D260 x 2000); end door (disc D300); cantilever paddle (rod 2000); wafer boat (slotted rack 600 x 220); load station with laminar-flow hood (box 1500 x 900 x 2200); gas cabinet with mass-flow controllers (900 x 600 x 1800); vacuum pump for LPCVD (600 x 400 x 500); controller screens (400 x 300).
**Parts, PECVD:** process chamber (aluminium cylinder D500 x 350); showerhead (disc D300); heated chuck (disc D240-300); load lock (box 450 x 450 x 150); transfer arm (600); RF generator (19-inch box 450 x 450 x 150); matching box (300 x 300 x 200); gas pod; pump (600 x 400 x 500); exhaust line (D100); touchscreen.
**Parts, sputter:** box chamber (356 W x 373 D x 610 H, 81 L, **C**); hinged door with viewport (400 x 600, D150); 3 magnetron targets (discs D76-100; up to 5 cathodes **C**); shutters (D120); rotating substrate holder (D250); turbo pump (cylinder D250 x 300; 685 L/s **C**); backing pump; gauge; DC/RF supplies (rack 600 x 700 x 1600); cabinet.

**Real machines.**
- Sputter: Kurt J. Lesker PVD 75, 1194 W x 889 D x 1905 H, 816 kg, 208 V 3-phase, substrates to 300 mm (**C** [datasheet](https://lesker.com/newweb/vacuum_systems/pdf/13-122-sy-ds-pvd75-proline-datasheet_rev-2-15.pdf)). Power 5-10 kW, Ar/N2/O2, cooling water, pump exhaust (**A**).
- Furnace: Tystar Tytan 4-tube stack. Whole-system footprint 4500 x 1000 x 2400, 30-60 kW (**A**; no datasheet found). Comparison: an older BTU BDF-4 four-stack is about 96 kVA with about 5 gpm chilled water (**C**, snippet, [listing](https://media-moov-co.s3.us-west-1.amazonaws.com/user_media/listingFile/1875/0LGghCCyixmNdkyZVgR4nhjigfpvEkYSsC_4ue86u4E/c9cbdc0a2990471190420b072c88bf36_brucebdf4_f.pdf)). Gases N2, O2, H2 or steam, SiH4/SiH2Cl2, NH3; heat exhaust and scrubber (**A**).
- PECVD: Oxford PlasmaPro 100, wafers to 200 mm, "compact footprint" with no numbers (**C** [brochure](https://plasma.oxinst.com/assets/uploads/PlasmaPro_100_6.pdf)). Model 1000 x 1800 x 1700, 8-12 kW; SiH4, N2O, NH3, N2, CF4/O2 clean, scrubber, chiller (**A**).

**Process.** Furnace maximum 1200 C (**C** NIST manual). Dry oxidation 900-1200 C at roughly 14-25 nm/h, mainly under 100 nm; wet at 1000 C roughly 400-600 nm/h (**C**, snippet, [MKS](https://www.mks.com/n/thermal-oxidation); rates depend strongly on thickness). LPCVD nitride about 800 C (**C**, snippet, patent set incl. [US10872950](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10872950), match not verified), batch 25-100 wafers (**A**). PECVD up to 400 C (**C** brochure); 100-500 nm in minutes (**A**). Sputter base pressure 5e-7 Torr (**C** Lesker); Ar at 2-10 mTorr, 50-500 nm (**A**).

## 5. Resist coating track
**Function.** The wafer is given a primer so that the light-sensitive liquid (photoresist) will stick. It is then spun fast so a drop of resist spreads into a very even film. Hotplates dry the film and a cool plate brings the wafer back to room temperature.

**Parts:** enclosure (box 2000 x 950 x 2000); cassette load ports x2 (plates 300 x 300); wafer cassettes (250 cube); central robot (column D200 with 2-axis arm, reach 500, Z 400; a central robot **C** [EPFL](https://www.epfl.ch/research/facilities/cmi/equipment/photolithography/acs200/), snippet); end effector (fork 180 x 150 x 3); centering/aligner (disc D200); HMDS oven (lidded box 350 x 350 x 120); coat bowl (ring cup D350 x 150); vacuum spin chuck (disc D120); spin motor (D150 x 200); dispense arm (L-arm 350) with nozzles (D10); edge-bead nozzle; hotplates, stack of 4-6 (discs D230 in 350 x 350 x 100 drawers; up to 14 hot/chill plates **C**); cool plate (D230); resist bottles/pumps (D90 x 200; up to 6 **C**); solvent/drain cans (D200 x 350); filter fan unit (top slab 2000 x 900 x 200); touchscreen.

**Real machine.** EVG120: footprint under 1.9 m2, up to 2 coat/develop modules, 14 hot/chill plates, wafers to 200 mm (**C** [EVG](https://www.evgroup.com/products/lithography/resist-processing-systems/evg120)). Model 1800 x 1050 x 2200 (**A**, fits 1.9 m2). Alternative: SUSS ACS200 Gen3, 100-200 mm (**C** [SUSS](https://suss.com/en/products-solutions/coater-developer/acs200-gen3)). Power 8-15 kW; N2, clean dry air, vacuum, cooling water, solvent exhaust, solvent drain (**A**).

**Process.** 1 um i-line resist: 2000 rpm 30 s, softbake 90 C 60 s at 150 um gap; 1.5 um AZ1512: 3000 rpm 30 s, 110 C 90 s (**C**, snippet, [EPFL ECI](https://www.epfl.ch/research/facilities/cmi/process/photolithography/iline-photoresist-selection/az-eci-3000/), [EPFL AZ](https://www.epfl.ch/research/facilities/cmi/process/photolithography/iline-photoresist-selection/az-1512-hs/)). HMDS vapour prime about 130 C (**C**, snippet, [TU Delft EVG120](https://tudelft.nl/en/eemcs/research/facilities/else-kooi-lab/equipment/lithography/evg120)). Cool plate 21-23 C (**A**).

## 6. Exposure: wafer stepper
**Function.** Ultraviolet light shines through a glass plate carrying the circuit pattern. A lens shrinks that image and projects it onto the resist. The wafer then steps sideways and repeats until it is covered with copies.

**Parts:** environmental chamber (box 1440 x 2290 x 2100, **C**); vibration isolators x3-4 (cylinders D200 x 250); granite base (slab 1100 x 1100 x 300); wafer stage (X-Y carriage 450 x 450 x 150 on air pads D80); wafer chuck (disc D200); interferometer mirrors (bars 300 x 40) and laser heads; bridge/metrology frame (ring 900 x 900 x 150); projection lens (stepped black cylinder D350 x 900; about 1 m and 450 kg on a DUV tool, **C**); reticle stage (frame 300 x 300 x 60); reticle (152.4 x 152.4 x 6.35, **C** snippet, [listing](https://moov.co/marketplace/steppers-scanners/nikon/nikon-nsr2005i9c)); reticle library/loader (box 400 x 300 x 400); illuminator (folded tube D200 with mirrors, 1200 long); mercury lamp house (box 500 x 500 x 600) or KrF excimer laser cabinet (1800 x 800 x 1500); alignment microscope (D80 x 300); wafer loader/pre-aligner (500 x 600); air filter unit; control rack (600 x 900 x 1800); console.

**Real machines.**
- Nikon MEMS stepper NES2W (i-line, 6 and 8 inch): 1440 W x 2290 D x 2100 H; NES1W (to 6 inch): 1140 x 1870 x 2090 (**C** [Nikon Tec brochure](https://www.tec.nikon.com/products/img/sales/pdf/MEMSstepper.pdf), Japanese PDF). Fields 15 x 15 to 44 x 44, resolution 1.0 um L/S on i04 lens (**C**).
- For finer detail: Nikon NSR-2205iL1, i-line 365 nm, 5:1, field 22 x 22, resolution 350 nm (**C** [Nikon](https://nikon.com/business/semi/sp_nsr-2205il1)). DUV example ASML PAS 5500/350C: KrF 248 nm, stage floats about 10 um above granite, lens purge N2 with 1% He, laser gases Kr/F/Ne/He, water-cooled lens jacket, over 100 wafers/h (**C** [EPFL](https://www.epfl.ch/research/facilities/cmi/equipment/photolithography/asml-pas-5500-350c/)).

Power 5-10 kW i-line, 15-30 kW DUV with laser; clean dry air for bearings, vacuum, cooling water, lamp exhaust (**A**).

**Process.** Temperature and humidity controlled chamber (**C** EPFL), about 23 C +/-0.1 (**A**). Exposure dose about 100-200 mJ/cm2 i-line (**A**; Nikon rates throughput at 100 mJ/cm2, **C**), 0.1-0.5 s per shot (**A**), 42-87 wafers/h on NES2W/NES1W (**C** brochure, table layout partly garbled).

# Annex B: stations 7 to 10 and utilities

**Marking rule.** C = CONFIRMED (a source says it; "Cs" = seen only in a search snippet or reseller listing). A = ASSUMED (my estimate). **Every part shape and size is A** unless tagged. Sizes in mm, footprints W x D x H. Power figures are draw or rating as noted. "cyl" = cylinder, diameter x length.

## 7a. Developer (puddle)
**Function (C/A).** Exposed wafers get a shallow puddle of liquid developer. It dissolves the exposed (positive resist) areas, leaving a stencil. Water rinse and spinning then dry the wafer.
**Parts:** cabinet box 1200x795x900; steel deck plate 1200x795x10; splash bowl ring, 400x150; inner drain cup 320x80; vacuum chuck disc 150x15; spindle motor cyl 120x200; wafer 200x0.7; puddle nozzle bar 200x30x25; nozzle swing arm tube 25x350; arm pivot post 60x200; rinse nozzle 10x150; backside rinse jet 8x60; N2 gun on coiled hose 25x150; clear lid 450x450x120; touchscreen 300x220x40; developer canister 250x400; drain hose 40 dia; exhaust duct 100 dia; status light 40x250.
**Footprint:** SUSS AD12, 1200x795x1278 (Cs). **Power** 1.5 kW (A). N2, compressed air, vacuum (Cs, [AD12 brochure](https://res.cloudinary.com/demhlsnej/image/upload/v1605021860/suss_microtec_developer_ad12_b49cccb8b0.pdf), direct fetch failed); DI water, solvent/alkali drain, exhaust (A).
**Process:** 2.38% TMAH is the standard developer ([AZ sheet](https://wikis.fu-berlin.de/download/attachments/1381896588/tds_az_mif_developer.pdf?api=v2), Cs); 60 s puddle typical for i-line ([SPIE](https://nanophotonics.spiedigitallibrary.org/conference-proceedings-of-spie/6923/69233W/60-seconds-puddle-time--a-tradition-to-overcome-in/10.1117/12.772558.full), Cs); 23 C, rinse spin 1000-3000 rpm (A). University puddle developer: [U-Michigan CEE](https://lnf-wiki.eecs.umich.edu/wiki/CEE_Developer_2) (4-6 in wafers, Cs).

## 7b. ICP/RIE plasma etcher
**Function.** Gas is turned into glowing plasma by radio-frequency power. Ions and reactive atoms strike the wafer and remove material where resist does not protect it. The gaseous by-products are pumped away.
**Parts:** frame cabinet 800x900x900; process chamber cyl 450x300; lid with pneumatic hoist 450x120; hoist post 80x500; lower electrode disc 240 (C) x80; ICP coil housing cyl 300x200; ceramic window 250x30; RF match box (top) 250x300x150; bias match box 200x250x120; RF generator 19-in rack 483x500x133; turbo pump cyl 220x300; gate/throttle valve 250x250x80; foreline bellows 40 dia; load-lock box 400x450x150; transfer arm rail 60x600x60; slit valve 260x40x80; gas box 300x200x500; chiller hose pair 20 dia; view port 80 dia; monitor on arm 500x350x50; dry pump (remote) 300x600x400.
**Footprint:** Oxford PlasmaPro 80, open-load, up to 200 mm ([brochure](https://cdn.shopify.com/s/files/1/0117/2714/2969/files/OIPT-PlasmaPro_80-Brochure.pdf), C); SENTECH SI 500 has load lock to 200 mm ([NUS](https://research.nus.edu.sg/research-facilities/project/icp-etch-system-si-500), Cs). Footprint 1000x1200x1600 with load lock (A). **Power** 5 kW plus pumps (A). Gases SF6, CF4, CHF3, C4F8, O2, Ar, N2 ([NIST](https://www.nist.gov/laboratories/tools-instruments/nanofab-tool-reactive-ion-etcher-oxford-rie-plasmapro-80), Cs); Cl2/BCl3 for metal, He backside, chiller water, toxic exhaust, CDA (A).
**Process:** 13.56 MHz; SI 500 ICP 1200 W, bias 600 W ([EPFL](https://www.epfl.ch/schools/sb/research/iphys/our-services/clean-rooms/iii-v-lab/sentech-plasma-rie-2018/), Cs); table RF max 300 W, flows to 100 sccm ([USC](https://wiki.nanofab.usc.edu/index.php/Oxford_RIE), C); 5-100 mTorr, 20 C, 100-500 nm/min (A).

## 7c. Wet bench (optional)
**Function.** Tanks of acids and solvents clean or strip wafers. Wafers ride in a plastic carrier from tank to tank. Rinse tanks wash chemicals off.
**Parts (all A):** polypropylene body 1800x900x900; deck 1800x700x20; rear exhaust plenum 1800x150x600; clear sash 1700x8x500; 3 process tanks 300x300x300; quartz heated bath 300x300x300; 2 cascade rinse tanks 300x300x300; spin-rinse dryer drum 500x500x400; wafer carrier 230x230x200; carrier handle 20x350; DI spray gun 30x150; N2 gun 25x150; drain sump 1700x600x200; controller panel 400x100; splash shields; fire suppression nozzle.
**Footprint** 1800x900x2100; 5 kW; DI water, N2, acid drain, acid exhaust (all A; ASU requires SEMI S2 benches, [ASU guide](https://www.asu.edu/fm/documents/project_guidelines/Semiconductor-Cleanroom-Facility-Guidelines.pdf), C). Only one source found for this station; no wet-bench dimensions found. **Process:** baths 25-130 C, 10 min (A).

## 8a. Ion implanter
**Function.** Dopant gas is ionised and the ions are pulled into a fast beam. A magnet bends the beam so only the wanted atom type gets through. The beam is shot into the wafer, changing its electrical behaviour.
**Parts:** HV terminal enclosure 1800x1800x2200; ion source chamber cyl 300x400; gas box (toxic cylinders) 600x500x800; extraction electrodes 150x80; analysing magnet, curved 90 deg yoke R500, 900x900x400; resolving slit plate 200x20x200; acceleration column, stacked ceramic rings 350x900; porcelain insulator posts 100x600; quadrupole pair 4-pole blocks 350x350x250; scanner plates/magnet 300x300x500; beamline pipe 200 dia; cryopumps (3, C: [used NV8250HT](https://surplus.infineon.com/items/256469/)) 350x450; turbopumps (3, C same) 250x350; end-station chamber 1000x1000x800; tilting e-chuck disc 220x40; vacuum load locks (2) 350x350x250; wafer robot 300 dia; cassette stations (2) 300x300x250; lead-lined shield panels; operator console 600x600x1500.
**Footprint:** Axcelis NV8200, 5800x2940x2580 ([Infineon surplus](https://surplus.infineon.com/items/252684/axcelis+nv8200p), Cs). **Power** NV8250 feed 208 V 100 A 3-ph, about 36 kVA ([Moov](https://moov.co/marketplace/medium-current/axcelis/axcelis-nv-8250/71d170acd8bc410b8eb3ee8b4105ad75), C); typical draw 25 kW (A). Gases BF3, AsH3, PH3, Ar ([NV8250HT](https://surplus.infineon.com/items/256469/), C); cooling water, toxic exhaust, N2, CDA (A).
**Process:** 0-250 keV, extraction 15-40 keV ([Moov](https://moov.co/marketplace/medium-current/axcelis/axcelis-nv-8250/71d170acd8bc410b8eb3ee8b4105ad75), C). Research tool ULVAC IMX-3500: 30-200 keV, B 400 uA, P 600 uA ([ULVAC](https://www.ulvac.co.jp/en/products/ion_implantation_system/imx-3500/), C). Dose 1e11-1e16 /cm2, vacuum 1e-6 Torr (A).

## 8b. Rapid thermal anneal
**Function.** Lamps heat one wafer very fast. This repairs implant damage and activates the dopants. Short time keeps the atoms from spreading much.
**Parts:** bench table 900x700x850; oven body 457x432x267 (C); upper lamp bank, 10-11 tubes 10x300; lower lamp bank likewise (21 lamps total, C); quartz tube flat box 250x300x30; quartz wafer tray 230x300x3; pneumatic front door 300x40x100; water-cooled reflector plates 350x350x40; pyrometer cyl 50x150; thermocouple wire; pyrometer chiller 273x483x711 (C); gas box 210x432x267; water hoses 13 dia (C); N2 lines 6 dia (C); exhaust stub 100 dia; PC 450x200x400; monitor 500x350; EMO red button 40.
**Footprint:** Allwin21 AccuThermo AW610, 457x432x267 oven; 660 wide with gas box ([install manual](https://www.nanofab.utah.edu/wp-content/uploads/2022/10/AW-900-708-G.AW610-Installation-Manual.pdf), C). **Power** max 50 A 3-ph 208 V (about 18 kVA); 21 x 1.5 kW lamps (C). Water 7.5 L/min min, cooling air/N2 10-15 scfm, process gas 0-10 slpm, exhaust (C).
**Process:** 10-200 C/s ramp, ±5 C on 150 mm at 1150 C (C, manual); 1-600 s ([Allwin flyer/listing](https://aggiefab.tamu.edu/wp-content/uploads/2025/01/Allwin-RTP-Flyer.pdf), Cs); typical implant anneal 1000-1050 C, 10-30 s, N2 (A). Maximum wafer 150 mm for this model (C).

## 9a. Sputter (PVD) cluster
**Function.** In vacuum, argon ions knock atoms off a metal target. These atoms coat the wafer with a thin film. The film is later patterned into wires.
**Parts:** base frame 3100x1850x800; central transfer chamber, octagonal 900x400; vacuum robot arm 600 reach; load locks (2) 350x400x250; cassette front-end 600x500x1200; process modules (3-4) cyl 500x400; round targets 300x10; magnetron housing 350x150; DC supplies 483x500x133; RF match 250x300x150; cryopumps 350x450; gate valves 300x300x80; wafer chuck 210x50; shields (liner rings) 350x150; gas panel 400x200x500; chamber lid hoist 80x800; dry pump 300x600x400; electronics rack 600x800x1900; screen 500x350.
**Footprint:** Evatec CLUSTERLINE 200, 3102x1850x1961 main body ([Canon Japan](https://canon.jp/biz/product/indtech/evatec/lineup/clusterline), Cs); up to 200 mm, up to 6 modules ([Evatec brochure](https://issuu.com/evatec/docs/eva_brochure_clusterline_rad_editio), Cs). **Power** 30 kW; Ar, N2, O2, PCW 30 L/min, CDA (A).
**Process:** base 1e-7 Torr, 2-10 mTorr Ar, 1-10 kW DC, 20-400 C (A). Alternative for copper: electroplating cell, 21-27 C, a few to tens of mA/cm2 ([patents](https://patents.google.com/patent/US5972192), [7312149](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7312149), Cs).

## 9b. CMP polisher
**Function.** The wafer is pressed face down on a spinning soft pad. Slurry (tiny abrasive grains in chemicals) rubs away high spots. The result is a very flat surface for the next layer.
**Parts:** base cabinet 1100x1150x900; platen disc 508 (C) x60; polishing pad 508x3; platen motor cyl 250x300; carrier head 250x80; carrier spindle 60x300; oscillating bridge/arm 150x700x150; retaining ring 230x20; slurry arm tube 20x350; slurry nozzles 10 dia; peristaltic pumps (2) 150x200x150; slurry bottle on stirrer 200x350; conditioner arm 60x350; diamond disk 100x20; DI rinse bar 20x300; wafer unload water tray 250x250x80; splash enclosure with sliding doors 1100x1150x900; control screen 350x250; light tower 50x300.
**Footprint:** G&P POLI-500, 1100x1150x1880; platen 508; 30-200 rpm; 1-7 psi on 200 mm ([Purdue](https://purdue.atlassian.net/wiki/spaces/BNCWiki/pages/735379461), C). Alternative Logitech Orbis 1680x781x1950, 600 plate ([DirectIndustry](https://pdf.directindustry.com/pdf/logitech-limited/cmp-orbis/118651-1025556.html), Cs). **Power** 4 kW (A). DI water, CDA, vacuum, slurry drain, exhaust (A).
**Process:** example 3 psi, table 87 / head 93 rpm, 200 mL/min; another 4 psi, 100 rpm, 300 mL/min (seen in search text of patents/papers, exact document not identified, so treat as A; search included [this patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10421890)); 1-3 min per wafer (A). Source 2: [UC Davis POLI-500 page](https://cnm2.ucdavis.edu/equipment/gp-poli-500-chemical-mechanical-polisher) (Cs).

## 10a. Wafer prober
**Function.** Fine needles touch each chip's contact pads. A tester checks whether the chip works. Bad chips are recorded and skipped later.
**Parts:** granite-based body 1090x1100x890; XY stage 500x500x100; Z/theta column cyl 200x150; chuck 210 (C) dia x30; top plate 700x700x30; probe card round PCB 300x5; needle ring 60x10; tester head 500x500x300; hinge manipulator 100x600; cassette elevator 300x300x300; handling robot 250 dia; pre-aligner 250x250x100; microscope/camera 80x250; touchscreen 300x220; cable bundle 80 dia; light tower 50x300.
**Footprint:** Accretech UF200, 1092x1101x887, 800 kg, 220 V 20 A single phase, air 0.4 MPa, vacuum ([Moov listing](https://moov.co/marketplace/probers/accretech-tsk/accretech-tsk-uf200/656e048da59749aa82e604857de1c748), C as a listing). **Power** <=4.4 kVA rating (from 20 A); another listing 1.5 kVA (Cs).
**Process:** stage accuracy 2 um (C listing); -60 to 300 C on MPI TS2000 ([MPI sheet](https://cdn.storehippo.com/s/5a8d617f1b2c123877c8de7d/608006b730fb4b7a1bdac12b/mpi-ts2000-series-automated-probe-system-data-sheet.pdf), C); overdrive 50-100 um (A).

## 10b. Dicing saw
**Function.** The wafer sits on sticky tape held in a metal ring. A thin diamond blade spins very fast and cuts between chips. Water cools and washes away dust.
**Parts:** cabinet 900x1050x1100; upper hood with window 900x1050x700; bridge frame 700x150x300; spindle cyl 100x250; blade 56x0.03; flange 50 dia; blade guard 90x60x70; water nozzles 4 dia; chuck table porous disc 210x40; tape frame ring 296x296x1.5 (8-in, A); wafer; X stage cover bellows 600x250x50; alignment microscope cyl 60x200; touchscreen 300x230; loading door; spinner wash (optional) 300 dia; signal tower 50x300; hoses 12 dia.
**Footprint:** DISCO DAD3350, 900x1050x1800, about 1200 kg ([DISCO](https://disco.co.jp/eg/products/dicer/dad3350.html), C). **Power** max 4.9 kVA; 200-240 V 3-ph; air 0.5-0.8 MPa, up to 200 L/min; cutting water 4 L/min; spindle cooling 1.5 L/min; exhaust 3 m3/min ([spec sheet copy](https://www.elite.parts/datasheets/g10wq3pr.pdf), C).
**Process:** 6,000-60,000 rpm, 0.1-600 mm/s, 1.8 kW spindle ([DISCO](https://disco.co.jp/eg/products/dicer/dad3350.html), C).

## 10c. Die bonder
**Function.** A vacuum tool picks one good chip from the tape. It places it precisely onto a package base with glue or solder. Heat then fixes it.
**Parts (A):** table base 700x600x150; granite plate 600x500x50; Z column 100x100x400; bond arm 60x300x80; pick-up nozzle 6x40; interchangeable tool turret 80; theta rotator 60; wafer/frame holder 300x300x20; ejector needle unit 60x100; heated substrate stage 100x100x30; epoxy syringe 25x120; dispenser box 200x150x80; stereo microscope 100x200; camera 40x100; monitor 500x350; joystick 120x120x60; controller 250x400x150.
**Footprint:** Tresky T-3000 family 800x700x600 (A; not found). **Power** 1 kW; CDA, vacuum, N2 (A).
**Process:** force up to 490 N, to 400 C, ultrasonic 100 W ([Waterloo](https://qnfcf.uwaterloo.ca/equipment/die-bonder-tresky-diebond/general-info-system-capabilities), C); epoxy cure 150-175 C, 1 h (A). Source 2: [Waterloo lab page](https://uwaterloo.ca/quantum-nano-fabrication-and-characterization-facility/qnc-lab-equipment-0/packaging-lab/die-bonder-tresky-diebond) (Cs).

## 10d. Wire bonder
**Function.** Gold or aluminium wire finer than a hair joins chip pads to package leads. Pressure, ultrasonic vibration and often heat weld each end.
**Parts:** body 680x640x250; bond head 100x200x150; ultrasonic transducer horn cone 15x120; capillary/wedge tool 1.6x19; wire spool 50.8 (C); wire clamp 10x40; EFO spark wand 3x50; heated work holder 60 dia or 100x150 (C); XY hand-moved table 200x200x60; mouse-lever 80x120x50; stereo microscope 100x250 on arm; fibre light guides 8x300; touchscreen 200x150; throat opening 165 deep (C); temperature controller; power switch.
**Footprint:** TPT HB16, 680x640x490, 50 kg, 100-240 V 10 A max ([manual](https://mpt.eecs.yorku.ca/wp-content/uploads/2019/11/1.-HB16-Operation-Manual-v4_Provided.pdf), C). **Power** 0.5 kW typical (A).
**Process:** 63.3 kHz, 0-10 W, 15-150 g, 15-9999 ms, stage to 250 C, wire 17-75 um (C, manual). Second source: [Technion](https://mnfu.technion.ac.il/wire-bonder-tpt-hb16) (Cs).

## 10e. Moulding press
**Function.** The chip and wires are placed in a steel mould. Hot molten epoxy is pushed in around them. It hardens into the black package.
**Parts:** frame cabinet 1200x1100x900; lower platen 500x400x100; upper platen 500x400x100; four tie bars 80x700; press cylinder 250x400; mould chase halves 300x200x60; transfer plunger pot 40x150; resin pellet 14x20; lead-frame 75x270 (C); pre-heater 300x200x80; loader arm 80x500; magazines 100x300x200; mould cleaner brush 60x300; safety doors 1200x900; HMI 350x250; dust extractor duct 100.
**Footprint:** I-PEX GP-PRO sf40, 1200x1100x1820, 40 t, 2.5 t mass ([I-PEX](https://corp.i-pex.com/en/product/semiconductor/gp-pro_sf), C). **Power** 10 kW; CDA, fume exhaust (A).
**Process:** 150-195 C, cure 60-120 s at 175 C, 4-9.8 MPa, post-cure 4-6 h ([Hysol GR640HV](https://caplinq.com/hysol-gr640hv-black-epoxy-mold-compound-gr640hv.html), Cs).

## U. Utilities and building
**Zones.** Litho ISO 5 (ISO 4 locally), etch/implant/metal/CMP ISO 6, test ISO 6-7, packaging ISO 7, chases/utility ISO 7-8 (all A). Litho light must block below 470 nm, 50-70 foot-candles; separate bay-and-chase layout with return-air chases, FFUs or recirculation units; return can go through a subfab ([ASU](https://www.asu.edu/fm/documents/project_guidelines/Semiconductor-Cleanroom-Facility-Guidelines.pdf), C). Raised floor 600 high, 600x600 tiles (A; ASU shows 24x24 in panels elsewhere, not necessarily floor). Ceiling 3000 (A). Vibration target VC-E (C, ASU).

| Item | Shape and size | Numbers |
|---|---|---|
| UPW plant | skids: softener/carbon tanks cyl 500x1800, RO tubes 200x1000, EDI box 600x400x800, UV tube 150x1000, polish columns 300x1500, tank 1500 dia x 2500, pipe loop; overall 6000x2500x2500 (A) | RO-EDI-UV-UF chain ([Lenntech](https://www.lenntech.com/data-sheets/Ultrapure-water-production.pdf), Cs); 18 Mohm.cm (C, ASU); compact RO+EDI 500-1000 L/h ([Veolia](https://middle-east.veoliawatertechnologies.com/solutions/technologies/ionpro), Cs); 15 kW (A) |
| Wet scrubber | packed columns + tank + fan; SALIX MINI 1500x1530x2400 with bypass | max 4300 m3/h, 20-3000 L/h water ([DAS](https://www.das-ee.com/en/waste-gas-treatment/products-overview/salix/), C); 5 kW (A). Separate solvent exhaust (A) |
| Gas cabinet | 2-cylinder 610x483x1829; 6-in duct | 300 cfm max ([Airgas](https://www.airgas.com/airgascatalog/catalog/E166_TAG_137.pdf), C) |
| Process chiller | SMC HRS050 377x592x976 (Cs, [RS](https://uk.rs-online.com/web/p/pneumatic-air-dryers/1964432?gb=s)) | 4.7/5.1 kW cooling, 5-40 C ([SMC](https://ca01.smcworld.com/catalog/BEST-5-7-en/mpv/cat43-hrs_en/data/cat43-hrs_en.pdf), Cs); about 2 kVA (Cs) |
| FFU | box 1175x575x300-380 ceiling tile | about 1000-1200 m3/h ([VCR](https://vietnamcleanroom.com/en/post/fan-filter-unit-specifications-693.htm), C); 110 W, HEPA 99.999% at 0.3 um, 0.45 m/s ([ConductScience](https://conductscience.com/spec/ffu-fan-filter-unit/datasheet.pdf), C); other listings 170-220 W (Cs) |
| Dry pumps, CDA compressor, N2 tank, switchboard | pumps 300x600x400; compressor 1500x900x1600; liquid N2 tank 1800 dia x 5000 outdoors; panels 800x600x2000 | all A |

**Wafer transport.** Cassette: 25 wafers, about 6.35 pitch at 200 mm, about 230x230x220 (A). Entegris A200 SMIF pod: base 283x292, height 254 (279 with handle), 2.59 kg empty, clear polycarbonate shell ([datasheet](https://www.entegris.com/content/dam/product-assets/a200wafersmifpods/datasheet-a200-wafer-smif-pods-7679.pdf), C). SMIF is for wafers up to 200 mm; 300 mm uses FOUPs ([Wikipedia](https://en.wikipedia.org/wiki/SMIF_(interface)), C). Model: pod on load-port elevator 350x500x1200; overhead track rail 100x80 at 2800 with hoist carriage 400x400x250; or floor rail robot 600x900x1500 (all A). A small line would more likely use hand-carried boxes or carts (A).

**Small-fab totals (all A, design assumption):** cleanroom 500 m2; electrical connected 1.2 MW, average 0.6 MW; UPW 2 m3/h; DI/drain 2 m3/h; process cooling water 300 L/min; exhaust 30,000 m3/h; make-up air 33,000 m3/h; N2 100 Nm3/h; CDA 100 Nm3/h; about 60-100 FFUs in the ISO 5 bays. Sanity anchors only (large fabs): 2.18 kW/m2 Taiwan average ([Hu & Chuah 2003](https://ideas.repec.org/a/eee/energy/v28y2003i8p895-907.html), Cs), which gives 1.1 MW for 500 m2; CMU recirculates 70 gpm of water in 8,500 sq ft ([CMU](https://nanofab.ece.cmu.edu/facilities-equipment/Facilities.html), Cs).
