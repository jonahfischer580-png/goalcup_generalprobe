import '@fontsource-variable/archivo/standard.css';
import './style.css';
import { buildPage } from './page.js';
import { Scene } from './scene.js';
import { buildMonitor } from './monitor.js';

const page = buildPage();
buildMonitor(document.getElementById('mood'));
const scene = new Scene(document.getElementById('view'), page);
const mood = document.getElementById('mood'), dark = () => document.body.classList.toggle('dark', mood.getBoundingClientRect().top < -innerHeight * 0.1);
addEventListener('scroll', dark, { passive: true }); dark();
window.__stm = scene; // used by tools/accept.mjs
scene.start().catch((e) => {
  console.warn('3D view unavailable:', e.message);
  document.getElementById('load').textContent = 'The 3D view needs WebGL 2. The text and the game below work without it.';
  document.body.classList.add('no3d');
});
