import '@fontsource-variable/archivo/standard.css';
import './style.css';
import { buildPage } from './page.js';
import { Scene } from './scene.js';

const page = buildPage();
const scene = new Scene(document.getElementById('view'), page);
window.__stm = scene; // used by tools/accept.mjs
scene.start().catch((e) => {
  console.warn('3D view unavailable:', e.message);
  document.getElementById('load').textContent = 'The 3D view needs WebGL 2. The text and the game below work without it.';
  document.body.classList.add('no3d');
});
