export const STATIONS = [
  { id: 's01', tag: 'Silicon', name: 'Sand to pure silicon', text: ['Quartz sand and carbon meet in an electric furnace, and raw silicon runs out.', 'It is turned into a liquid and distilled until almost nothing else is left. Then it grows back into solid silicon on glowing rods.'], spec: ['3.4 × 2.1 m', '250 kW', 'hydrogen, cooling water'] },
  { id: 's02', tag: 'Crystal', name: 'Crystal pulling', text: ['The pure silicon melts at about 1,410 °C. A seed crystal touches the melt, turns, and is pulled up slowly.', 'The melt freezes onto it as one single crystal. A pull like this takes about a day.'], spec: ['1.7 × 1.9 m, 4.3 m high', '75 kW', 'argon, cooling water'] },
  { id: 's03', tag: 'Wafers', name: 'Wafer sawing and polishing', text: ['A web of thin wire cuts the crystal into discs less than a millimetre thick.', 'Each disc is polished until it is as smooth as a mirror. From here on it is called a wafer.'], spec: ['2.8 × 1.9 m', '55 kW', 'water, polishing slurry'] },
  { id: 's04', tag: 'Films', name: 'Thin-film deposition', text: ['In a hot quartz tube the wafer grows a skin of glass, hundreds of times thinner than a hair.', 'Other gases add other layers. Every round of the loop starts with a new film.'], spec: ['2.2 × 1.3 m', '50 kW', 'oxygen, silane, nitrogen'] },
  { id: 's05', tag: 'Resist', name: 'Resist coating', text: ['A drop of light-sensitive lacquer lands on the spinning wafer and spreads into an even film. A hotplate dries it.', 'The room is yellow because blue light would spoil the film.'], spec: ['1.8 × 1.05 m', '12 kW', 'nitrogen, solvent exhaust'] },
  { id: 's06', tag: 'Exposure', name: 'Exposure', text: ['Ultraviolet light shines through a mask that carries the pattern of one layer.', 'A lens shrinks the pattern and prints it on the wafer, field after field.'], spec: ['1.44 × 2.29 m', '8 kW', 'clean air, cooling water'] },
  { id: 's07', tag: 'Etch', name: 'Develop and etch', text: ['A developer washes away the lacquer that the light has touched.', 'A glowing plasma then removes the film wherever it lies bare. Now the pattern is in the chip itself.'], spec: ['1.9 × 1.2 m', '12 kW', 'fluorine gases, scrubbed exhaust'] },
  { id: 's08', tag: 'Doping', name: 'Doping', text: ['Boron or phosphorus atoms are shot into the silicon as a beam. A magnet bends the beam so that only the right atoms get through.', 'A short burst of heat then fixes them in the crystal.'], spec: ['2.6 × 2.0 m', '38 kW', 'dopant gases, cooling water'] },
  { id: 's09', tag: 'Metal', name: 'Metal wiring and polishing', text: ['Metal settles on the wafer and becomes the wiring between the transistors.', 'Polishing makes the surface flat again, ready for the next layer.'], spec: ['2.4 × 1.15 m', '14 kW', 'argon, water, slurry'] },
  { id: 's10', tag: 'Package', name: 'Test, dice, package', text: ['Fine needles test every chip on the wafer. A diamond blade then cuts the wafer apart.', 'The good chips get hair-thin wires and a black plastic package.'], spec: ['3.9 × 1.1 m', '19 kW', 'water, compressed air'] },
];
export const LOOP = { id: 'loop', name: 'Round and round', text: ['Back to station 4. Each round adds one patterned layer, and a simple chip needs about 11 of them.', 'Not every round stops at every station.'] };
export const ROUNDS = 11;
// surface colour of our wafer after each station (thin films show interference colours)
export const FILM = { s03: ['#a9b4c4', 0], s04: ['#4f74c8', 0], s05: ['#c08a4a', 0], s06: ['#c08a4a', 0.35], s07: ['#7a5cc0', 0.8], s08: ['#5c7fb0', 0.9], s09: ['#d79a62', 1], s10: ['#c9a27a', 1] };

// order of the sections on the page, and their heights in vh
export const ORDER = ['hero', 's01', 's02', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 'loop', 's10', 'end'];
export const HEIGHT = { hero: 220, s01: 280, s02: 460, s03: 280, s04: 280, s05: 280, s06: 380, s07: 340, s08: 280, s09: 360, loop: 460, s10: 380, end: 220 }; // section heights in vh
