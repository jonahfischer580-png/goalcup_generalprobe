import man from './manifest.json';
import { STATIONS, LOOP, ROUNDS } from './content.js';

const card = (no, name, text, spec) => `<article class="card">${no ? `<div class="no">${no}</div>` : ''}<h2>${name}</h2>${text.map((t) => `<p>${t}</p>`).join('')}${spec || ''}</article>`;
const HEIGHT = { hero: 220, s02: 460, loop: 300, end: 190 };

export function buildPage() {
  const root = document.getElementById('sections'), by = Object.fromEntries(STATIONS.map((s, i) => [s.id, { ...s, n: i + 1 }]));
  const ids = ['hero', 's01', 's02', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 'loop', 's10', 'end'];
  root.innerHTML = ids.map((id) => {
    let inner;
    if (id === 'hero') inner = `<h1>Sand to mooD</h1><p class="lead">A model factory that turns sand into working chips in ten stations, all on ${Math.round(man.area)} m² of floor.</p><p class="cue">Scroll to follow one wafer</p>`;
    else if (id === 'loop') inner = card('', LOOP.name, LOOP.text, `<dl><dt>Round</dt><dd id="round">1 of ${ROUNDS}</dd></dl>`);
    else if (id === 'end') inner = card('', 'The whole line', [`Ten stations on ${man.hall[0]} × ${man.hall[1]} m, from sand to packaged chip.`, 'This is a model factory. In reality these steps happen in separate plants, and the first ones are as large as a refinery.']);
    else { const s = by[id]; inner = card(s.n, s.name, s.text, `<dl><dt>Size</dt><dd>${s.spec[0]}</dd><dt>Power</dt><dd>about ${s.spec[1]}</dd><dt>Needs</dt><dd>${s.spec[2]}</dd></dl>`); }
    return `<section class="sec ${id}" id="${id}" style="height:${HEIGHT[id] || 280}vh"><div class="run"><div class="pin">${inner}</div></div></section>`;
  }).join('');

  const tags = document.getElementById('tags');
  tags.innerHTML = STATIONS.map((s, i) => `<span><b>${i + 1}</b>${s.tag}</span>`).join('');

  // plan of the hall with the wafer as a dot
  const r = man.rail, k = 14;
  document.getElementById('map').innerHTML = `<svg viewBox="0 0 ${man.hall[0] * k} 38" preserveAspectRatio="xMinYMid meet"><g fill="none" stroke="#1b2023" stroke-width="2"><path d="M14 6H${r.right * k - 6}q6 0 6 6V26q0 6 -6 6H14"/><path d="M${r.left * k} 6V32"/></g>${man.stations.map((s) => `<circle cx="${s.points.dock[0] * k}" cy="${s.points.dock[2] > 4.4 ? 32 : 6}" r="4" fill="#dfe3e4" stroke="#1b2023" stroke-width="2"/>`).join('')}<circle id="dot" r="6.5" fill="#ff5a1f"/></svg>`;
  return { ids, sections: ids.map((id) => document.getElementById(id)), cards: Object.fromEntries(ids.map((id) => [id, document.querySelector(`#${id} .card`)])), tags: [...tags.children],
    hero: document.querySelector('.hero .pin'), round: document.getElementById('round'), dot: document.getElementById('dot'), mapScale: k, load: document.getElementById('load') };
}
