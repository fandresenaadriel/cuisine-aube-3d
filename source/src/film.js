import * as THREE from 'three';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';

/* ================= helpers ================= */
const Q = new URLSearchParams(location.search);
const FORCED = Q.has('p') ? Math.min(1, Math.max(-1, parseFloat(Q.get('p')) || 0)) : null;   // -1..0 the prelude, 0..1 the lighting film
const TEST = Q.has('test');
if (Q.has('clean')) document.documentElement.classList.add('clean');
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const SMALL = matchMedia('(max-width: 760px)').matches;

/* ---- quality tier: high / medium / low. From the address (?q=), else the visitor's saved choice, else a guess from the GPU ---- */
const store = { get: (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} } };
function guessTier() {
  if (SMALL) return 'low';
  let gpu = '';
  try {
    const c = document.createElement('canvas'), gl = c.getContext('webgl2') || c.getContext('webgl');
    const ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
    gpu = ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : String(gl && gl.getParameter(gl.RENDERER));
  } catch (e) {}
  const g = gpu.toLowerCase();
  if (/swiftshader|llvmpipe|software/.test(g)) return 'low';
  if (/apple m\d|apple gpu|geforce|rtx|gtx|radeon (rx|pro)|arc\b/.test(g) && !/mobile/.test(g)) return 'high';
  if (/uhd graphics|hd graphics/.test(g) && !/iris|arc/.test(g)) return 'low';   // small Intel chips: 55 images a second instead of 25, and the full picture at rest
  if (/intel|iris|mali|adreno|powervr|radeon|vega/.test(g)) return 'medium';
  return 'medium';   // unknown: start in the middle, the page can step down by itself
}
const TIERS = ['high', 'medium', 'low'];
const TIER = TIERS.includes(Q.get('q')) ? Q.get('q') : Q.has('lq') ? 'low' : TIERS.includes(store.get('aube-q')) ? store.get('aube-q') : TIERS.includes(store.get('aube-q-auto')) ? store.get('aube-q-auto') : guessTier();
const HQ = TIER !== 'low';           // reflection, occlusion, 2K textures
const TOP = TIER === 'high';
const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lin = (p, a, b) => clamp01((p - a) / (b - a));
const smooth = (t) => t * t * (3 - 2 * t);
const ease = (p, a, b) => smooth(lin(p, a, b));
const lerp = (a, b, k) => a + (b - a) * k;

/* The film has two parts. The prelude, from the plan to the kitchen in 3D, runs on t in [-1, 0];
   the lighting film runs on t in [0, 1]. q is how far the page has scrolled through the whole film. */
const PRE_VH = 360, MAIN_VH = 800;
const Q0 = PRE_VH / (PRE_VH + MAIN_VH);
const tOfQ = (q) => (q < Q0 ? q / Q0 - 1 : (q - Q0) / (1 - Q0));
const qOfT = (t) => (t < 0 ? (t + 1) * Q0 : Q0 + t * (1 - Q0));

/* sRGB colour of a black body at k kelvins (Tanner Helland's fit), components 0..1 */
function kelvinRGB(k) {
  const t = k / 100;
  const r = t <= 66 ? 255 : 329.698727446 * Math.pow(t - 60, -0.1332047592);
  const g = t <= 66 ? 99.4708025861 * Math.log(t) - 161.1195681661 : 288.1221695283 * Math.pow(t - 60, -0.0755148492);
  const b = t >= 66 ? 255 : t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307;
  return [r, g, b].map((v) => Math.min(255, Math.max(0, v)) / 255);
}

/* ================= overlay: words fall from the top into place ================= */
const film = document.getElementById('film');
const header = document.querySelector('.top');
const rail = document.querySelector('.rail');
const railBtns = [...rail.querySelectorAll('button')];
railBtns.forEach((b) => b.parentElement.style.setProperty('--at', qOfT(parseFloat(b.dataset.goto)).toFixed(4)));
const hint = document.getElementById('hint');
const kelvinEl = document.getElementById('kelvin');
const openPhoto = document.getElementById('open-photo');
let hintDone = false;

function splitWords(el) {
  const units = [];
  const walk = (node) => {
    for (const child of [...node.childNodes]) {
      if (child.nodeType === 3) {
        const frag = document.createDocumentFragment();
        for (const part of child.textContent.split(/([ \n\t\r]+)/)) {
          if (!part) continue;
          if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); continue; }
          const s = document.createElement('span');
          s.className = 'w';
          s.textContent = part;
          frag.appendChild(s);
          units.push(s);
        }
        node.replaceChild(frag, child);
      } else if (child.nodeType === 1 && child.tagName !== 'BR') {
        walk(child);
      }
    }
  };
  walk(el);
  return units;
}

/* every chapter has its own way of bringing its words in, always driven by the scroll:
   outline (letters drawn, then filled), stand (panels standing up), lum (letters switched on), glide (a strip sliding under), doors (opening from the middle), deep (from the depth of the room) */
const LETTERS = { outline: 1, lum: 1, deep: 1, doors: 0, glide: 0, stand: 0 };
function toLetters(words) {
  const out = [];
  words.forEach((w) => { const t = [...w.textContent]; w.textContent = ''; w.classList.add('wl'); w.setAttribute('aria-hidden', 'true'); t.forEach((c) => { const s = document.createElement('span'); s.className = 'lt'; s.textContent = c; s.dataset.c = c; w.appendChild(s); out.push(s); }); });
  return out;
}
const chapters = [...document.querySelectorAll('.ch')].map((el) => {
  const [a, b] = (el.dataset.in || '0,0').split(',').map(Number);
  const [c, d] = (el.dataset.out || '9,9').split(',').map(Number);
  const intro = el.classList.contains('ch0'), fx = el.dataset.fxc || 'stand', units = [], soft = [];
  el.querySelectorAll('[data-split], [data-unit]').forEach((n) => {
    if (n.hasAttribute('data-unit')) { n.classList.add('w'); (intro ? units : soft).push(n); return; }
    const h = n.closest('h1, h2'); if (h && LETTERS[fx] && !intro && !h.hasAttribute('aria-label')) h.setAttribute('aria-label', h.textContent.replace(/\s+/g, ' ').trim());
    const ws = splitWords(n); if (intro) units.push(...ws); else if (LETTERS[fx]) units.push(...toLetters(ws)); else if (fx === 'doors') { units.push(n); n.classList.add('drs'); ws.forEach((w) => { w.style.opacity = 1; }); } else units.push(...ws);
  });
  if (intro) units.forEach((w, i) => w.style.setProperty('--i', i));
  el.classList.add('fx-' + fx);
  return { el, a, b, c, d, units, soft, intro, fx, last: '' };
});
/* a lamp being switched on: a flash, a gap, then steady */
const lampOf = (x) => (x <= 0 ? 0 : x < 0.14 ? 0.75 : x < 0.24 ? 0.12 : x < 0.38 ? 0.9 : x < 0.46 ? 0.5 : 0.75 + 0.25 * smooth(clamp01((x - 0.46) / 0.54)));
const PAINT = {
  stand: (w, e, r) => { w.style.opacity = e.toFixed(3); w.style.transform = e < 1 ? 'translate3d(0,' + (r * 0.5).toFixed(3) + 'em,' + (-r * 160).toFixed(1) + 'px) rotateX(' + (-r * 80).toFixed(2) + 'deg)' : ''; },
  lum: (w, e, r, x) => { w.style.opacity = (0.09 + 0.91 * lampOf(x)).toFixed(3); },
  outline: (w, e) => { w.style.opacity = Math.min(1, e * 3).toFixed(3); w.style.setProperty('--f', (smooth(clamp01((e - 0.35) / 0.65)) * 100).toFixed(1) + '%'); },
  glide: (w, e, r) => { w.style.opacity = 1; w.style.clipPath = 'inset(-12% ' + (r * 100).toFixed(1) + '% -16% -4%)'; w.style.transform = e < 1 ? 'translate3d(' + (-r * 0.9).toFixed(3) + 'em,0,0)' : ''; },
  doors: (w, e, r) => { w.style.clipPath = 'inset(-14% ' + (r * 50).toFixed(2) + '% -18% ' + (r * 50).toFixed(2) + '%)'; w.style.letterSpacing = (-0.012 + r * -0.03).toFixed(4) + 'em'; },
  deep: (w, e, r) => { w.style.opacity = e.toFixed(3); w.style.transform = e < 1 ? 'translate3d(0,0,' + (-r * 900).toFixed(0) + 'px) rotateY(' + (r * 46).toFixed(1) + 'deg)' : ''; }
};

function updateOverlay(t, q) {
  /* the opening shows a real kitchen; as the scroll begins it goes dark, and its plan starts to draw itself */
  if (openPhoto) { const x = smooth(lin(t, -0.99, -0.9)); openPhoto.style.opacity = (1 - x).toFixed(3); openPhoto.style.visibility = x < 1 ? 'visible' : 'hidden'; if (!REDUCED) openPhoto.firstElementChild.style.transform = 'scale(' + (1 + x * 0.06).toFixed(4) + ')'; }
  for (const ch of chapters) {
    const x = ch.c < 9 ? smooth(lin(t, ch.c, ch.d)) : 0;
    const k = ch.intro ? 1 : lin(t, ch.a, ch.b);
    const show = k > 0 && x < 1;
    const key = show ? k.toFixed(4) + '|' + x.toFixed(4) : 'off';
    if (key === ch.last) continue;
    ch.last = key;
    ch.el.style.visibility = show ? 'visible' : 'hidden';
    if (!show) continue;
    ch.el.style.opacity = (1 - x).toFixed(3);
    ch.el.style.transform = x > 0 && !REDUCED ? 'translate3d(0,' + (x * 14).toFixed(2) + 'vh,' + (-x * 260).toFixed(1) + 'px) rotateX(' + (-x * 16).toFixed(2) + 'deg)' : '';
    if (ch.intro) continue;
    const n = ch.units.length, fn = REDUCED ? (w, e) => { w.style.opacity = e; } : PAINT[ch.fx], span = ch.fx === 'lum' ? 0.3 : 0.34;
    ch.units.forEach((w, i) => { const s = n > 1 ? (i / (n - 1)) * 0.66 : 0, y = clamp01((k - s) / span), e = smooth(y); fn(w, e, 1 - e, y); });
    /* the caption, the note and the buttons follow the title */
    ch.soft.forEach((w, i) => { const e = smooth(clamp01((k - (i ? 0.5 + i * 0.08 : 0)) / 0.36)), r = 1 - e; w.style.opacity = e.toFixed(3); if (!REDUCED) w.style.transform = e < 1 ? 'translate3d(0,' + (r * 34).toFixed(1) + 'px,0)' : ''; });
  }
  rail.style.setProperty('--p', q.toFixed(4));
  document.documentElement.style.setProperty('--p', q.toFixed(4));
  // the tools only make sense once the kitchen is built: the temperature when the first LEDs are on, the hint where drawers are close
  kelvinEl.classList.toggle('on', !!kitchen && t > 0.075);
  hint.classList.toggle('on', !!kitchen && !hintDone && t > 0.36 && t < 0.86);
  let active = -1;
  /* the marker names the chapter whose words are on screen, not the one the camera is leaving */ railBtns.forEach((b, i) => { const c = chapters[i + 1]; if (c && t >= c.a - 0.004) active = i; });
  railBtns.forEach((b, i) => {
    const on = i === active;
    if (b.classList.contains('on') !== on) { b.classList.toggle('on', on); on ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current'); }
  });
}

let kitchen = null;
let qTarget = FORCED !== null ? qOfT(FORCED) : 0;
let qNow = qTarget;
function measure() {
  const range = film.offsetHeight - innerHeight;
  const r = film.getBoundingClientRect();
  if (FORCED === null) qTarget = clamp01(-r.top / Math.max(1, range));
  header.classList.toggle('solid', r.bottom < innerHeight * 0.6);
  rail.classList.toggle('off', r.bottom < innerHeight * 0.985 || qTarget < 0.012);
}
addEventListener('scroll', measure, { passive: true });
addEventListener('resize', () => { measure(); if (kitchen) kitchen.resize(); });
measure();
qNow = qTarget;
updateOverlay(tOfQ(qNow), qNow);

railBtns.forEach((b) => b.addEventListener('click', () => {
  const at = qOfT(parseFloat(b.dataset.goto));
  scrollTo({ top: film.offsetTop + at * (film.offsetHeight - innerHeight), behavior: REDUCED ? 'auto' : 'smooth' });
}));

/* ================= the 3D kitchen ================= */
try { kitchen = buildKitchen(); }
catch (err) { console.warn('3D indisponible', err); document.body.classList.add('no-webgl'); }
updateOverlay(tOfQ(qNow), qNow);

/* colour temperature of the LEDs: the scene, and the little lights of the page itself, follow the choice */
const kBtns = [...kelvinEl.querySelectorAll('button')], kNow = kelvinEl.querySelector('.k-now');
const cssOf = (k, white = 0) => 'rgb(' + kelvinRGB(k).map((v) => Math.round((v + (1 - v) * white) * 255)).join(' ') + ')';
kBtns.forEach((b) => b.style.setProperty('--c', cssOf(+b.dataset.k, 0.12)));
function setKelvin(k) {
  kBtns.forEach((b) => { const on = +b.dataset.k === k; b.setAttribute('aria-pressed', String(on)); if (on) kNow.textContent = b.textContent; });
  document.documentElement.style.setProperty('--led', cssOf(k, 0.4));
  if (kitchen) kitchen.setKelvin(k);
}
kBtns.forEach((b) => b.addEventListener('click', () => setKelvin(+b.dataset.k)));
if (Q.has('k')) setKelvin(+Q.get('k') || 3000);

try { const y = sessionStorage.getItem('aube-scroll'); if (y !== null) { sessionStorage.removeItem('aube-scroll'); history.scrollRestoration = 'manual'; requestAnimationFrame(() => scrollTo(0, +y)); } } catch (e) {}

/* drawers: a click or a tap opens the one under the pointer, the mouse hovering over one nudges it out */
if (kitchen) {
  const glc = document.getElementById('gl');
  const at = (e) => { const r = glc.getBoundingClientRect(); return [((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2]; };
  glc.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') kitchen.hover(...at(e)); });
  glc.addEventListener('pointerleave', () => kitchen.hover(null));
  glc.addEventListener('click', (e) => {
    if (kitchen.click(...at(e)) && !hintDone) { hintDone = true; hint.classList.remove('on'); }
  });
}

let last = performance.now();
let filmVisible = true;
new IntersectionObserver((e) => { filmVisible = e[0].isIntersecting; }, { rootMargin: '100px' }).observe(film);
function frame(now) {
  requestAnimationFrame(frame);
  const gap = (now - last) / 1000, dt = Math.min(0.1, gap);
  last = now;
  const prev = qNow;
  qNow += (qTarget - qNow) * (REDUCED || TEST ? 1 : 1 - Math.exp(-dt * 5.5));
  if (Math.abs(qTarget - qNow) < 0.00003) qNow = qTarget;
  const t = tOfQ(qNow);
  if (qNow !== prev) updateOverlay(t, qNow);
  if (kitchen && filmVisible && !document.hidden) kitchen.render(t, qNow !== prev, dt, gap);
}
requestAnimationFrame(frame);

function buildKitchen() {
  const canvas = document.getElementById('gl');
  if (!document.createElement('canvas').getContext('webgl2')) throw new Error('WebGL2 indisponible');
  /* 13 strips and 3 pot lights: each pixel only works out the ones that can reach it (lit, facing it, less than 3.3 m away) */
  {
    const C = THREE.ShaderChunk, sub = (k, x, y) => { if (!C[k].includes(x)) console.warn('film: chunk', k); C[k] = C[k].split(x).join(y); };
    sub('lights_physical_pars_fragment', 'texture2D( ltc_1, uv )', 'textureLod( ltc_1, uv, 0.0 )'); sub('lights_physical_pars_fragment', 'texture2D( ltc_2, uv )', 'textureLod( ltc_2, uv, 0.0 )');
    sub('shadowmap_pars_fragment', 'unpackRGBAToDepth( texture2D( depths, uv ) )', 'unpackRGBAToDepth( textureLod( depths, uv, 0.0 ) )');
    sub('lights_fragment_begin', 'RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );', `
		if ( rectAreaLight.color.r > 0.0 ) {
			vec3 rlH = rectAreaLight.halfWidth, rlP = geometryPosition - rectAreaLight.position;
			vec3 rlQ = rlP - rlH * clamp( dot( rlP, rlH ) / max( dot( rlH, rlH ), 1e-6 ), - 1.0, 1.0 );
			float rlD = dot( rlQ, rlQ );
			if ( rlD < 11.0 && dot( cross( rectAreaLight.halfHeight, rlH ), rlP ) > 0.0 && max( dot( geometryNormal, rlH - rlP ), dot( geometryNormal, - rlH - rlP ) ) > - 0.02 ) {
				rectAreaLight.color *= 1.0 - smoothstep( 6.0, 11.0, rlD );
				RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
			}
		}`);
    sub('lights_fragment_begin', 'directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap', 'directLight.color *= ( directLight.visible && receiveShadow && directLight.color.r > 0.0 ) ? getShadow( spotShadowMap');
  }
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate = false;
  RectAreaLightUniformsLib.init();

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x040305);
  const pmrem = new THREE.PMREMGenerator(renderer);
  // the environment is the kitchen itself, captured from the middle of the aisle (same size from the start: no shader recompiles)
  const cubeRT = new THREE.WebGLCubeRenderTarget(TOP ? 256 : 128, { type: THREE.HalfFloatType });
  let envRT = pmrem.fromCubemap(cubeRT.texture);
  scene.environment = envRT.texture;
  scene.environmentIntensity = 0.85;

  const camera = new THREE.PerspectiveCamera(36, 16 / 9, 0.05, 60);
  let dirty = true;

  /* ---------- colour of the LEDs: warm 3000 K to start with, the visitor can change it ---------- */
  const lumOf = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  const kelvin = (k) => new THREE.Color().setRGB(...kelvinRGB(k), THREE.SRGBColorSpace);
  const REF_LUM = lumOf(kelvin(3000));
  // same light output at every temperature: only the tint changes
  const ledAt = (k) => { const c = kelvin(k); c.multiplyScalar(REF_LUM / lumOf(c)); return c.lerp(new THREE.Color(REF_LUM, REF_LUM, REF_LUM), 0.3); };   /* the eye adapts: warm white, not orange */
  const LED = ledAt(3000);
  const POT = ledAt(3000);
  const ledGoal = LED.clone();

  /* ---------- textures ---------- */
  const loader = document.querySelector('.loader');
  const manager = new THREE.LoadingManager();
  let loaded = false;
  manager.onProgress = (_u, n, total) => loader.style.setProperty('--load', Math.round((n / total) * 100) + '%');
  manager.onLoad = () => { loaded = true; dirty = true; };
  manager.onError = () => { loaded = true; dirty = true; };
  const tl = new THREE.TextureLoader(manager);
  const maxAniso = renderer.capabilities.getMaxAnisotropy();
  const tex = (url, color = true) => {
    const t = tl.load(url);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.anisotropy = Math.min(TOP ? 12 : HQ ? 8 : 4, maxAniso);
    return t;
  };
  const RES = TOP ? '2k' : '1k';
  const WALNUT_UV = [0.917, 1.083];   // metres covered by one tile of the walnut texture (across, along the grain)
  const T = {
    walnut: tex('tex/walnut_' + RES + '.webp'),
    walnutN: tex('tex/walnut_n_' + RES + '.webp', false),
    walnutR: tex('tex/walnut_r.webp', false),
    quartz: tex('tex/quartz_' + RES + '.webp'),
    tile: tex('tex/tile_' + RES + '.webp'),
    tileN: tex('tex/tile_n.webp', false),
    tileR: tex('tex/tile_r.webp', false),
    steelR: tex('tex/steel_r.webp', false),
    steelN: tex('tex/steel_n.webp', false),
    oak: tex('tex/oak.webp'),
  };

  function gradTex(fn, w, h) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d');
    const img = g.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const v = clamp01(fn(x / (w - 1), 1 - y / (h - 1))) * 255;
      const i = (y * w + x) * 4;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.NoColorSpace;
    return t;
  }
  const ends = (u, k) => smooth(clamp01(u / k)) * smooth(clamp01((1 - u) / k));
  const tDoorGlow = gradTex((u, v) => ends(v, 0.02) * (0.8 * Math.exp(-u * 4.5) + 0.25 * Math.exp(-u * 1.3)), 128, 32);

  /* ---------- materials (PBR) ---------- */
  const std = (o) => new THREE.MeshStandardMaterial(o);
  const phys = (o) => new THREE.MeshPhysicalMaterial(o);
  const V2 = (a, b = a) => new THREE.Vector2(a, b);
  const M = {
    // matte walnut veneer (texture generated with Magnific): open pores in relief, high roughness, no clear coat,
    // so the LEDs spread softly over the wood instead of leaving glossy streaks
    walnut: phys({ map: T.walnut, normalMap: T.walnutN, normalScale: V2(0.55), roughnessMap: T.walnutR, roughness: 1, specularIntensity: 0.55, sheen: 0.18, sheenRoughness: 0.75, sheenColor: 0x8a6a4a }),
    kick: std({ map: T.walnut, normalMap: T.walnutN, normalScale: V2(0.5), roughness: 0.8, color: 0xdccfc2 }),
    lacquer: phys({ color: 0xECE8E0, roughness: 0.38, clearcoat: 0.35, clearcoatRoughness: 0.3 }),
    quartz: std({ map: T.quartz, roughness: 0.085 }),
    gap: std({ color: 0x080604, roughness: 1, envMapIntensity: 0 }),
    wall: std({ color: 0xE3D9C3, roughness: 0.92 }),
    ceil: std({ color: 0xEBE8E2, roughness: 0.95 }),
    trim: std({ color: 0xF1EFEA, roughness: 0.42 }),
    // brushed stainless: anisotropic highlights, reflections of the room
    steel: phys({ color: 0xD4D7DA, metalness: 1, roughness: 1, roughnessMap: T.steelR, normalMap: T.steelN, normalScale: V2(0.3), anisotropy: 0.65, anisotropyRotation: Math.PI / 2 }),
    blackGlass: phys({ color: 0x030405, roughness: 0.03, clearcoat: 1, clearcoatRoughness: 0.02 }),
    black: std({ color: 0x111111, roughness: 0.4, metalness: 0.6 }),
    fabric: std({ color: 0x1c1b1a, roughness: 0.93, side: THREE.DoubleSide }),
    bronze: phys({ color: 0xBC996F, metalness: 1, roughness: 0.27, clearcoat: 0.3 }),
    glass: phys({ color: 0x05070c, roughness: 0.015, clearcoat: 1, clearcoatRoughness: 0.01 }),
    sink: std({ color: 0x262626, roughness: 0.38, metalness: 0.25 }),
    copper: phys({ color: 0x8c4d2c, metalness: 1, roughness: 0.26, clearcoat: 0.6 }),
    label: std({ color: 0xD9CBB2, roughness: 0.6 }),
    oak: std({ map: T.oak, roughness: 0.48 }),
    board: std({ color: 0x0e0e0e, roughness: 0.92 }),
    appliance: phys({ color: 0xF1F0EC, roughness: 0.24, clearcoat: 0.6, clearcoatRoughness: 0.1 }),
    darkGlass: std({ color: 0x1a1d22, roughness: 0.04, metalness: 0.1, transparent: true, opacity: 0.85 }),
    drawerIn: std({ vertexColors: true, roughness: 0.6 }),   // inside of the drawers: colours are stored per vertex
  };
  M.walnut.userData.uv = WALNUT_UV;
  M.kick.userData.uv = WALNUT_UV;
  M.quartz.userData.uv = [1.4, 1.4];
  M.oak.userData.uv = [1.2, 1.2];
  M.steel.userData.uv = [0.5, 0.5];
  const glow = (hex, k) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k) });
  M.dispGreen = glow(0x58ff9a, 0.16);   /* bright, it read as a dash after the words that pass over it */
  M.dispBlue = glow(0x5ab8ff, 1.5);

  /* ---------- geometry: rounded edges, world-space box mapping (grain runs on across fronts) ---------- */
  /* The kitchen is built zone by zone (walls, each run of cabinets, the island, each stool...).
     A zone is one group, so it can rise from the plan on its own; inside a zone, static geometry is merged per material. */
  const zones = new Map();
  let Z = null;
  function zone(name) {
    if (!zones.has(name)) { const group = new THREE.Group(); scene.add(group); zones.set(name, { name, group, batches: new Map(), s: 1 }); }
    Z = zones.get(name);
    return Z;
  }
  const put = (g, m) => { if (!Z.batches.has(m)) Z.batches.set(m, []); Z.batches.get(m).push(g); };
  const UPY = new THREE.Vector3(0, 1, 0);
  function projUV(g, su, sv, ou = 0, ov = 0) {
    const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
      let u, v;
      if (ax >= ay && ax >= az) { u = p.getZ(i); v = p.getY(i); }
      else if (ay >= az) { u = p.getX(i); v = p.getZ(i); }
      else { u = p.getX(i); v = p.getY(i); }
      uv.setXY(i, u / su + ou, v / sv + ov);
    }
  }
  const hash = (a) => { const v = Math.sin(a * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
  function B(m, x0, x1, y0, y1, z0, z1, r = 0, ofs = null) {
    const w = x1 - x0, h = y1 - y0, d = z1 - z0;
    const rr = Math.min(r, w * 0.45, h * 0.45, d * 0.45);
    const g = rr > 0.0008 ? new RoundedBoxGeometry(w, h, d, 2, rr) : new THREE.BoxGeometry(w, h, d);
    g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    if (m.userData.uv) {
      const o = ofs || [hash(x0 * 3.1 + z0 * 7.7 + y0 * 1.3), 0];
      projUV(g, m.userData.uv[0], m.userData.uv[1], o[0], o[1]);
    }
    put(g, m);
    return g;
  }
  function C(m, rt, rb, h, x, y, z, o = {}) {
    const g = new THREE.CylinderGeometry(rt, rb, h, o.seg || 28, 1, !!o.open, o.ts || 0, o.tl || Math.PI * 2);
    if (o.rx) g.rotateX(o.rx);
    if (o.rz) g.rotateZ(o.rz);
    if (o.ry) g.rotateY(o.ry);
    g.translate(x, y, z);
    put(g, m);
    return g;
  }
  const lathe = (pts, seg, ps, pl) => new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), seg, ps || 0, pl || Math.PI * 2);

  /* ---------- layout constants (metres) ---------- */
  const CT = 0.92, KICK = 0.10, G = 0.0025, RF = 0.0035;
  const ST3 = [[0.105, 0.43], [0.4335, 0.66], [0.6635, 0.885]];

  function barZ(cx, cy, zf, dir, len) {
    const off = 0.03;
    C(M.bronze, 0.0065, 0.0065, len, cx, cy, zf + dir * off, { seg: 16, rz: Math.PI / 2 });
    for (const s of [-1, 1]) C(M.bronze, 0.0045, 0.0045, off, cx + s * (len / 2 - 0.025), cy, zf + dir * off / 2, { seg: 10, rx: Math.PI / 2 });
  }
  function barX(cz, cy, xf, dir, len) {
    const off = 0.03;
    C(M.bronze, 0.0065, 0.0065, len, xf + dir * off, cy, cz, { seg: 16, rx: Math.PI / 2 });
    for (const s of [-1, 1]) C(M.bronze, 0.0045, 0.0045, off, xf + dir * off / 2, cy, cz + s * (len / 2 - 0.025), { seg: 10, rz: Math.PI / 2 });
  }
  function frontZ(x0, x1, y0, y1, zf, dir, pull = 'top', m = M.walnut) {
    B(m, x0 + G, x1 - G, y0 + G, y1 - G, dir > 0 ? zf - 0.02 : zf, dir > 0 ? zf : zf + 0.02, RF, [hash(x0 * 5.3 + zf), 0]);
    if (pull) barZ((x0 + x1) / 2, pull === 'top' ? y1 - 0.055 : (y0 + y1) / 2, zf, dir, Math.min(0.46, Math.max(0.2, (x1 - x0) * 0.6)));
  }
  function frontX(z0, z1, y0, y1, xf, dir, pull = 'top', m = M.walnut) {
    B(m, dir > 0 ? xf - 0.02 : xf, dir > 0 ? xf : xf + 0.02, y0 + G, y1 - G, z0 + G, z1 - G, RF, [hash(z0 * 5.3 + xf), 0]);
    if (pull) barX((z0 + z1) / 2, pull === 'top' ? y1 - 0.055 : (y0 + y1) / 2, xf, dir, Math.min(0.46, Math.max(0.2, (z1 - z0) * 0.6)));
  }

  /* ---------- drawers: each one is its own small group, so it can slide open on a click ---------- */
  const drawers = [];
  let BIN = null;
  const pullGeos = new Map();
  function pullGeo(len) {
    const key = Math.round(len * 1000);
    if (!pullGeos.has(key)) {
      const parts = [new THREE.CylinderGeometry(0.0065, 0.0065, len, 16).rotateZ(Math.PI / 2).translate(0, 0, 0.03)];
      for (const sx of [-1, 1]) parts.push(new THREE.CylinderGeometry(0.0045, 0.0045, 0.03, 10).rotateX(Math.PI / 2).translate(sx * (len / 2 - 0.025), 0, 0.015));
      pullGeos.set(key, mergeGeometries(parts.map((q) => q.toNonIndexed())));
    }
    return pullGeos.get(key);
  }
  // axis 'z': the front lies in an x-y plane at z = f; axis 'x': in a z-y plane at x = f. dir is the way the drawer opens.
  function drawer(axis, a0, a1, y0, y1, f, dir, kind) {
    const w = a1 - a0, h = y1 - y0, ca = (a0 + a1) / 2, cy = (y0 + y1) / 2, grp = new THREE.Group();
    if (axis === 'z') { grp.position.set(ca, cy, f); grp.rotation.y = dir > 0 ? 0 : Math.PI; }
    else { grp.position.set(f, cy, ca); grp.rotation.y = (dir * Math.PI) / 2; }
    grp.updateMatrix();
    // the front is mapped in world space, so the grain runs on from one front to the next, then moved into the drawer's own frame
    const g = axis === 'z' ? new RoundedBoxGeometry(w - 2 * G, h - 2 * G, 0.02, 2, RF) : new RoundedBoxGeometry(0.02, h - 2 * G, w - 2 * G, 2, RF);
    if (axis === 'z') g.translate(ca, cy, f - dir * 0.01); else g.translate(f - dir * 0.01, cy, ca);
    projUV(g, WALNUT_UV[0], WALNUT_UV[1], hash(a0 * 5.3 + f), 0);
    g.applyMatrix4(grp.matrix.clone().invert());
    const front = new THREE.Mesh(g, M.walnut);
    front.castShadow = front.receiveShadow = true;
    const pull = new THREE.Mesh(pullGeo(Math.min(0.46, Math.max(0.2, w * 0.6))), M.bronze);
    pull.position.y = h / 2 - 0.055;
    pull.castShadow = true;
    grp.add(front, pull);
    Z.group.add(grp);
    const out = new THREE.Vector3(0, 0, 1).applyAxisAngle(UPY, grp.rotation.y);
    const d = { grp, front, pull, w, h, kind, depth: 0.46, travel: 0.4, home: grp.position.clone(), out, mid: grp.position.clone().addScaledVector(out, 0.18), o: 0, v: 0, goal: 0, lit: 0, inner: null };
    front.userData.drawer = pull.userData.drawer = d;
    drawers.push(d);
    return d;
  }
  const KINDS = ['pots', 'plates', 'cutlery'];   // bottom, middle, top
  const drawersZ = (x0, x1, zf, dir, kinds = KINDS) => ST3.forEach(([a, b], i) => drawer('z', x0, x1, a, b, zf, dir, kinds[i]));
  const drawersX = (z0, z1, xf, dir, kinds = KINDS) => ST3.forEach(([a, b], i) => drawer('x', z0, z1, a, b, xf, dir, kinds[i]));

  /* ---------- floor: porcelain with relief, roughness, ambient occlusion and a planar reflection ---------- */
  const fw = 7.3, fd = 5.95;
  const floorGeo = new THREE.PlaneGeometry(fw, fd);
  floorGeo.setAttribute('uv1', floorGeo.attributes.uv.clone());
  { const uv = floorGeo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * fw / 1.2, uv.getY(i) * fd / 1.2); }
  floorGeo.rotateX(-Math.PI / 2);
  floorGeo.translate(-4.35 + fw / 2, 0, -2.35 + fd / 2);
  const STOOLS = [-1.18, -0.52, 0.14, 0.80].map((x, i) => [x, 0.80 + (i % 2 ? 0.03 : -0.02), (i - 1.5) * 0.06 + (i === 2 ? 0.1 : 0)]);
  const aoTex = (() => {
    const W = 146, H = 119;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const g = c.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, W, H);
    const X = (x) => ((x + 4.35) / fw) * W, Z = (z) => ((z + 2.35) / fd) * H;
    const rect = (x0, x1, z0, z1, a) => { g.fillStyle = 'rgba(0,0,0,' + a + ')'; g.fillRect(X(x0), Z(z0), X(x1) - X(x0), Z(z1) - Z(z0)); };
    rect(-1.66, 1.26, -0.66, 0.40, 0.5);
    rect(-3.05, 2.95, -2.35, -1.62, 0.5);
    rect(2.22, 2.95, -2.35, -0.45, 0.5);
    rect(-4.35, -3.64, -1.6, 1.95, 0.5);
    rect(-4.35, 2.95, -2.35, -2.25, 0.25);
    STOOLS.forEach(([sx, sz]) => { g.fillStyle = 'rgba(0,0,0,.32)'; g.beginPath(); g.arc(X(sx), Z(sz), (0.28 / fw) * W, 0, Math.PI * 2); g.fill(); });
    const img = g.getImageData(0, 0, W, H), a = img.data, tmp = new Float32Array(W * H), lum = new Float32Array(W * H);
    for (let i = 0; i < W * H; i++) lum[i] = a[i * 4];
    for (let pass = 0; pass < 3; pass++) {
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0, n = 0; for (let k = -2; k <= 2; k++) { const xx = x + k; if (xx >= 0 && xx < W) { s += lum[y * W + xx]; n++; } } tmp[y * W + x] = s / n; }
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0, n = 0; for (let k = -2; k <= 2; k++) { const yy = y + k; if (yy >= 0 && yy < H) { s += tmp[yy * W + x]; n++; } } lum[y * W + x] = s / n; }
    }
    for (let i = 0; i < W * H; i++) { a[i * 4] = a[i * 4 + 1] = a[i * 4 + 2] = lum[i]; }
    g.putImageData(img, 0, 0);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.NoColorSpace;
    t.channel = 1;
    return t;
  })();
  M.floor = std({ map: T.tile, normalMap: T.tileN, normalScale: V2(0.8), roughnessMap: T.tileR, roughness: 1, aoMap: aoTex, aoMapIntensity: 1, envMapIntensity: 0.45 });
  const reflTarget = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
  const reflMatrix = new THREE.Matrix4();
  const reflU = { tRefl: { value: reflTarget.texture }, uReflMatrix: { value: reflMatrix }, uReflStrength: { value: HQ ? 0.55 : 0 } };
  let reflOn = HQ;
  if (HQ) {
    M.floor.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, reflU);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nuniform mat4 uReflMatrix;\nvarying vec4 vReflCoord;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvReflCoord = uReflMatrix * modelMatrix * vec4( transformed, 1.0 );');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform sampler2D tRefl;\nuniform float uReflStrength;\nvarying vec4 vReflCoord;')
        .replace('#include <opaque_fragment>', `
          if ( uReflStrength > 0.0 ) {
            vec2 ruv = vReflCoord.xy / vReflCoord.w + normal.xy * 0.01;
            vec3 refl = textureLod( tRefl, ruv, 0.5 + roughnessFactor * 7.0 ).rgb;
            float ndv = clamp( dot( normal, normalize( vViewPosition ) ), 0.0, 1.0 );
            float fres = 0.06 + 0.94 * pow( 1.0 - ndv, 5.0 );
            float gloss = clamp( 1.0 - roughnessFactor * 2.4, 0.0, 1.0 );
            outgoingLight += refl * uReflStrength * mix( 0.32, 1.0, fres ) * gloss;
          }
          #include <opaque_fragment>`);
    };
    M.floor.customProgramCacheKey = () => 'floor-planar-reflection';
  }
  const floor = new THREE.Mesh(floorGeo, M.floor);
  floor.receiveShadow = true;
  scene.add(floor);

  /* ---------- room ---------- */
  zone('ground');
  B(M.oak, -4.35, 2.95, -0.02, 0, 3.6, 11);
  B(M.black, -4.35, 2.95, -0.01, 0.004, 3.59, 3.61);
  zone('ceil');
  B(M.ceil, -4.45, 3.05, 2.55, 2.6, -2.45, 11);
  zone('shell');
  B(M.wall, -4.45, -3.95, 0, 2.55, -2.45, -2.35);
  B(M.wall, -3.95, -3.10, 2.05, 2.55, -2.45, -2.35);
  B(M.wall, -3.10, 1.30, 0, 2.55, -2.45, -2.35);
  B(M.wall, 1.30, 2.20, 0, 1.10, -2.45, -2.35);
  B(M.wall, 1.30, 2.20, 2.15, 2.55, -2.45, -2.35);
  B(M.wall, 2.20, 3.05, 0, 2.55, -2.45, -2.35);
  B(M.wall, 2.95, 3.05, 0, 2.55, -2.35, 0.55);
  B(M.wall, 2.95, 3.05, 2.15, 2.55, 0.55, 3.05);
  B(M.wall, 2.95, 3.05, 0, 2.55, 3.05, 11);
  B(M.wall, -4.45, -4.35, 0, 2.55, -2.35, 2.05);
  B(M.wall, -4.45, -4.35, 0, 0.55, 2.05, 3.05);
  B(M.wall, -4.45, -4.35, 2.20, 2.55, 2.05, 3.05);
  B(M.wall, -4.45, -4.35, 0, 2.55, 3.05, 11);
  B(M.trim, -4.35, -4.335, 0, 0.09, 3.05, 11, 0.003);
  B(M.trim, 2.935, 2.95, 0, 0.09, 3.13, 11, 0.003);
  B(M.trim, 2.935, 2.95, 0, 0.09, -0.52, 0.47, 0.003);
  B(M.trim, -4.35, -4.03, 0, 0.09, -2.35, -2.335, 0.003);
  B(M.trim, -3.02, -2.97, 0, 0.09, -2.35, -2.335, 0.003);

  // French door (closed), white with 15 glass panes
  B(M.trim, -3.93, -3.12, 0, 2.03, -2.42, -2.38, 0.004);
  for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) {
    const x0 = -3.85 + c * 0.222, y0 = 0.42 + r * 0.31;
    B(M.glass, x0, x0 + 0.2, y0, y0 + 0.28, -2.38, -2.375);
  }
  B(M.trim, -4.03, -3.95, 0, 2.13, -2.35, -2.33, 0.003);
  B(M.trim, -3.10, -3.02, 0, 2.13, -2.35, -2.33, 0.003);
  B(M.trim, -4.03, -3.02, 2.05, 2.13, -2.35, -2.33, 0.003);
  C(M.black, 0.022, 0.022, 0.05, -3.2, 1.0, -2.35, { rx: Math.PI / 2, seg: 20 });

  function frameRect(x0, x1, y0, y1, z0, z1, t) {
    B(M.trim, x0, x0 + t, y0, y1, z0, z1, 0.003); B(M.trim, x1 - t, x1, y0, y1, z0, z1, 0.003);
    B(M.trim, x0, x1, y0, y0 + t, z0, z1, 0.003); B(M.trim, x0, x1, y1 - t, y1, z0, z1, 0.003);
  }
  B(M.glass, 1.30, 2.20, 1.10, 2.15, -2.42, -2.415);
  frameRect(1.30, 2.20, 1.10, 2.15, -2.415, -2.37, 0.055);
  B(M.trim, 1.73, 1.77, 1.10, 2.15, -2.415, -2.375, 0.003);
  B(M.glass, -4.42, -4.415, 0.55, 2.20, 2.05, 3.05);
  B(M.trim, -4.415, -4.37, 0.55, 2.20, 2.05, 2.105, 0.003); B(M.trim, -4.415, -4.37, 0.55, 2.20, 2.995, 3.05, 0.003);
  B(M.trim, -4.415, -4.37, 0.55, 0.605, 2.05, 3.05, 0.003); B(M.trim, -4.415, -4.37, 2.145, 2.20, 2.05, 3.05, 0.003);
  B(M.trim, -4.415, -4.375, 1.38, 1.42, 2.05, 3.05, 0.003);
  B(M.trim, -4.37, -4.33, 0.47, 2.28, 1.97, 2.05, 0.003); B(M.trim, -4.37, -4.33, 0.47, 2.28, 3.05, 3.13, 0.003);
  B(M.trim, -4.37, -4.33, 2.20, 2.28, 1.97, 3.13, 0.003); B(M.trim, -4.37, -4.30, 0.50, 0.55, 1.97, 3.13, 0.003);
  B(M.glass, 2.985, 2.99, 0.05, 2.12, 0.55, 3.05);
  B(M.trim, 2.95, 3.03, 0, 0.05, 0.55, 3.05); B(M.trim, 2.95, 3.03, 2.10, 2.15, 0.55, 3.05);
  B(M.trim, 2.95, 3.03, 0, 2.15, 0.55, 0.6); B(M.trim, 2.95, 3.03, 0, 2.15, 3.0, 3.05);
  B(M.trim, 2.95, 3.03, 0, 2.15, 1.77, 1.83, 0.003);
  B(M.trim, 2.93, 2.95, 0, 2.23, 0.47, 0.55, 0.003); B(M.trim, 2.93, 2.95, 0, 2.23, 3.05, 3.13, 0.003); B(M.trim, 2.93, 2.95, 2.15, 2.23, 0.47, 3.13, 0.003);

  /* ---------- back run: fronts face +z at z = -1.73 ---------- */
  zone('back');
  B(M.gap, -2.0, -0.70, KICK, 0.89, -2.35, -1.75);
  B(M.gap, 0.06, 2.95, KICK, 0.89, -2.35, -1.75);
  B(M.kick, -2.0, -0.70, 0, KICK, -2.35, -1.80);
  B(M.kick, 0.06, 2.30, 0, KICK, -2.35, -1.80);
  B(M.quartz, -2.0, -0.70, 0.89, CT, -2.35, -1.70, 0.003);
  B(M.quartz, 0.06, 2.95, 0.89, CT, -2.35, -1.70, 0.003);
  drawersZ(-2.0, -1.35, -1.73, 1);
  drawersZ(-1.35, -0.70, -1.73, 1, ['pots', 'plates', 'spices']);
  drawersZ(0.06, 0.66, -1.73, 1);
  frontZ(0.66, 1.30, 0.105, 0.885, -1.73, 1);
  frontZ(1.30, 1.75, 0.105, 0.885, -1.73, 1);
  frontZ(1.75, 2.20, 0.105, 0.885, -1.73, 1);
  frontZ(2.20, 2.30, 0.105, 0.885, -1.73, 1, null);

  // slide-in range: brushed stainless, black glass door and cooktop
  B(M.steel, -0.70, 0.06, 0.0, 0.89, -2.30, -1.72, 0.004);
  B(M.blackGlass, -0.68, 0.04, 0.20, 0.76, -1.72, -1.695, 0.005);
  B(M.steel, -0.68, 0.04, 0.76, 0.87, -1.72, -1.695, 0.004);
  B(M.steel, -0.68, 0.04, 0.03, 0.18, -1.72, -1.695, 0.004);
  C(M.steel, 0.011, 0.011, 0.62, -0.32, 0.815, -1.655, { rz: Math.PI / 2, seg: 18 });
  for (const s of [-1, 1]) C(M.steel, 0.007, 0.007, 0.04, -0.32 + s * 0.29, 0.815, -1.675, { rx: Math.PI / 2, seg: 10 });
  B(M.blackGlass, -0.70, 0.06, 0.89, 0.925, -2.30, -1.70, 0.003);
  B(M.steel, -0.70, 0.06, 0.925, 1.03, -2.33, -2.24, 0.004);
  for (let i = 0; i < 4; i++) C(M.steel, 0.019, 0.019, 0.03, -0.60 + i * 0.075 + (i > 1 ? 0.29 : 0), 0.975, -2.225, { rx: Math.PI / 2, seg: 24 });
  B(M.dispBlue, -0.37, -0.27, 0.962, 0.99, -2.2405, -2.2395);

  // fridge tower: walnut panels, box above, French-door fridge in brushed stainless
  zone('fridge');
  B(M.walnut, -2.97, -2.95, 0, 2.42, -2.35, -1.60, 0.002);
  B(M.walnut, -2.02, -2.00, 0, 2.42, -2.35, -1.60, 0.002);
  B(M.gap, -2.95, -2.02, 1.80, 2.42, -2.35, -1.68);
  B(M.walnut, -2.97, -2.0, 2.42, 2.424, -2.35, -1.60);
  frontZ(-2.95, -2.485, 1.90, 2.42, -1.64, 1, null);
  frontZ(-2.485, -2.02, 1.90, 2.42, -1.64, 1, null);
  B(M.steel, -2.93, -2.04, 0, 1.78, -2.30, -1.71, 0.01);
  B(M.steel, -2.93, -2.487, 0.63, 1.78, -1.71, -1.645, 0.008);
  B(M.steel, -2.483, -2.04, 0.63, 1.78, -1.71, -1.645, 0.008);
  B(M.steel, -2.93, -2.04, 0.02, 0.61, -1.71, -1.645, 0.008);
  B(M.gap, -2.93, -2.04, 0.61, 0.63, -1.70, -1.66);
  for (const x of [-2.525, -2.445]) {
    C(M.steel, 0.012, 0.012, 0.78, x, 1.16, -1.595, { seg: 18 });
    for (const y of [0.79, 1.53]) C(M.steel, 0.007, 0.007, 0.05, x, y, -1.62, { rx: Math.PI / 2, seg: 10 });
  }
  C(M.steel, 0.012, 0.012, 0.6, -2.485, 0.55, -1.595, { rz: Math.PI / 2, seg: 18 });
  B(M.gap, -2.86, -2.65, 1.06, 1.40, -1.646, -1.64);
  B(M.dispGreen, -2.80, -2.71, 1.33, 1.37, -1.6395, -1.638);
  B(M.board, -2.40, -2.13, 1.30, 1.68, -1.645, -1.638, 0.002);
  for (let i = 0; i < 6; i++) B(M.label, -2.37, -2.20 - (i % 3) * 0.02, 1.37 + i * 0.045, 1.373 + i * 0.045, -1.638, -1.637);

  // white uppers on the back wall, LED channel underneath
  zone('back');
  B(M.gap, -2.0, 1.20, 1.44, 2.42, -2.35, -2.0);
  B(M.lacquer, -2.0, 1.20, 1.42, 1.44, -2.35, -2.0);
  B(M.lacquer, 1.18, 1.20, 1.42, 2.42, -2.35, -1.98, 0.002);
  B(M.lacquer, -2.0, 1.20, 2.42, 2.424, -2.35, -1.98);   // top panel: only seen from above, while the kitchen is being built
  for (let i = 0; i < 4; i++) B(M.lacquer, -2.0 + i * 0.8 + G, -1.2 + i * 0.8 - G, 1.421, 2.418, -2.0, -1.98, 0.003);
  B(M.steel, -0.70, 0.06, 1.395, 1.42, -2.20, -2.02, 0.003);

  // quartz backsplash, full height around the window
  B(M.quartz, -2.0, 1.30, CT + 0.001, 1.42, -2.35, -2.344);
  B(M.quartz, 1.30, 2.20, CT + 0.001, 1.10, -2.35, -2.344);
  B(M.quartz, 2.20, 2.95, CT + 0.001, 2.42, -2.35, -2.344);
  B(M.quartz, 1.20, 1.30, 1.42, 2.42, -2.35, -2.344);
  B(M.quartz, 1.30, 2.20, 2.15, 2.42, -2.35, -2.344);
  B(M.quartz, 1.28, 2.22, 1.08, 1.105, -2.45, -2.33, 0.003);
  zone('right');
  B(M.quartz, 2.944, 2.95, CT + 0.001, 1.42, -2.35, -0.55);
  zone('back');

  // sink and matte black faucet
  B(M.sink, 1.47, 2.03, CT, CT + 0.0015, -2.24, -1.82);
  C(M.black, 0.026, 0.03, 0.30, 1.75, CT + 0.15, -2.26, { seg: 24 });
  { const g = new THREE.TorusGeometry(0.11, 0.0135, 14, 48, Math.PI); g.rotateY(Math.PI / 2); g.translate(1.75, CT + 0.30, -2.26 + 0.11); put(g, M.black); }
  C(M.black, 0.017, 0.015, 0.09, 1.75, CT + 0.255, -2.04, { seg: 20 });
  B(M.black, 1.785, 1.80, CT + 0.20, CT + 0.27, -2.27, -2.25, 0.003);

  /* ---------- right run: fronts face -x at x = 2.33 ---------- */
  zone('right');
  B(M.gap, 2.35, 2.95, KICK, 0.89, -1.70, -0.57);
  B(M.kick, 2.42, 2.95, 0, KICK, -1.70, -0.57);
  B(M.quartz, 2.30, 2.95, 0.89, CT, -1.70, -0.55, 0.003);
  B(M.walnut, 2.31, 2.95, 0, 0.89, -0.57, -0.55, 0.002);
  drawersX(-1.70, -1.12, 2.33, -1);
  drawersX(-1.12, -0.57, 2.33, -1, ['pots', 'mugs', 'cutlery']);
  B(M.gap, 2.62, 2.95, 1.44, 2.42, -1.75, -0.57);
  B(M.lacquer, 2.62, 2.95, 1.42, 1.44, -1.75, -0.57);
  B(M.lacquer, 2.60, 2.95, 1.42, 2.42, -0.57, -0.55, 0.002);
  B(M.lacquer, 2.60, 2.95, 1.42, 2.42, -1.77, -1.75, 0.002);
  B(M.lacquer, 2.60, 2.95, 2.42, 2.424, -1.77, -0.55);
  B(M.lacquer, 2.60, 2.62, 1.421, 2.418, -1.75 + G, -1.16 - G, 0.003);
  B(M.lacquer, 2.60, 2.62, 1.421, 2.418, -1.16 + G, -0.57 - G, 0.003);
  { const g = lathe([[0, 0], [0.11, 0], [0.12, 0.02], [0.12, 0.11], [0.09, 0.13], [0.085, 0.30], [0.095, 0.33], [0, 0.34]], 40); g.translate(2.58, CT, -2.08); put(g, M.appliance);
    C(M.black, 0.07, 0.07, 0.02, 2.58, CT + 0.345, -2.08, { seg: 28 }); }
  B(M.black, 2.48, 2.82, CT, CT + 0.32, -1.25, -0.88, 0.03);
  B(M.blackGlass, 2.474, 2.482, CT + 0.04, CT + 0.27, -1.22, -0.91, 0.003);

  /* ---------- island ---------- */
  zone('island');
  B(M.quartz, -1.54, 1.16, 0.89, 0.94, -0.55, 0.55, 0.004);
  B(M.quartz, -1.54, -1.49, 0, 0.89, -0.55, 0.55, 0.004);
  B(M.gap, -1.49, 1.10, KICK, 0.89, -0.10, 0.25);
  B(M.gap, -1.49, -0.10, KICK, 0.89, -0.53, -0.10);
  B(M.gap, 0.50, 1.10, KICK, 0.89, -0.53, -0.10);
  B(M.gap, -0.10, 0.50, KICK, 0.48, -0.53, -0.10);
  for (let i = 0; i < 4; i++) { const w = 2.59 / 4; B(M.walnut, -1.49 + i * w + (i ? G : 0), -1.49 + (i + 1) * w - (i < 3 ? G : 0), KICK, 0.89, 0.25, 0.27, RF); }
  B(M.walnut, 1.10, 1.13, 0, 0.89, -0.55, 0.27, 0.003);
  B(M.kick, -1.49, 1.10, 0, KICK, -0.46, 0.18);
  // the bin pull-out: the full-height front on the aisle side of the island, next to its end, with two bins (waste and recycling)
  { const tb = drawer('z', 0.50, 1.10, 0.105, 0.885, -0.55, -1, 'bins'); tb.depth = 0.5; tb.travel = 0.44; BIN = tb;
    tb.pull.geometry = pullGeo(0.2); }   // the small pull, like on the other island drawers
  drawersZ(-0.70, -0.10, -0.55, -1, ['pots', 'plates', 'spices']);
  drawer('z', -0.10, 0.50, 0.105, 0.475, -0.55, -1, 'pots');
  frontZ(-1.49, -1.095, 0.105, 0.885, -0.55, -1);
  frontZ(-1.095, -0.70, 0.105, 0.885, -0.55, -1);
  B(M.walnut, -0.10, 0.50, 0.48, 0.50, -0.55, -0.10);
  B(M.walnut, -0.12, -0.10, 0.48, 0.89, -0.55, -0.10);
  B(M.walnut, 0.50, 0.52, 0.48, 0.89, -0.55, -0.10);
  B(M.black, -0.08, 0.48, 0.50, 0.83, -0.52, -0.12, 0.008);
  B(M.blackGlass, -0.075, 0.36, 0.52, 0.81, -0.527, -0.52, 0.004);
  B(M.dispBlue, 0.39, 0.45, 0.755, 0.775, -0.5265, -0.5255);

  /* ---------- stools: domed base, gas lift, foot ring, upholstered bucket seat ---------- */
  STOOLS.forEach(([sx, sz, rot], i) => {
    zone('stool' + i);
    const parts = [];
    const add = (g, m) => parts.push([g, m]);
    add(lathe([[0, 0], [0.222, 0], [0.226, 0.006], [0.218, 0.015], [0.15, 0.03], [0.06, 0.045], [0.03, 0.05], [0, 0.05]], 56), M.black);
    add(new THREE.CylinderGeometry(0.024, 0.026, 0.52, 28).translate(0, 0.31, 0), M.black);
    add(new THREE.CylinderGeometry(0.034, 0.034, 0.12, 28).translate(0, 0.62, 0), M.black);
    add(new THREE.TorusGeometry(0.165, 0.0095, 14, 64).rotateX(Math.PI / 2).translate(0, 0.30, 0), M.black);
    for (let k = 0; k < 3; k++) add(new THREE.CylinderGeometry(0.006, 0.006, 0.14, 10).rotateZ(Math.PI / 2).translate(0.095, 0.30, 0).rotateY(k * 2.094), M.black);
    add(new THREE.CylinderGeometry(0.09, 0.06, 0.03, 36).translate(0, 0.675, 0), M.black);
    add(lathe([[0, 0], [0.17, 0], [0.2, 0.012], [0.213, 0.035], [0.209, 0.058], [0.16, 0.066], [0, 0.066]], 56).translate(0, 0.69, 0), M.fabric);
    add(lathe([[0.205, 0], [0.215, 0.05], [0.223, 0.14], [0.225, 0.22], [0.219, 0.268], [0.207, 0.282], [0.196, 0.27], [0.199, 0.2], [0.195, 0.1], [0.188, 0.05], [0.185, 0]], 48, -2.0, 4.0).translate(0, 0.72, 0), M.fabric);
    parts.forEach(([g, m]) => { g.rotateY(rot); g.translate(sx, 0, sz); put(g, m); });
  });

  /* ---------- linear pendant ---------- */
  zone('pendant');
  const PX = -0.19;
  B(M.black, PX - 0.80, PX + 0.80, 1.775, 1.82, -0.0175, 0.0175, 0.006);
  B(M.black, PX - 0.30, PX + 0.30, 2.53, 2.55, -0.05, 0.05);
  for (const s of [-1, 1]) {
    C(M.black, 0.05, 0.05, 0.02, PX + s * 0.30, 2.54, 0, { seg: 28 });
    C(M.black, 0.0016, 0.0016, 0.71, PX + s * 0.28, 2.175, 0, { seg: 6 });
  }

  /* ---------- coffee wall: fronts face +x at x = -3.75 ---------- */
  zone('coffee');
  B(M.gap, -4.35, -3.77, KICK, 0.89, -1.50, 1.85);
  B(M.kick, -4.35, -3.80, 0, KICK, -1.50, 1.85);
  B(M.quartz, -4.35, -3.72, 0.89, CT, -1.52, 1.0, 0.003);
  B(M.walnut, -4.35, -3.73, 0.89, CT, 1.0, 1.85, 0.002);
  B(M.walnut, -4.35, -3.73, 0, 0.89, -1.52, -1.50, 0.002);
  B(M.walnut, -4.35, -3.73, 0, 2.42, 1.85, 1.87, 0.002);
  [[-1.50, -0.70], [-0.70, 0.15], [0.15, 1.0], [1.0, 1.85]].forEach(([z0, z1], i) => {
    drawersX(z0, z1, -3.75, 1, i < 2 ? KINDS : ['jars', 'mugs', 'pods']);   // near the coffee nook: jars, cups, capsules
  });
  B(M.lacquer, -4.35, -4.0, 1.42, 1.44, -1.50, 1.0);
  B(M.gap, -4.35, -4.0, 1.44, 2.42, -1.50, 1.0);
  B(M.lacquer, -4.35, -3.98, 1.42, 2.42, -1.52, -1.50, 0.002);
  B(M.lacquer, -4.35, -3.98, 2.42, 2.424, -1.52, 1.0);
  for (let i = 0; i < 3; i++) { const z0 = -1.50 + i * (2.5 / 3); B(M.lacquer, -4.0, -3.98, 1.421, 2.418, z0 + G, z0 + 2.5 / 3 - G, 0.003); }
  B(M.quartz, -4.35, -4.344, CT + 0.001, 1.42, -1.50, 1.0);
  // the coffee nook
  B(M.walnut, -4.35, -4.33, 0.92, 2.42, 1.02, 1.83);
  B(M.walnut, -4.35, -3.75, 0.92, 2.42, 1.0, 1.02, 0.002);
  B(M.walnut, -4.35, -3.75, 0.92, 2.42, 1.83, 1.85, 0.002);
  B(M.walnut, -4.35, -3.75, 2.40, 2.42, 1.0, 1.85, 0.002);
  for (const y of [1.48, 1.78, 2.06]) B(M.walnut, -4.33, -3.80, y, y + 0.02, 1.06, 1.79, 0.002);
  B(M.trim, -3.80, -3.765, 2.36, 2.40, 1.06, 1.79, 0.003);
  { const g = lathe([[0, 0], [0.075, 0], [0.086, 0.02], [0.09, 0.08], [0.082, 0.14], [0.062, 0.18], [0.03, 0.2], [0, 0.205]], 40); g.translate(-4.06, CT, 1.17); put(g, M.steel);
    const h = new THREE.TorusGeometry(0.07, 0.009, 10, 24, Math.PI); h.rotateY(Math.PI / 2); h.translate(-4.06, CT + 0.16, 1.17); put(h, M.black); }
  B(M.black, -4.24, -3.94, CT, CT + 0.03, 1.30, 1.56, 0.006);
  B(M.steel, -4.30, -4.14, CT, CT + 0.40, 1.30, 1.56, 0.01);
  B(M.black, -4.30, -3.96, CT + 0.33, CT + 0.42, 1.30, 1.56, 0.012);
  C(M.darkGlass, 0.065, 0.07, 0.17, -4.04, CT + 0.115, 1.43, { seg: 28 });
  B(M.black, -4.26, -3.99, CT, CT + 0.29, 1.62, 1.78, 0.015);
  B(M.steel, -4.00, -3.99, CT + 0.20, CT + 0.25, 1.64, 1.76, 0.003);
  for (const z of [1.22, 1.42, 1.62]) {
    C(M.copper, 0.055, 0.055, 0.15, -4.14, 1.50 + 0.075, z, { seg: 32 });
    C(M.label, 0.0555, 0.0555, 0.055, -4.14, 1.50 + 0.07, z, { seg: 32, open: true });
  }

  // nook doors, hinged at their outer edges; their inner face catches the light of the nook
  const doorPullGeo = (() => {
    const parts = [new THREE.CylinderGeometry(0.0065, 0.0065, 0.34, 16)];
    for (const sy of [-1, 1]) { const q = new THREE.CylinderGeometry(0.0045, 0.0045, 0.03, 10); q.rotateZ(Math.PI / 2); q.translate(-0.015, sy * 0.145, 0); parts.push(q); }
    return mergeGeometries(parts.map((q) => q.toNonIndexed()));
  })();
  const doors = [];
  /* real pocket doors: each door pivots on a hinge that runs in a slot inside the side of the cabinet.
     Opened at 90 degrees it lies in its slot, then slides back into it; only its edge and pull stay out front. */
  const DOOR_W = 0.425, SLOT = 0.042;
  function nookDoor(pz, sign, faceZ0) {
    const pivot = new THREE.Group(); pivot.position.set(-3.75, 1.67, pz);
    const g = new RoundedBoxGeometry(0.019, 1.49, DOOR_W, 2, 0.003);
    const zc = sign * (DOOR_W / 2 - SLOT);           // closed: the door covers the face of the cabinet
    g.translate(0.0095, 0, zc);
    g.translate(-3.75, 1.67, pz); projUV(g, WALNUT_UV[0], WALNUT_UV[1], hash(pz * 9.1), 0.31); g.translate(3.75, -1.67, -pz);
    const m = new THREE.Mesh(g, M.walnut); m.castShadow = m.receiveShadow = true; pivot.add(m);
    // vertical brass pull near the meeting edge
    const pull = new THREE.Mesh(doorPullGeo, M.bronze);
    pull.position.set(0.049, -0.12, sign * (DOOR_W - SLOT - 0.045));
    pull.castShadow = true;
    pivot.add(pull);
    const dm = new THREE.MeshBasicMaterial({ map: tDoorGlow, color: 0x000000, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const pg = new THREE.PlaneGeometry(DOOR_W, 1.48);
    if (sign < 0) pg.scale(-1, 1, 1);
    pg.rotateY(-Math.PI / 2);
    pg.translate(-0.0008, 0, zc);
    const pm = new THREE.Mesh(pg, dm); pm.renderOrder = 2; pivot.add(pm);
    Z.group.add(pivot);
    doors.push({ pivot, dm, sign });
  }
  // slots: 25 mm between the outer side panel and an inner pocket panel, on each side
  B(M.walnut, -4.33, -3.765, 0.92, 2.40, 1.045, 1.06, 0.002);
  B(M.walnut, -4.33, -3.765, 0.92, 2.40, 1.79, 1.805, 0.002);
  nookDoor(1.042, 1);
  nookDoor(1.808, -1);

  /* ---------- pot lights in the ceiling ---------- */
  const POTS = [[-1.55, -1.40], [0.25, -1.40], [1.95, -1.40], [-0.95, 0.05], [0.55, 0.05], [-3.45, -0.55], [-3.45, 1.40], [2.45, -0.10]];
  const potGlow = new THREE.MeshBasicMaterial({ color: 0x000000 });
  zone('ceil');
  POTS.forEach(([x, z]) => {
    const ring = new THREE.RingGeometry(0.045, 0.062, 32); ring.rotateX(Math.PI / 2); ring.translate(x, 2.5485, z); put(ring, M.trim);
    Z.group.add(new THREE.Mesh(new THREE.CircleGeometry(0.045, 32).rotateX(Math.PI / 2).translate(x, 2.548, z), potGlow));
  });

  /* ---------- merge the static geometry, zone by zone ---------- */
  for (const zn of zones.values()) {
    for (const [m, list] of zn.batches) {
      const flat = list.map((g) => (g.index ? g.toNonIndexed() : g));
      const merged = mergeGeometries(flat, false);
      list.forEach((g) => g.dispose());
      const mesh = new THREE.Mesh(merged, m);
      mesh.castShadow = m !== M.ceil && m !== M.glass;
      mesh.receiveShadow = true;
      zn.group.add(mesh);
    }
    zn.batches = null;
  }
  // a zone at s = 0 lies flat in the plan; at 1 it stands. The pendant hangs: it comes down from the ceiling instead.
  function setZone(zn, sc) {
    if (zn.s === sc) return false;
    zn.s = sc;
    zn.group.visible = sc > 0.002;
    zn.group.scale.y = Math.max(sc, 0.002);
    if (zn.name === 'pendant') zn.group.position.y = 2.55 * (1 - sc);
    return true;
  }

  /* ---------- LED strips that draw themselves ---------- */
  /* The light they throw is computed per pixel from the distance to the lit part of the strip:
     rounded ends, soft spread, a pool that grows and leads as the strip lights up. No rectangles. */
  const GLOW_FN = {
    // pool on the floor in front of a toe-kick
    floor: 'float d = length(vec2(dx * 1.15, max(p.y, 0.0))); float i = 0.95 * exp(-d / 0.07) + 0.45 * exp(-d / 0.22) + 0.12 * exp(-d / 0.55);',
    // the recessed toe-kick face, brightest right under the strip
    kick: 'float i = (0.2 + 0.8 * exp(-p.y / 0.04)) * exp(-dx / 0.045);',
    // warm light bouncing back from the floor onto the bottom of the fronts
    bounce: 'float i = exp(-p.y / 0.11) * exp(-dx / 0.1);',
    // backsplash under the upper cabinets: bright at the top, soft half-ellipse ends
    wash: 'float d = length(vec2(dx * 1.3, max(p.y, 0.0))); float i = 0.85 * exp(-d / 0.09) + 0.4 * exp(-d / 0.3);',
    // back panel of the coffee nook under each shelf
    back: 'float d = length(vec2(dx * 1.6, max(p.y, 0.0))); float i = 0.8 * exp(-d / 0.06) + 0.35 * exp(-d / 0.18);',
  };
  function glowMaterial(kind) {
    return new THREE.ShaderMaterial({
      uniforms: { uColor: { value: new THREE.Color(0, 0, 0) }, uSeg: { value: new THREE.Vector2(0, 0) }, uEdge: { value: new THREE.Vector4(-1, 1, 1, 0.2) } },
      vertexShader: 'attribute vec2 aP; varying vec2 vP; void main(){ vP = aP; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform vec3 uColor; uniform vec2 uSeg; uniform vec4 uEdge; varying vec2 vP;\n' +
        'void main(){ vec2 p = vP; float dx = max(0.0, max(uSeg.x - p.x, p.x - uSeg.y));\n' + GLOW_FN[kind] +
        // fade to exactly zero before the edges of the quad: no visible border, ever
        '\n float f = uEdge.w; i *= smoothstep(uEdge.x, uEdge.x + f, p.x) * (1.0 - smoothstep(uEdge.y - f, uEdge.y, p.x)) * (1.0 - smoothstep(uEdge.z - f, uEdge.z, p.y));' +
        '\n gl_FragColor = vec4(uColor * i, 1.0); }',
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    });
  }
  // a quad in the strip's local space, with aP = (position along the strip, distance from the light line)
  function quad(corners, ap) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(corners.flat(), 3));
    g.setAttribute('aP', new THREE.Float32BufferAttribute(ap.flat(), 2));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    return g;
  }
  const leds = [];
  const floorDecals = [];
  const glowDecals = [];
  const UP = new THREE.Vector3(0, 1, 0);
  function strip(o) {
    const A = new THREE.Vector3(...o.from), Bv = new THREE.Vector3(...o.to);
    const len = A.distanceTo(Bv);
    const dir = Bv.clone().sub(A).normalize();
    const emit = new THREE.Vector3(...o.emit).normalize();
    const ref = Math.abs(dir.y) > 0.9 ? emit.clone().setY(0).normalize() : UP;
    const zAx = new THREE.Vector3().crossVectors(dir, ref).normalize();
    const yAx = new THREE.Vector3().crossVectors(zAx, dir).normalize();
    const g = new THREE.Group();
    g.position.copy(o.center ? A.clone().lerp(Bv, 0.5) : A);
    g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(dir, yAx, zAx));
    scene.add(g);
    const x0 = o.center ? -len / 2 : 0, xa = x0, xb = x0 + len;
    // the strip itself: a thin diffuser line, the bloom gives it its halo
    const sg = new THREE.BoxGeometry(len, o.thick ?? 0.005, o.width ?? 0.006);
    sg.translate(o.center ? 0 : len / 2, 0, 0);
    const core = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: 0x000000 }));
    g.add(core);
    const decals = [];
    const FEATHER = { floor: 0.3, kick: 0.1, bounce: 0.25, wash: 0.2, back: 0.012 };
    const addDecal = (kind, corners, ap, k, onFloor) => {
      const m = glowMaterial(kind);
      const xs = ap.map((q) => q[0]), ys = ap.map((q) => q[1]);
      m.uniforms.uEdge.value.set(Math.min(...xs), Math.max(...xs), Math.max(...ys), FEATHER[kind]);
      const mesh = new THREE.Mesh(quad(corners, ap), m);
      mesh.renderOrder = 2;
      mesh.visible = false;
      g.add(mesh);
      glowDecals.push(mesh);
      if (onFloor) floorDecals.push(mesh);
      decals.push({ m, k, mesh });
    };
    if (o.floor) {
      const s = Math.sign(new THREE.Vector3(...o.floor).dot(zAx)) || 1;
      const H = o.from[1], yF = -H + 0.002, D = 1.1, mg = 0.7, k0 = -0.012;
      addDecal('floor',
        [[xa - mg, yF, s * k0], [xb + mg, yF, s * k0], [xb + mg, yF, s * D], [xa - mg, yF, s * D]],
        [[xa - mg, k0], [xb + mg, k0], [xb + mg, D], [xa - mg, D]], o.floorK ?? 1.15, true);
      addDecal('kick',
        [[xa - 0.22, -H, -s * 0.009], [xb + 0.22, -H, -s * 0.009], [xb + 0.22, 0.004, -s * 0.009], [xa - 0.22, 0.004, -s * 0.009]],
        [[xa - 0.22, H], [xb + 0.22, H], [xb + 0.22, -0.004], [xa - 0.22, -0.004]], o.kickK ?? 0.75);
      if (o.front) {
        const zf = s * (o.front + 0.0012), y0 = 0.105 - H, y1 = 0.62 - H;
        addDecal('bounce',
          [[xa - 0.45, y0, zf], [xb + 0.45, y0, zf], [xb + 0.45, y1, zf], [xa - 0.45, y1, zf]],
          [[xa - 0.45, 0], [xb + 0.45, 0], [xb + 0.45, y1 - y0], [xa - 0.45, y1 - y0]], o.bounceK ?? 0.11);
      }
    }
    if (o.wash) {
      const s = Math.sign(new THREE.Vector3(...o.wash.dir).dot(zAx)) || 1;
      const zw = s * o.wash.dist, hg = o.wash.h ?? 0.49, mg = o.wash.margin ?? 0.42;
      addDecal(o.wash.kind ?? 'wash',
        [[xa - mg, -hg, zw], [xb + mg, -hg, zw], [xb + mg, 0.004, zw], [xa - mg, 0.004, zw]],
        [[xa - mg, hg], [xb + mg, hg], [xb + mg, 0], [xa - mg, 0]], o.wash.k ?? 0.34);
    }
    let light = null;
    if (o.lum) {
      light = new THREE.RectAreaLight(LED, 0, len, o.lightH ?? 0.02);
      const inv = g.quaternion.clone().invert();
      const zL = emit.clone().applyQuaternion(inv).negate();
      zL.x = 0; zL.normalize();
      const xL = new THREE.Vector3(1, 0, 0);
      const yL = new THREE.Vector3().crossVectors(zL, xL);
      light.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(xL, yL, zL));
      light.position.set(o.center ? 0 : len / 2, 0, 0);
      g.add(light);
    }
    const led = { g, light, len, lum: o.lum || 0, p0: o.p0, p1: o.p1, r: -1 };
    led.set = (r) => {
      if (r === led.r) return;
      led.r = r;
      const vis = r > 0.0005;
      core.visible = vis;
      core.scale.x = Math.max(r, 0.0001);
      const on = smooth(clamp01(r / 0.05));
      core.material.color.copy(LED).multiplyScalar(o.glow ?? 8);
      const a = o.center ? (-len * r) / 2 : 0, b = o.center ? (len * r) / 2 : len * r;
      decals.forEach((d) => {
        d.mesh.visible = vis;
        d.m.uniforms.uSeg.value.set(a, b);
        d.m.uniforms.uColor.value.copy(LED).multiplyScalar(d.k * on);
      });
      if (light) {
        light.color.copy(LED);
        light.intensity = led.lum * on;
        light.width = Math.max(0.001, len * r);
        light.position.x = o.center ? 0 : (len * r) / 2;
      }
    };
    leds.push(led);
    return led;
  }
  const kick = (from, to, out, front, p0, p1, extra = {}) => strip({ from, to, emit: [out[0] * 0.35, -1, out[2] * 0.35], floor: out, front, lum: 40, lightH: 0.025, p0, p1, ...extra });
  kick([-1.47, 0.093, 0.19], [1.08, 0.093, 0.19], [0, 0, 1], 0.08, 0.085, 0.19, { floorK: 1.4, kickK: 0.85, lum: 50, bounceK: 0.14 });
  kick([1.08, 0.093, -0.47], [-1.47, 0.093, -0.47], [0, 0, -1], 0.08, 0.33, 0.39);
  kick([2.41, 0.093, -0.59], [2.41, 0.093, -1.68], [-1, 0, 0], 0.08, 0.30, 0.355);
  kick([2.28, 0.093, -1.79], [0.08, 0.093, -1.79], [0, 0, 1], 0.06, 0.35, 0.40);
  kick([-0.72, 0.093, -1.79], [-1.98, 0.093, -1.79], [0, 0, 1], 0.06, 0.40, 0.425);
  kick([-3.79, 0.093, -1.48], [-3.79, 0.093, 1.83], [1, 0, 0], 0.04, 0.50, 0.58);
  const under = (from, to, toWall, p0, p1) => strip({ from, to, emit: [toWall[0] * 0.3, -1, toWall[2] * 0.3], lum: 46, lightH: 0.022, p0, p1, wash: { dir: toWall, dist: 0.0725, k: 0.36 } });
  under([1.18, 1.413, -2.27], [0.08, 1.413, -2.27], [0, 0, -1], 0.405, 0.43);
  under([-0.72, 1.413, -2.27], [-1.98, 1.413, -2.27], [0, 0, -1], 0.43, 0.46);
  under([2.87, 1.413, -0.58], [2.87, 1.413, -1.74], [1, 0, 0], 0.39, 0.44);
  under([-4.27, 1.413, -1.48], [-4.27, 1.413, 0.98], [-1, 0, 0], 0.53, 0.595);
  // coffee nook: two vertical strips top to bottom, then each shelf, with a soft glow on the back panel below it
  const nookL = strip({ from: [-3.79, 2.385, 1.064], to: [-3.79, 0.94, 1.064], emit: [-0.35, 0, 1], lum: 52, lightH: 0.014, glow: 7, p0: 0.64, p1: 0.70 });
  strip({ from: [-3.79, 2.385, 1.786], to: [-3.79, 0.94, 1.786], emit: [-0.35, 0, -1], lum: 52, lightH: 0.014, glow: 7, p0: 0.64, p1: 0.70 });
  [[2.356, -3.783, 0.546, 0.27, 0.645, 0.665], [2.055, -3.81, 0.519, 0.27, 0.66, 0.68], [1.775, -3.81, 0.519, 0.27, 0.675, 0.695], [1.475, -3.81, 0.519, 0.52, 0.69, 0.71]].forEach(([y, x, dist, h, p0, p1]) =>
    strip({ from: [x, y, 1.065], to: [x, y, 1.785], emit: [0, -1, 0], glow: 6, p0, p1, wash: { dir: [-1, 0, 0], dist, h, margin: 0, kind: 'back', k: 0.55 } }));
  // linear pendant: lights from the centre outwards
  strip({ from: [PX - 0.78, 1.7735, 0], to: [PX + 0.78, 1.7735, 0], emit: [0, -1, 0], center: true, lum: 62, lightH: 0.026, width: 0.026, thick: 0.004, glow: 7, p0: 0.765, p1: 0.83 });

  /* ---------- moonlight, pot lights ---------- */
  const hemi = new THREE.HemisphereLight(0x8094c4, 0x16110c, 0.3);
  scene.add(hemi);
  const moon = new THREE.DirectionalLight(0x9fb4e0, 0.42);
  moon.position.set(7, 4.5, 2.5);
  scene.add(moon);
  const spots = [];
  const spot = (x, z, tx, ty, tz, angle, shadow) => {
    const s = new THREE.SpotLight(POT, 0, 0, angle, 0.9, 2);
    s.position.set(x, 2.52, z);
    s.target.position.set(tx, ty, tz);
    if (shadow) {
      s.castShadow = true;
      s.shadow.mapSize.set(TOP ? 1024 : 512, TOP ? 1024 : 512);
      s.shadow.camera.near = 0.2; s.shadow.camera.far = 4;
      s.shadow.bias = -0.0004; s.shadow.normalBias = 0.02;
    }
    scene.add(s, s.target);
    spots.push(s);
  };
  spot(-0.19, 0.05, -0.19, 0, 0.15, 0.8, true);
  spot(-0.40, -1.40, -0.40, 0.9, -1.95, 0.75, true);
  spot(-3.45, 0.40, -4.05, 0.9, 0.40, 0.8, true);
  renderer.shadowMap.needsUpdate = true;


  /* ---------- the architect's plan, lying on the floor: it draws itself stroke by stroke ---------- */
  const SHEET = { x0: -6.05, x1: 3.95, z0: -3.9, z1: 4.9 };
  const plan = (() => {
    const Y = 0.0045, TXT = SMALL ? 1.45 : 1;
    const CREAM = new THREE.Color(0xF2EEE7), BRASS = new THREE.Color(0xE3CDA6);
    // line weights, as on a real drawing: w is the width on the floor in metres, px the least width on screen
    const ST = {
      frame: { w: 0.010, px: 1.0, c: CREAM, a: 0.3 },
      wall: { w: 0.034, px: 2.2, c: CREAM, a: 1 },
      hatch: { w: 0.006, px: 0.9, c: CREAM, a: 0.3 },
      unit: { w: 0.018, px: 1.5, c: CREAM, a: 0.95 },
      thin: { w: 0.008, px: 1.0, c: CREAM, a: 0.62 },
      faint: { w: 0.006, px: 0.9, c: CREAM, a: 0.36 },
      hidden: { w: 0.008, px: 1.0, c: CREAM, a: 0.5, dash: [0.085, 0.06] },
      over: { w: 0.010, px: 1.1, c: BRASS, a: 0.75, dash: [0.17, 0.075] },
      dim: { w: 0.007, px: 1.0, c: BRASS, a: 0.9 },
    };
    // each layer is drawn over its own share of the time
    const LAYERS = { frame: [0, 0.1], wall: [0, 0.2], hatch: [0.12, 0.27], open: [0.17, 0.3], unit: [0.2, 0.47], fix: [0.36, 0.62], dim: [0.56, 0.85], text: [0.7, 1] };
    const strokes = [], labels = [];
    let layer = 'wall';
    const line = (pts, st) => strokes.push({ pts, st: ST[st], layer });
    const seg = (x0, z0, x1, z1, st) => line([[x0, z0], [x1, z1]], st);
    const rect = (x0, z0, x1, z1, st) => line([[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]], st);
    const arc = (cx, cz, r, a0, a1, st) => {
      const n = Math.max(6, Math.ceil((Math.abs(a1 - a0) * r) / 0.045)), pts = [];
      for (let i = 0; i <= n; i++) { const a = a0 + ((a1 - a0) * i) / n; pts.push([cx + r * Math.cos(a), cz + r * Math.sin(a)]); }
      line(pts, st);
    };
    const circle = (cx, cz, r, st) => arc(cx, cz, r, 0, Math.PI * 2, st);
    const roundRect = (x0, z0, x1, z1, r, st) => {
      const pts = [];
      const corner = (cx, cz, a0) => { for (let i = 0; i <= 6; i++) { const a = a0 + (Math.PI / 2) * (i / 6); pts.push([cx + r * Math.cos(a), cz + r * Math.sin(a)]); } };
      corner(x1 - r, z1 - r, 0); corner(x0 + r, z1 - r, Math.PI / 2); corner(x0 + r, z0 + r, Math.PI); corner(x1 - r, z0 + r, Math.PI * 1.5);
      pts.push(pts[0]);
      line(pts, st);
    };
    const hatch = (x0, z0, x1, z1) => {
      const sp = 0.075;
      for (let c = Math.ceil((x0 - z1) / sp) * sp; c < x1 - z0; c += sp) {
        const xa = Math.max(x0, z0 + c), xb = Math.min(x1, z1 + c);
        if (xb - xa > 0.004) seg(xa, xa - c, xb, xb - c, 'hatch');
      }
    };
    const label = (text, x, z, em, o = {}) => labels.push({ text, x, z, em: em * (o.fixed ? 1 : TXT), layer, ...o });

    // the sheet: border, title block, scale bar
    layer = 'frame';
    rect(SHEET.x0, SHEET.z0, SHEET.x1, SHEET.z1, 'frame');
    rect(0.75, 4.12, SHEET.x1, SHEET.z1, 'frame'); seg(2.72, 4.12, 2.72, SHEET.z1, 'frame');
    seg(-5.6, 4.56, -3.1616, 4.56, 'dim'); for (const m of [0, 0.6096, 1.2192, 2.4384]) seg(-5.6 + m, 4.47, -5.6 + m, 4.56, 'dim');
    seg(-5.6, 4.525, -4.9904, 4.525, 'dim'); seg(-4.3808, 4.525, -3.1616, 4.525, 'dim');

    // walls, cut as on any floor plan: outline and hatching
    layer = 'wall';
    line([[-4.45, -2.45], [-3.95, -2.45], [-3.95, -2.35], [-4.35, -2.35], [-4.35, 2.05], [-4.45, 2.05], [-4.45, -2.45]], 'wall');
    rect(-3.10, -2.45, 1.30, -2.35, 'wall');
    line([[2.20, -2.45], [3.05, -2.45], [3.05, 0.55], [2.95, 0.55], [2.95, -2.35], [2.20, -2.35], [2.20, -2.45]], 'wall');
    line([[-4.45, 3.95], [-4.45, 3.05], [-4.35, 3.05], [-4.35, 3.95]], 'wall');
    line([[2.95, 3.95], [2.95, 3.05], [3.05, 3.05], [3.05, 3.95]], 'wall');
    // break lines where the walls run on into the living room
    for (const x of [-4.4, 3.0]) line([[x - 0.17, 3.95], [x - 0.035, 3.95], [x - 0.012, 3.88], [x + 0.012, 4.02], [x + 0.035, 3.95], [x + 0.17, 3.95]], 'thin');
    layer = 'hatch';
    hatch(-4.45, -2.45, -3.95, -2.35); hatch(-4.45, -2.35, -4.35, 2.05); hatch(-3.10, -2.45, 1.30, -2.35); hatch(2.20, -2.45, 3.05, -2.35);
    hatch(2.95, -2.35, 3.05, 0.55); hatch(-4.45, 3.05, -4.35, 3.95); hatch(2.95, 3.05, 3.05, 3.95);

    layer = 'open';
    // French door beside the fridge: leaf and swing
    seg(-3.95, -2.45, -3.10, -2.45, 'thin'); seg(-3.95, -2.35, -3.10, -2.35, 'thin');
    seg(-3.93, -2.35, -3.93, -1.54, 'unit'); arc(-3.93, -2.35, 0.81, Math.PI / 2, 0, 'thin');
    // windows: the glass between the two faces of the wall
    rect(1.30, -2.45, 2.20, -2.35, 'thin'); seg(1.30, -2.40, 2.20, -2.40, 'thin');
    rect(-4.45, 2.05, -4.35, 3.05, 'thin'); seg(-4.40, 2.05, -4.40, 3.05, 'thin');
    // sliding patio door: two leaves that overlap
    rect(2.95, 0.55, 3.05, 3.05, 'thin'); rect(2.975, 0.6, 3.0, 1.84, 'thin'); rect(3.0, 1.76, 3.025, 3.0, 'thin');

    layer = 'unit';
    // back run and right run: edge of the countertop, line of the fronts, divisions between units
    line([[-2.0, -2.35], [-2.0, -1.70], [-0.70, -1.70], [-0.70, -2.35]], 'unit');
    line([[0.06, -2.35], [0.06, -1.70], [2.30, -1.70], [2.30, -0.55], [2.95, -0.55]], 'unit');
    seg(-2.0, -1.73, -0.70, -1.73, 'thin'); seg(0.06, -1.73, 2.33, -1.73, 'thin'); seg(2.33, -1.73, 2.33, -0.57, 'thin');
    for (const x of [-1.35, 0.66, 1.30, 1.75, 2.20]) seg(x, -2.35, x, -1.73, 'faint');
    seg(2.33, -1.12, 2.95, -1.12, 'faint');
    rect(-0.70, -2.33, 0.06, -1.70, 'unit');                                                   // range
    rect(-2.97, -2.35, -2.00, -1.60, 'unit'); rect(-2.93, -2.30, -2.04, -1.645, 'thin');      // fridge tower
    // island: countertop, then the cabinets underneath as hidden lines
    rect(-1.54, -0.55, 1.16, 0.55, 'unit');
    line([[-1.49, -0.55], [-1.49, 0.27], [1.13, 0.27], [1.13, -0.55]], 'hidden');
    seg(-1.49, -0.10, 1.10, -0.10, 'hidden');
    for (const x of [-1.095, -0.70, -0.10, 0.50]) seg(x, -0.55, x, -0.10, 'hidden');
    // coffee wall: counter, then the tall coffee nook
    line([[-4.35, -1.52], [-3.72, -1.52], [-3.72, 1.0]], 'unit');
    seg(-3.75, -1.50, -3.75, 1.0, 'thin');
    for (const z of [-0.70, 0.15]) seg(-4.35, z, -3.75, z, 'faint');
    rect(-4.35, 1.0, -3.73, 1.87, 'unit');
    seg(-4.35, 1.0, -3.73, 1.87, 'faint'); seg(-4.35, 1.87, -3.73, 1.0, 'faint');

    layer = 'fix';
    for (const x of [-0.51, -0.13]) for (const z of [-2.1, -1.89]) { circle(x, z, 0.095, 'thin'); circle(x, z, 0.04, 'faint'); }
    seg(-0.70, -2.24, 0.06, -2.24, 'faint');
    // sink and tap
    roundRect(1.47, -2.24, 2.03, -1.82, 0.06, 'thin'); roundRect(1.50, -2.21, 2.00, -1.85, 0.04, 'faint'); circle(1.75, -2.03, 0.028, 'thin');
    circle(1.75, -2.275, 0.03, 'thin'); seg(1.75, -2.245, 1.75, -2.07, 'thin');
    // fridge doors and the pocket doors of the coffee nook: how they swing
    arc(-2.93, -1.645, 0.445, 0, Math.PI / 2, 'hidden'); seg(-2.93, -1.645, -2.93, -1.2, 'hidden');
    arc(-2.04, -1.645, 0.445, Math.PI, Math.PI / 2, 'hidden'); seg(-2.04, -1.645, -2.04, -1.2, 'hidden');
    seg(-3.75, 1.042, -3.325, 1.042, 'hidden'); arc(-3.75, 1.042, 0.425, 0, Math.PI / 2, 'hidden');
    seg(-3.75, 1.808, -3.325, 1.808, 'hidden'); arc(-3.75, 1.808, 0.425, 0, -Math.PI / 2, 'hidden');
    STOOLS.forEach(([sx, sz]) => { circle(sx, sz, 0.215, 'thin'); circle(sx, sz, 0.15, 'faint'); });
    // overhead: wall cabinets, linear pendant, recessed lights
    line([[-2.0, -2.35], [-2.0, -2.0], [1.20, -2.0], [1.20, -2.35]], 'over');
    line([[2.95, -1.77], [2.60, -1.77], [2.60, -0.55], [2.95, -0.55]], 'over');
    line([[-4.35, -1.52], [-3.98, -1.52], [-3.98, 1.0]], 'over');
    seg(PX - 0.80, 0, PX + 0.80, 0, 'over'); seg(PX - 0.80, -0.05, PX - 0.80, 0.05, 'dim'); seg(PX + 0.80, -0.05, PX + 0.80, 0.05, 'dim');
    POTS.forEach(([x, z]) => { circle(x, z, 0.05, 'faint'); seg(x - 0.085, z, x + 0.085, z, 'faint'); seg(x, z - 0.085, x, z + 0.085, 'faint'); });
    seg(-4.35, 3.6, 2.95, 3.6, 'hidden');                                                      // where the tile gives way to the wood floor

    // dimensions, in feet and inches, as on any plan drawn here
    layer = 'dim';
    const ft = (v) => { const n = Math.round(v / 0.0254); return Math.floor(n / 12) + '\u2032\u00a0' + (n % 12) + '\u2033'; };
    const tick = (x, z) => seg(x - 0.055, z + 0.055, x + 0.055, z - 0.055, 'dim');
    const chainH = (xs, z, zFrom, em = 0.15) => {
      seg(xs[0] - 0.1, z, xs[xs.length - 1] + 0.1, z, 'dim');
      xs.forEach((x) => { seg(x, zFrom, x, z + (zFrom > z ? -0.09 : 0.09), 'dim'); tick(x, z); });
      for (let i = 0; i < xs.length - 1; i++) label(ft(xs[i + 1] - xs[i]), (xs[i] + xs[i + 1]) / 2, z - 0.125 * TXT, em, { brass: true });
    };
    const chainV = (zs, x, xFrom, em = 0.15) => {
      seg(x, zs[0] - 0.1, x, zs[zs.length - 1] + 0.1, 'dim');
      zs.forEach((z) => { seg(xFrom, z, x + (xFrom > x ? -0.09 : 0.09), z, 'dim'); tick(x, z); });
      for (let i = 0; i < zs.length - 1; i++) label(ft(zs[i + 1] - zs[i]), x - 0.125 * TXT, (zs[i] + zs[i + 1]) / 2, em, { brass: true, rot: true });
    };
    chainH([-4.35, -2.97, -2.0, -0.70, 0.06, 2.95], -2.95, -2.52);
    chainH([-4.35, 2.95], -3.42, -3.02, 0.17);
    chainV([-2.35, -1.52, 1.87, 3.60], -4.98, -4.52);
    chainV([-2.35, 3.60], -5.48, -5.05, 0.17);
    chainH([-1.54, 1.16], 1.34, 0.62);
    chainV([-0.55, 0.55], 1.56, 1.22);
    chainV([-1.70, -0.55], -1.76, -1.60);

    layer = 'text';
    label('CUISINE', -2.62, 0.55, 0.2, { track: 0.32 });
    label('ÎLOT', PX, -0.27, 0.15, { track: 0.3 });
    label('COIN CAFÉ', -3.2, 1.43, SMALL ? 0.14 : 0.105, { track: 0.22, align: 'l' });
    label('RÉFR.', -2.485, -1.97, SMALL ? 0.125 : 0.1, { track: 0.2 });
    label('CUISINIÈRE', -0.32, SMALL ? -1.46 : -1.5, SMALL ? 0.145 : 0.085, { track: 0.2, alpha: SMALL ? 1 : 0.8 });
    label('ÉVIER', 1.75, SMALL ? -1.46 : -1.5, SMALL ? 0.145 : 0.085, { track: 0.2, alpha: SMALL ? 1 : 0.8 });
    label('SALON', -1.9, 4.3, 0.15, { track: 0.32, alpha: 0.8 });
    label('CUISINE AUBE', 0.93, 4.3, 0.115, { track: 0.3, align: 'l', weight: 700, fixed: true });
    label('Plan d’aménagement', 0.92, 4.53, 0.225, { align: 'l', serif: true, fixed: true });
    label('Exemple de plan', 0.93, 4.76, 0.085, { align: 'l', alpha: 0.7, track: 0.06, fixed: true });
    label('ÉCH. ¼″ = 1′', 2.89, 4.3, 0.1, { align: 'l', track: 0.18, brass: true, fixed: true });
    label('PIEDS ET POUCES', 2.89, 4.53, 0.085, { align: 'l', track: 0.18, alpha: 0.75, fixed: true });
    label('FEUILLE A-101', 2.89, 4.76, 0.085, { align: 'l', track: 0.18, alpha: 0.75, fixed: true });
    label('0', -5.6, 4.72, 0.085, { brass: true, fixed: true }); label('4', -4.3808, 4.72, 0.085, { brass: true, fixed: true }); label('8 pi', -3.1616, 4.72, 0.085, { brass: true, fixed: true });

    // when each stroke is drawn: inside a layer the strokes start one after the other and overlap
    const byLayer = {};
    for (const st of strokes) {
      st.len = 0;
      for (let i = 1; i < st.pts.length; i++) st.len += Math.hypot(st.pts[i][0] - st.pts[i - 1][0], st.pts[i][1] - st.pts[i - 1][1]);
      (byLayer[st.layer] = byLayer[st.layer] || []).push(st);
    }
    for (const name of Object.keys(byLayer)) {
      const list = byLayer[name], t0 = LAYERS[name][0], span = LAYERS[name][1] - t0, total = list.reduce((n, st) => n + st.len, 0);
      let cum = 0;
      for (const st of list) { st.t0 = t0 + span * 0.72 * (cum / total); st.t1 = st.t0 + span * 0.28; cum += st.len; }
    }

    // every segment becomes a ribbon lying on the floor
    const pos = [], nrm = [], side = [], wid = [], tim = [], col = [], idx = [];
    const ribbon = (ax, az, bx, bz, ta, tb, st) => {
      const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz);
      if (l < 1e-6) return;
      const base = pos.length / 3;
      for (const [x, z, t] of [[ax, az, ta], [bx, bz, tb]]) for (const sd of [-1, 1]) {
        pos.push(x, Y, z); nrm.push(-dz / l, dx / l); side.push(sd); wid.push(st.w, st.px); tim.push(t); col.push(st.c.r, st.c.g, st.c.b, st.a);
      }
      idx.push(base, base + 1, base + 2, base + 2, base + 1, base + 3);
    };
    for (const sk of strokes) {
      const st = sk.st, pts = sk.pts, n = pts.length, tAt = (dd) => sk.t0 + (sk.t1 - sk.t0) * (dd / sk.len);
      let run = 0;
      for (let i = 1; i < n; i++) {
        const ax = pts[i - 1][0], az = pts[i - 1][1], bx = pts[i][0], bz = pts[i][1], l = Math.hypot(bx - ax, bz - az);
        if (l < 1e-6) continue;
        const ux = (bx - ax) / l, uz = (bz - az) / l;
        if (st.dash) {
          const per = st.dash[0] + st.dash[1];
          for (let k = Math.floor(run / per); k * per < run + l; k++) {
            const a0 = Math.max(k * per, run) - run, a1 = Math.min(k * per + st.dash[0], run + l) - run;
            if (a1 - a0 > 0.004) ribbon(ax + ux * a0, az + uz * a0, ax + ux * a1, az + uz * a1, tAt(run + a0), tAt(run + a1), st);
          }
        } else {
          // square ends, so outlines close cleanly at the corners
          const c0 = i === 1 || st.a >= 1 ? st.w / 2 : 0, c1 = i === n - 1 || st.a >= 1 ? st.w / 2 : 0;
          ribbon(ax - ux * c0, az - uz * c0, bx + ux * c1, bz + uz * c1, tAt(run), tAt(run + l), st);
        }
        run += l;
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('aN', new THREE.Float32BufferAttribute(nrm, 2));
    geo.setAttribute('aS', new THREE.Float32BufferAttribute(side, 1));
    geo.setAttribute('aW', new THREE.Float32BufferAttribute(wid, 2));
    geo.setAttribute('aT', new THREE.Float32BufferAttribute(tim, 1));
    geo.setAttribute('aC', new THREE.Float32BufferAttribute(col, 4));
    geo.setIndex(idx);
    const u = { uDraw: { value: 0 }, uAlpha: { value: 1 }, uPx: { value: 0.002 }, uHead: { value: new THREE.Color(0xFFD9A8) }, tMap: { value: null } };
    const lineMat = new THREE.ShaderMaterial({
      uniforms: u,
      vertexShader: `attribute vec2 aN; attribute float aS; attribute vec2 aW; attribute float aT; attribute vec4 aC;
        uniform float uPx; varying float vS; varying float vHw; varying float vT; varying vec4 vC;
        void main(){
          vec4 mv = modelViewMatrix * vec4(position, 1.0);
          float px = max(-mv.z, 0.05) * uPx;                       // size of one pixel at this depth, in metres
          float hw = max(aW.x * 0.5, aW.y * 0.5 * px) + px;        // never thinner than aW.y pixels, plus one pixel of feather
          vS = aS; vHw = hw / px; vT = aT; vC = aC;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position + vec3(aN.x, 0.0, aN.y) * aS * hw, 1.0);
        }`,
      fragmentShader: `uniform float uDraw; uniform float uAlpha; uniform vec3 uHead;
        varying float vS; varying float vHw; varying float vT; varying vec4 vC;
        void main(){
          float edge = clamp((1.0 - abs(vS)) * vHw - 0.5, 0.0, 1.0);
          float seen = 1.0 - smoothstep(uDraw - 0.004, uDraw, vT);
          float head = seen * exp(-(uDraw - vT) / 0.014) * (1.0 - step(0.9995, uDraw));   // the stroke glows where it is being drawn
          float a = vC.a * edge * seen * uAlpha;
          if (a < 0.004) discard;
          gl_FragColor = vec4(vC.rgb * (1.0 + head * 0.6) + uHead * head * 1.7, min(1.0, a * (1.0 + head)));
        }`,
      transparent: true, depthWrite: false, side: THREE.DoubleSide,
    });
    const group = new THREE.Group();
    group.visible = false;
    const lines = new THREE.Mesh(geo, lineMat);
    lines.frustumCulled = false; lines.renderOrder = 1.5;
    const sw = SHEET.x1 - SHEET.x0, sh = SHEET.z1 - SHEET.z0;
    const paper = new THREE.Mesh(new THREE.PlaneGeometry(sw, sh).rotateX(-Math.PI / 2).translate((SHEET.x0 + SHEET.x1) / 2, 0.0028, (SHEET.z0 + SHEET.z1) / 2),
      new THREE.MeshBasicMaterial({ color: 0xE3CDA6, transparent: true, opacity: 0, depthWrite: false }));
    paper.renderOrder = 1;
    group.add(paper, lines);
    scene.add(group);
    glowDecals.push(paper, lines);
    floorDecals.push(paper, lines);

    // names and figures: written once into a texture with the fonts of the page, then laid flat on the floor
    function buildText() {
      const FS = 64, ROW = 88, AW = 2048, AH = 1024;
      const cv = document.createElement('canvas'); cv.width = AW; cv.height = AH;
      const g = cv.getContext('2d');
      g.fillStyle = '#000'; g.fillRect(0, 0, AW, AH);
      g.fillStyle = '#fff'; g.textBaseline = 'middle';
      const tp = [], tuv = [], tt = [], tc = [], ti = [], count = {}, seen = {};
      labels.forEach((L) => { count[L.layer] = (count[L.layer] || 0) + 1; });
      let cx = 4, cy = 0;
      for (const L of labels) {
        g.font = L.serif ? 'italic 400 ' + FS + 'px "Instrument Serif", Georgia, serif' : (L.weight || 600) + ' ' + FS + 'px "Plus Jakarta Sans", "Helvetica Neue", Arial, sans-serif';
        const track = 'letterSpacing' in g ? (L.track || 0) * FS : 0;
        if ('letterSpacing' in g) g.letterSpacing = track.toFixed(1) + 'px';
        const cw = Math.ceil(g.measureText(L.text).width - track) + 16;
        if (cx + cw > AW - 4) { cx = 4; cy += ROW; }
        g.fillText(L.text, cx + 8, cy + ROW / 2 + 3);
        const k = L.em / FS, w = cw * k, h = ROW * k;
        const R = L.rot ? [0, -1] : [1, 0], Dn = L.rot ? [1, 0] : [0, 1];          // reading direction and "down", in plan (x, z)
        const off = L.align === 'l' ? w / 2 - 8 * k : L.align === 'r' ? 8 * k - w / 2 : 0;
        const ox = L.x + R[0] * off, oz = L.z + R[1] * off, base = tp.length / 3;
        seen[L.layer] = (seen[L.layer] || 0) + 1;
        const t = LAYERS[L.layer][0] + (LAYERS[L.layer][1] - LAYERS[L.layer][0]) * (0.2 + 0.62 * (seen[L.layer] / count[L.layer]));
        const c = L.brass ? BRASS : CREAM;
        for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
          tp.push(ox + (R[0] * sx * w) / 2 + (Dn[0] * sy * h) / 2, Y + 0.0006, oz + (R[1] * sx * w) / 2 + (Dn[1] * sy * h) / 2);
          tuv.push((cx + (sx > 0 ? cw : 0)) / AW, 1 - (cy + (sy > 0 ? ROW : 0)) / AH);
          tt.push(t); tc.push(c.r, c.g, c.b, L.alpha ?? 0.95);
        }
        ti.push(base, base + 1, base + 2, base, base + 2, base + 3);
        cx += cw + 6;
      }
      const tex = new THREE.CanvasTexture(cv);
      tex.colorSpace = THREE.NoColorSpace;
      tex.anisotropy = Math.min(8, maxAniso);
      u.tMap.value = tex;
      const tg = new THREE.BufferGeometry();
      tg.setAttribute('position', new THREE.Float32BufferAttribute(tp, 3));
      tg.setAttribute('uv', new THREE.Float32BufferAttribute(tuv, 2));
      tg.setAttribute('aT', new THREE.Float32BufferAttribute(tt, 1));
      tg.setAttribute('aC', new THREE.Float32BufferAttribute(tc, 4));
      tg.setIndex(ti);
      const text = new THREE.Mesh(tg, new THREE.ShaderMaterial({
        uniforms: u,
        vertexShader: 'attribute float aT; attribute vec4 aC; varying vec2 vUv; varying float vT; varying vec4 vC; void main(){ vUv = uv; vT = aT; vC = aC; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: 'uniform sampler2D tMap; uniform float uDraw; uniform float uAlpha; varying vec2 vUv; varying float vT; varying vec4 vC; void main(){ float a = texture2D(tMap, vUv).r * vC.a * uAlpha * smoothstep(vT, vT + 0.035, uDraw); if (a < 0.004) discard; gl_FragColor = vec4(vC.rgb, a); }',
        transparent: true, depthWrite: false, side: THREE.DoubleSide,
      }));
      text.frustumCulled = false; text.renderOrder = 1.6;
      group.add(text);
      glowDecals.push(text);
      floorDecals.push(text);
      dirty = true;
    }
    const faces = ['600 64px "Plus Jakarta Sans"', '700 64px "Plus Jakarta Sans"', 'italic 400 64px "Instrument Serif"'];
    const fontsReady = document.fonts && document.fonts.load ? Promise.all(faces.map((f) => document.fonts.load(f).catch(() => null))) : Promise.resolve();
    Promise.race([fontsReady, new Promise((res) => setTimeout(res, 2500))]).then(buildText, buildText);
    return { group, paper, u };
  })();

  /* ---------- inside the drawers: a slim dark box, a pale liner, what one keeps there, and two lines of LED ---------- */
  const COL = { bin: [0.3, 0.31, 0.33], blue: [0.1, 0.22, 0.45], side: [0.05, 0.05, 0.055], mat: [0.4, 0.37, 0.33], oak: [0.48, 0.31, 0.17], steel: [0.6, 0.61, 0.63], white: [0.78, 0.77, 0.73], black: [0.02, 0.02, 0.022], copper: [0.6, 0.29, 0.15], cream: [0.7, 0.6, 0.44], green: [0.05, 0.15, 0.1], red: [0.36, 0.06, 0.04], coffee: [0.1, 0.05, 0.03], spice: [0.55, 0.28, 0.07] };
  const CONTENT = {
    cutlery({ box, x0, z0, z1, cw, cd, yb, rnd }) {
      const n = Math.max(3, Math.round(cw / 0.1)), cell = cw / n, zs = z1 - cd * 0.6, hT = 0.04;
      for (let i = 0; i <= n; i++) box(x0 + i * cell - 0.003, x0 + i * cell + 0.003, yb, yb + hT, zs, z1, COL.oak);
      box(x0, x0 + cw, yb, yb + hT, zs - 0.003, zs + 0.003, COL.oak); box(x0, x0 + cw, yb, yb + hT, z1 - 0.006, z1, COL.oak);
      box(x0, x0 + cw, yb, yb + hT, z0, z0 + 0.006, COL.oak); box(x0 - 0.003, x0 + 0.003, yb, yb + hT, z0, zs, COL.oak); box(x0 + cw - 0.003, x0 + cw + 0.003, yb, yb + hT, z0, zs, COL.oak);
      for (let i = 0; i < n; i++) {
        const xc = x0 + (i + 0.5) * cell, kind = i % 3, zl = z1 - zs - 0.03;
        for (let k = 0; k < 4; k++) {
          const dx = (k - 1.5) * Math.min(0.017, cell * 0.17), y = yb + 0.002 + k * 0.0022, za = zs + 0.012 + rnd(i * 7 + k) * 0.012;
          box(xc + dx - 0.005, xc + dx + 0.005, y, y + 0.003, za, za + zl * 0.55, COL.steel);                                  // handle
          const hw = kind === 1 ? 0.007 : 0.0105;                                                                             // a knife blade is narrower than the head of a fork or a spoon
          box(xc + dx - hw, xc + dx + hw, y, y + 0.003, za + zl * 0.55, za + zl * (kind === 1 ? 0.97 : 0.86), COL.steel);
        }
      }
      for (let k = 0; k < 3; k++) {                                                                                             // long utensils at the back
        const z = z0 + 0.035 + k * ((zs - z0 - 0.07) / 2), xs = x0 + 0.02 + rnd(40 + k) * 0.04, len = Math.min(cw - 0.08, 0.3);
        box(xs, xs + len * 0.62, yb + 0.002, yb + 0.012, z - 0.006, z + 0.006, k === 1 ? COL.oak : COL.black);
        box(xs + len * 0.62, xs + len, yb + 0.002, yb + 0.008, z - 0.022, z + 0.022, k === 1 ? COL.oak : COL.steel);
      }
    },
    spices({ cyl, x0, z0, cw, cd, yb }) {
      const nx = Math.max(3, Math.floor(cw / 0.058)), nz = Math.max(3, Math.floor(cd / 0.07)), sx = cw / nx, sz = cd / nz;
      const cols = [COL.spice, COL.red, COL.green, COL.cream, COL.coffee];
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
        const x = x0 + (i + 0.5) * sx, z = z0 + (j + 0.5) * sz;
        cyl(0.021, 0.021, 0.062, x, yb, z, cols[(i * 3 + j * 2) % cols.length], 14);
        cyl(0.0225, 0.0225, 0.016, x, yb + 0.062, z, COL.black, 14);
      }
    },
    plates({ cyl, x0, z0, z1, cw, yb }) {
      const n = Math.max(1, Math.floor(cw / 0.262)), sx = cw / n, zf = z1 - 0.128, zb = z0 + 0.08;
      for (let i = 0; i < n; i++) {
        const x = x0 + (i + 0.5) * sx, k = 5 + (i % 3);
        for (let j = 0; j < k; j++) cyl(0.115 - (j % 2) * 0.002, 0.08, 0.011, x, yb + j * 0.0105, zf, COL.white, 28);          // a stack of plates
        if (i) for (const dz of [-0.06, 0.06]) cyl(0.007, 0.007, 0.075, x0 + i * sx, yb, zf + dz, COL.oak, 8);                // pegs that hold the stacks
      }
      const nb = Math.max(2, Math.floor(cw / 0.16)), sb = cw / nb;
      for (let i = 0; i < nb; i++) for (let j = 0; j < 3; j++) cyl(0.066, 0.038, 0.042, x0 + (i + 0.5) * sb, yb + j * 0.016, zb, i % 2 ? COL.cream : COL.white, 24);   // nested bowls
    },
    pots({ cyl, box, x0, z0, z1, cw, yb }) {
      const n = Math.max(1, Math.floor(cw / 0.262)), sx = cw / n, zc = z1 - 0.128;
      for (let i = 0; i < n; i++) {
        const x = x0 + (i + 0.5) * sx;
        if (i % 2 === 0) {                                                                                                      // a stock pot with its lid
          cyl(0.112, 0.105, 0.115, x, yb, zc, COL.steel, 28); cyl(0.115, 0.115, 0.007, x, yb + 0.115, zc, COL.steel, 28); cyl(0.014, 0.018, 0.02, x, yb + 0.122, zc, COL.black, 12);
        } else {                                                                                                                // two frying pans, one in the other
          cyl(0.118, 0.1, 0.04, x, yb, zc, COL.black, 28); cyl(0.104, 0.09, 0.035, x, yb + 0.022, zc, COL.black, 28);
          box(x - 0.011, x + 0.011, yb + 0.03, yb + 0.042, zc - 0.25, zc - 0.1, COL.black);
        }
      }
      const nb = Math.max(1, Math.floor(cw / 0.2)), sb = cw / nb;                                                              // saucepans behind
      for (let i = 0; i < nb; i++) { const x = x0 + (i + 0.5) * sb + (n > 1 ? 0 : 0.06); cyl(0.068, 0.064, 0.075, x, yb, z0 + 0.08, COL.steel, 24); cyl(0.07, 0.07, 0.006, x, yb + 0.075, z0 + 0.08, COL.steel, 24); cyl(0.011, 0.014, 0.016, x, yb + 0.081, z0 + 0.08, COL.black, 10); }
    },
    mugs({ cyl, box, x0, z0, cw, cd, yb }) {
      const nx = Math.max(3, Math.floor(cw / 0.108)), nz = Math.max(2, Math.floor(cd / 0.115)), sx = cw / nx, sz = cd / nz;
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
        const x = x0 + (i + 0.5) * sx, z = z0 + (j + 0.5) * sz, c = (i + j) % 3 === 0 ? COL.cream : COL.white;
        cyl(0.041, 0.036, 0.088, x, yb, z, c, 20); cyl(0.035, 0.035, 0.002, x, yb + 0.087, z, COL.coffee, 20);
        box(x + 0.037, x + 0.057, yb + 0.02, yb + 0.07, z - 0.005, z + 0.005, c);
      }
    },
    pods({ cyl, box, x0, z0, cw, cd, yb }) {
      const nz = Math.max(3, Math.floor(cd / 0.085)), sz = cd / nz, nx = Math.max(6, Math.floor(cw / 0.043)), sx = cw / nx;
      const cols = [COL.copper, COL.black, COL.cream, COL.green, COL.red];
      for (let j = 0; j < nz; j++) {
        const z = z0 + (j + 0.5) * sz;
        box(x0, x0 + cw, yb, yb + 0.012, z - sz / 2 + 0.004, z - sz / 2 + 0.01, COL.oak);
        for (let i = 0; i < nx; i++) cyl(0.012, 0.0175, 0.03, x0 + (i + 0.5) * sx, yb, z, cols[(Math.floor(i / 3) + j) % cols.length], 12);
      }
    },
    bins({ box, add, x0, z0, cw, cd, yb }) {
      // two tapered bins side by side on a steel frame: dark grey for waste, a blue rim for recycling
      const bw = (cw - 0.05) / 2, bd = Math.min(cd - 0.03, 0.34), bh = 0.42, zc = z0 + cd / 2;
      const prism = (rx, rz, h, x, y, z, c, open) => {   // a square tapered bin: a 4-sided cylinder, turned 45 degrees and squashed to the bin's footprint
        const g = new THREE.CylinderGeometry(1, 0.86, h, 4, 1, open).rotateY(Math.PI / 4).scale(rx, 1, rz).translate(x, y + h / 2, z);
        add(g, c);
      };
      [0, 1].forEach((i) => {
        const xc = x0 + bw / 2 + i * (bw + 0.05);
        prism(bw / 2, bd / 2, bh, xc, yb + 0.01, zc, COL.bin, true);
        prism(bw / 2 - 0.012, bd / 2 - 0.012, bh - 0.08, xc, yb + 0.01, zc, COL.black, false);        // the dark inside
        prism(bw / 2 + 0.006, bd / 2 + 0.006, 0.028, xc, yb + bh - 0.018, zc, i ? COL.blue : COL.bin, true);   // the rim
      });
      box(x0, x0 + cw, yb - 0.004, yb + 0.004, z0 + 0.02, z0 + 0.03, COL.steel); box(x0, x0 + cw, yb - 0.004, yb + 0.004, z0 + cd - 0.03, z0 + cd - 0.02, COL.steel);
      box(x0, x0 + cw, yb - 0.004, yb + 0.004, zc - 0.005, zc + 0.005, COL.steel);
    },
    jars({ cyl, x0, z0, cw, cd, yb }) {
      const nx = Math.max(2, Math.floor(cw / 0.135)), nz = Math.max(2, Math.floor(cd / 0.135)), sx = cw / nx, sz = cd / nz;
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
        const x = x0 + (i + 0.5) * sx, z = z0 + (j + 0.5) * sz;
        cyl(0.052, 0.052, 0.14, x, yb, z, COL.copper, 24); cyl(0.0535, 0.0535, 0.05, x, yb + 0.045, z, COL.cream, 24); cyl(0.05, 0.05, 0.006, x, yb + 0.14, z, COL.black, 24);
      }
    },
  };
  const glowMatOf = () => new THREE.MeshBasicMaterial({ vertexColors: true, color: 0x000000, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  function buildInner(dw) {
    const w = dw.w, h = dw.h, D = dw.depth;
    const wb = w - 0.07, zF = -0.02, zB = zF - D, yb = -h / 2 + 0.045, ys = yb + (dw.kind === 'bins' ? 0.08 : h > 0.3 ? 0.17 : 0.105);
    const parts = [];
    const add = (g, c) => {
      const q = g.index ? g.toNonIndexed() : g, n = q.attributes.position.count, arr = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) arr.set(c, i * 3);
      q.setAttribute('color', new THREE.BufferAttribute(arr, 3));
      parts.push(q);
    };
    const box = (x0, x1, y0, y1, z0, z1, c) => add(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), c);
    const cyl = (rTop, rBot, hh, x, y, z, c, sg = 18) => add(new THREE.CylinderGeometry(rTop, rBot, hh, sg).translate(x, y + hh / 2, z), c);
    box(-wb / 2, -wb / 2 + 0.013, yb - 0.012, ys, zB, zF, COL.side);
    box(wb / 2 - 0.013, wb / 2, yb - 0.012, ys, zB, zF, COL.side);
    box(-wb / 2 + 0.013, wb / 2 - 0.013, yb - 0.012, ys - 0.012, zB, zB + 0.013, COL.side);
    box(-wb / 2 + 0.013, wb / 2 - 0.013, yb - 0.012, yb - 0.0006, zB + 0.013, zF, COL.side);
    add(new THREE.PlaneGeometry(wb - 0.026, D - 0.013, 12, 8).rotateX(-Math.PI / 2).translate(0, yb, (zB + 0.013 + zF) / 2), COL.mat);
    const x0 = -wb / 2 + 0.03, x1 = wb / 2 - 0.03, z0 = zB + 0.035, z1 = zF - 0.02;
    const seed = dw.home.x * 3.7 + dw.home.z * 9.1 + dw.home.y * 5.3;
    CONTENT[dw.kind]({ box, cyl, add, x0, x1, z0, z1, cw: x1 - x0, cd: z1 - z0, yb, ys, rnd: (k) => hash(seed + k) });
    const geo = mergeGeometries(parts, false);
    parts.forEach((q) => q.dispose());
    // the light of the two LED lines that run along the top of the sides, worked out once for every vertex
    const Pp = geo.attributes.position, Nn = geo.attributes.normal, Cc = geo.attributes.color, gl = new Float32Array(Pp.count * 3);
    const lx = wb / 2 - 0.018, ly = dw.kind === 'bins' ? h / 2 - 0.05 : ys - 0.006, lz0 = zB + 0.03, lz1 = zF - 0.01;   // a bin cabinet is lit from under the countertop
    for (let i = 0; i < Pp.count; i++) {
      const x = Pp.getX(i), y = Pp.getY(i), z = Pp.getZ(i), qz = Math.min(lz1, Math.max(lz0, z));
      let e = 0;
      for (const sd of [-1, 1]) {
        const dx = sd * lx - x, dy = ly - y, dz = qz - z, dd = Math.hypot(dx, dy, dz) + 1e-4;
        const nl = (Nn.getX(i) * dx + Nn.getY(i) * dy + Nn.getZ(i) * dz) / dd;
        e += Math.max(0, (nl + 0.35) / 1.35) / (1 + (dd / 0.17) * (dd / 0.17));
      }
      e = Math.min(1.6, e * 1.5);
      gl[i * 3] = Cc.getX(i) * e; gl[i * 3 + 1] = Cc.getY(i) * e; gl[i * 3 + 2] = Cc.getZ(i) * e;
    }
    const geoGlow = new THREE.BufferGeometry();
    geoGlow.setAttribute('position', Pp); geoGlow.setAttribute('normal', Nn); geoGlow.setAttribute('color', new THREE.BufferAttribute(gl, 3));
    const grp = new THREE.Group();
    const base = new THREE.Mesh(geo, M.drawerIn);
    base.castShadow = base.receiveShadow = true;
    base.userData.drawer = dw;
    const glow = new THREE.Mesh(geoGlow, glowMatOf());
    glow.renderOrder = 2;
    const leds2 = new THREE.Mesh(mergeGeometries([-1, 1].map((sd) => new THREE.BoxGeometry(0.004, 0.004, lz1 - lz0).translate(sd * (wb / 2 - 0.0145), ly, (lz0 + lz1) / 2))), new THREE.MeshBasicMaterial({ color: 0x000000 }));
    grp.add(base, glow, leds2);
    dw.grp.add(grp);
    glowDecals.push(glow);
    dw.inner = { grp, base, glow, leds: leds2 };
  }

  /* ---------- opening a drawer: which one is under the pointer, and how it moves ---------- */
  const raycaster = new THREE.Raycaster();
  const pointer = { x: 0, y: 0, inside: false, dirty: false };
  const ndcV = new THREE.Vector2(), hitV = new THREE.Vector3();
  let hovered = null, movedDrawers = false, tNow = 0;
  // solid things that can stand between the eye and a drawer (the carcasses stop short of the fronts)
  const BLOCK = [
    [-2.0, -0.70, 0, 0.89, -2.35, -1.75], [0.06, 2.95, 0, 0.89, -2.35, -1.75], [-0.70, 0.06, 0, 0.92, -2.33, -1.70],
    [-2.0, -0.70, 0.89, 0.92, -2.35, -1.70], [0.06, 2.95, 0.89, 0.92, -2.35, -1.70],
    [2.35, 2.95, 0, 0.89, -1.70, -0.57], [2.30, 2.95, 0.89, 0.92, -1.70, -0.55], [2.31, 2.95, 0, 0.89, -0.57, -0.55],
    [-1.49, 1.10, 0, 0.89, -0.53, 0.27], [-1.54, 1.16, 0.89, 0.94, -0.55, 0.55], [-1.54, -1.49, 0, 0.89, -0.55, 0.55], [1.10, 1.13, 0, 0.89, -0.55, 0.27],
    [-2.97, -2.0, 0, 2.42, -2.35, -1.60],
    [-4.35, -3.77, 0, 0.89, -1.50, 1.85], [-4.35, -3.72, 0.89, 0.92, -1.52, 1.85], [-4.35, -3.73, 0, 0.89, -1.52, -1.50], [-4.35, -3.73, 0, 2.42, 1.85, 1.87], [-4.35, -3.76, 0.92, 2.42, 1.0, 1.85],
    [-0.68, 0.04, 0.03, 0.87, -1.72, -1.69], [-0.63, -0.01, 0.8, 0.83, -1.70, -1.64],   // door and handle of the range stand proud of the fronts
    ...STOOLS.map(([sx, sz]) => [sx - 0.185, sx + 0.185, 0, 1.0, sz - 0.185, sz + 0.185]),
  ].map(([xa, xb, ya, yb, za, zb]) => new THREE.Box3(new THREE.Vector3(xa, ya, za), new THREE.Vector3(xb, yb, zb)));
  function pick(x, y) {
    if (tNow < 0) return null;
    raycaster.setFromCamera(ndcV.set(x, y), camera);
    const list = [];
    for (const dw of drawers) { list.push(dw.front, dw.pull); if (dw.inner && dw.inner.grp.visible) list.push(dw.inner.base); }
    const hit = raycaster.intersectObjects(list, false)[0];
    if (!hit) return null;
    for (const b of BLOCK) if (raycaster.ray.intersectBox(b, hitV) && hitV.distanceTo(raycaster.ray.origin) < hit.distance - 0.025) return null;
    return hit.object.userData.drawer;
  }
  function updateHover() {
    pointer.dirty = false;
    const dw = pointer.inside ? pick(pointer.x, pointer.y) : null;
    if (dw === hovered) return;
    hovered = dw;
    canvas.style.cursor = dw ? 'pointer' : '';
  }
  function hover(x, y) {
    pointer.inside = x !== null && x !== undefined;
    if (pointer.inside) { pointer.x = x; pointer.y = y; }
    pointer.dirty = true;
  }
  function click(x, y) {
    const dw = pick(x, y);
    if (!dw) return false;
    if (dw.goal > 0) dw.goal = 0;
    else if (camera.position.distanceToSquared(dw.mid) > 0.5) dw.goal = 1;
    else return false;
    dirty = true;
    return true;
  }
  function placeDrawer(dw) {
    dw.grp.position.copy(dw.home).addScaledVector(dw.out, dw.o * dw.travel);
    if (dw.o > 0.1 && !dw.inner) buildInner(dw);
    if (dw.inner) {
      dw.inner.grp.visible = dw.o > 0.09;
      const on = smooth(clamp01((dw.o - 0.15) / 0.45));
      dw.inner.glow.material.color.copy(LED).multiplyScalar(1.7 * on);
      dw.inner.leds.material.color.copy(LED).multiplyScalar(7 * on);
      dw.lit = on;
    }
    movedDrawers = true;
  }
  // a critically damped spring: the drawer leaves quickly and settles without bouncing
  function stepDrawers(dt, closeAll) {
    let moving = false;
    for (const dw of drawers) {
      if (closeAll) dw.goal = 0;
      const goal = dw.goal > 0 || dw.auto ? 1 : dw === hovered ? 0.07 : 0;
      if (dw.o !== goal || dw.v !== 0) {
        if (REDUCED || TEST) { dw.o = goal; dw.v = 0; }
        else {
          let left = Math.min(dt, 0.1);
          while (left > 1e-5) { const hh = Math.min(left, 1 / 120); dw.v += ((goal - dw.o) * 110 - dw.v * 21) * hh; dw.o += dw.v * hh; left -= hh; }
          if (Math.abs(goal - dw.o) < 0.0006 && Math.abs(dw.v) < 0.01) { dw.o = goal; dw.v = 0; }
        }
        placeDrawer(dw);
        moving = true;
      } else if (dw.lit < 0) placeDrawer(dw);
    }
    return moving;
  }
  // scripted openings along the film: [drawer, from, to] on the film's own clock; each one closes as the next opens
  const AUTO = [
    [BIN, 0.37, 0.425],                                  // the bin pull-out, as the camera enters the aisle
    [drawers[7], 0.415, 0.465], [drawers[17], 0.455, 0.50],   // down the aisle: back run, island
    [drawers[4], 0.49, 0.535],                           // the back run beside the range
    [drawers[22], 0.515, 0.555], [drawers[25], 0.545, 0.585],   // the coffee wall, before the nook opens
  ];
  function autoDrawers(t) {
    for (const dw of drawers) dw.auto = false;
    if (t > 0) for (const [dw, a, b] of AUTO) if (dw && t >= a && t < b) dw.auto = true;
  }
  if (Q.has('open')) for (const i of Q.get('open').split(',')) if (drawers[+i]) drawers[+i].goal = 1;
  if (Q.has('debug')) window.__k = { drawers, camera, zones, leds, renderer, plan, scene, pick, raycaster: new THREE.Raycaster(), V2: THREE.Vector2 };

  /* ---------- reflections: the kitchen itself as environment (fridge, glass, quartz) ---------- */
  const cubeCam = new THREE.CubeCamera(0.05, 30, cubeRT);
  cubeCam.position.set(-0.4, 1.5, -1.1);
  // a soft studio sky that only this probe sees: while the kitchen is being built, steel and quartz have something to reflect
  const dome = new THREE.Mesh(new THREE.SphereGeometry(24, 24, 12), new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.BackSide }));
  dome.layers.set(1);
  dome.visible = false;
  scene.add(dome);
  cubeCam.layers.enable(1);
  let envSig = -1, envTime = -1e9, envStale = false, lastChange = 0, envEvery = TOP ? 150 : HQ ? 260 : 400;
  function captureEnv() {
    const s = reflU.uReflStrength.value, pv = plan.group.visible;
    reflU.uReflStrength.value = 0;
    plan.group.visible = false;
    cubeCam.update(renderer, scene);
    envRT = pmrem.fromCubemap(cubeRT.texture, envRT);
    reflU.uReflStrength.value = s;
    plan.group.visible = pv;
    scene.environment = envRT.texture;
  }

  /* ---------- planar reflection of the room in the glossy floor ---------- */
  const reflCam = new THREE.PerspectiveCamera();
  const rN = new THREE.Vector3(0, 1, 0), rP = new THREE.Vector3(0, 0, 0);
  const vView = new THREE.Vector3(), vTarget = new THREE.Vector3(), vLook = new THREE.Vector3(), rotM = new THREE.Matrix4();
  const plane = new THREE.Plane(), clipPlane = new THREE.Vector4(), qv = new THREE.Vector4();
  function renderReflection() {
    camera.updateMatrixWorld();
    vView.subVectors(rP, camera.position);
    if (vView.dot(rN) > 0) return;
    vView.reflect(rN).negate().add(rP);
    rotM.extractRotation(camera.matrixWorld);
    vLook.set(0, 0, -1).applyMatrix4(rotM).add(camera.position);
    vTarget.subVectors(rP, vLook).reflect(rN).negate().add(rP);
    reflCam.position.copy(vView);
    reflCam.up.set(0, 1, 0).applyMatrix4(rotM).reflect(rN);
    reflCam.lookAt(vTarget);
    reflCam.near = camera.near; reflCam.far = camera.far;
    reflCam.updateMatrixWorld();
    reflCam.projectionMatrix.copy(camera.projectionMatrix);
    reflMatrix.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
    reflMatrix.multiply(reflCam.projectionMatrix).multiply(reflCam.matrixWorldInverse);
    plane.setFromNormalAndCoplanarPoint(rN, rP).applyMatrix4(reflCam.matrixWorldInverse);
    clipPlane.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
    const e = reflCam.projectionMatrix.elements;
    qv.set((Math.sign(clipPlane.x) + e[8]) / e[0], (Math.sign(clipPlane.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]);
    clipPlane.multiplyScalar(2 / clipPlane.dot(qv));
    e[2] = clipPlane.x; e[6] = clipPlane.y; e[10] = clipPlane.z + 1 - 0.003; e[14] = clipPlane.w;
    const vis = floorDecals.map((m) => m.visible);
    floor.visible = false;
    floorDecals.forEach((m) => { m.visible = false; });
    const prev = renderer.getRenderTarget();
    renderer.setRenderTarget(reflTarget);
    renderer.clear();
    renderer.render(scene, reflCam);
    renderer.setRenderTarget(prev);
    floor.visible = true;
    floorDecals.forEach((m, i) => { m.visible = vis[i]; });
  }

  /* ---------- camera path ---------- */
  const WP = [
    [[1.05, 1.58, 7.60], [-0.45, 0.92, -1.30], 34],   // 0 salon, in the dark
    [[0.62, 1.28, 4.25], [-0.25, 0.52, -0.35], 38],   // 1 the island, floor LEDs
    [[1.95, 1.05, 0.95], [0.00, 0.62, -1.20], 46],    // 2 around the island's end
    [[2.20, 1.10, -1.12], [-2.60, 0.62, -1.12], 54],  // 3 down the aisle, both floor strips
    [[0.20, 1.22, -1.12], [-3.00, 1.00, -0.60], 52],  // 4 along the aisle
    [[-2.10, 1.45, -0.95], [-4.10, 0.95, 0.80], 50],  // 5 turning to the coffee wall
    [[-1.60, 1.52, 2.02], [-4.30, 1.48, 1.92], 44],   // 6 the coffee nook, face on
    [[-0.70, 1.72, 3.75], [-0.90, 0.98, -0.55], 44],  // 7 pulling back
    [[0.15, 1.66, 4.75], [-1.10, 0.98, -1.00], 42],   // 8 the whole kitchen
  ];
  /* on a phone the frame is narrow: in the aisle the camera turns towards the counter, so that its light is in the picture */
  const WPT = WP.map((w, i) => (i === 3 ? [[1.72, 1.36, -0.86], [-1.5, 0.60, -2.35], 54] : i === 4 ? [[0.10, 1.26, -1.02], [-3.00, 1.00, -0.95], 52] : /* the four stools stay in the frame */ i === 7 ? [[-0.42, 1.72, 4.20], [-0.30, 0.98, -0.55], 46] : i === 8 ? [[0.30, 1.66, 5.00], [-0.62, 0.98, -1.00], 44] : w));
  const curves = (W) => [0, 1].map((k) => new THREE.CatmullRomCurve3(W.map((w) => new THREE.Vector3(...w[k])), false, 'centripetal'));
  const [posWide, tgtWide] = curves(WP), [posTall, tgtTall] = curves(WPT);
  const n8 = WP.length - 1;
  const timeMap = monotone(
    [0, 0.05, 0.20, 0.25, 0.31, 0.37, 0.46, 0.505, 0.55, 0.60, 0.715, 0.785, 0.85, 1],
    [0, 0, 1, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8, 8].map((i) => i / n8)
  );
  const camPos = new THREE.Vector3(), camTgt = new THREE.Vector3();

  /* ---------- the prelude: seen from straight above, the plan draws itself; then the camera comes down,
     the plan lies on the floor and the kitchen rises from it, zone after zone ---------- */
  const END = (() => {
    const P0 = new THREE.Vector3(...WP[0][0]), T0 = new THREE.Vector3(...WP[0][1]), o = P0.clone().sub(T0), dist = o.length();
    return { T: T0, d: dist, phi: Math.asin(o.y / dist), th: Math.atan2(o.x, o.z), fov: WP[0][2] };
  })();
  const camBlend = monotone([0, 0.38, 0.62, 0.93, 0.985, 1], [0, 0, 0.5, 0.9, 1, 1]);   // 0 straight above, 1 the opening view from the living room
  const RISE = { shell: [0.5, 0.63], back: [0.58, 0.69], fridge: [0.61, 0.72], right: [0.64, 0.75], coffee: [0.66, 0.78], island: [0.7, 0.81], stool0: [0.755, 0.83], stool1: [0.77, 0.845], stool2: [0.785, 0.86], stool3: [0.8, 0.875], pendant: [0.8, 0.885] };
  const RISE_N = Object.keys(RISE).length;
  const riseEase = (x) => { if (x <= 0) return 0; if (x >= 1) return 1; const c = 1.25, y = x - 1; return 1 + (c + 1) * y * y * y + c * y * y; };   // a little overshoot, then it settles
  const WORK_SKY = new THREE.Color(0xfff3e4), WORK_GROUND = new THREE.Color(0x4a4038), NIGHT_GROUND = new THREE.Color(0x16110c), MOON = new THREE.Color(0x9fb4e0), WORK_KEY = new THREE.Color(0xffeedd);
  // where the sheet can sit on screen: beside the text of its chapter when there is room, otherwise between the title and the note
  const chAEl = document.getElementById('chA');
  let region = null;
  function planRegion() {
    if (region) return region;
    const st = stageEl.getBoundingClientRect(), W = st.width, H = st.height;
    let lr = 0, lb = 0, nt = H, nr = 0;
    chAEl.querySelectorAll('.line').forEach((el) => { const r = el.getBoundingClientRect(); lr = Math.max(lr, r.right - st.left); lb = Math.max(lb, r.bottom - st.top); });
    const note = chAEl.querySelector('.note');
    if (note) { const r = note.getBoundingClientRect(); nt = r.top - st.top; nr = r.right - st.left; }
    const shape = (SHEET.x1 - SHEET.x0) / (SHEET.z1 - SHEET.z0);
    const cands = [
      { x0: Math.max(lr, nr) + 28, x1: W - Math.max(72, W * 0.085), y0: 76, y1: H - 18 },     // beside the title and the note
      { x0: lr + 28, x1: W - Math.max(72, W * 0.085), y0: 76, y1: nt - 14 },                    // beside the title, above the note
      { x0: 10, x1: W - 34, y0: lb + 14, y1: nt - 14 },                                         // between the title and the note
    ];
    let best = null;
    for (const c of cands) { const w = c.x1 - c.x0, h = c.y1 - c.y0; c.k = w > 60 && h > 60 ? Math.min(w / shape, h) : 0; if (!best || c.k > best.k) best = c; }
    if (best.k === 0) best = { x0: 10, x1: W - 10, y0: H * 0.3, y1: H * 0.8 };
    region = { fw: (best.x1 - best.x0) / W, fh: (best.y1 - best.y0) / H, rx: (best.x0 + best.x1) / 2 / W, ry: (best.y0 + best.y1) / 2 / H };
    return region;
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { region = null; dirty = true; });
  function preCamera(a) {
    const asp = camera.aspect, fv = (fovFor(34, asp) * Math.PI) / 180;
    const sw = SHEET.x1 - SHEET.x0, sh = SHEET.z1 - SHEET.z0, scx = (SHEET.x0 + SHEET.x1) / 2, scz = (SHEET.z0 + SHEET.z1) / 2;
    // behind the opening title the plan fills the screen, centred on the kitchen; then the whole sheet settles in its place
    const hv0 = Math.max(6.6, 7.9 / asp);
    const R = planRegion();
    const hv1 = Math.max(sw / (asp * R.fw), sh / R.fh);
    const k = ease(a, 0.035, 0.18);
    const hv = lerp(hv0, hv1, k), tx = lerp(-0.7, scx - (R.rx - 0.5) * hv1 * asp, k), tz = lerp(0.2, scz - (R.ry - 0.5) * hv1, k);
    const bl = camBlend(a);
    const phi = lerp(Math.PI / 2 - 0.002, END.phi, bl), th = END.th * bl, dist = lerp(hv / (2 * Math.tan(fv / 2)), END.d, bl);
    camTgt.set(lerp(tx, END.T.x, bl), END.T.y * bl, lerp(tz, END.T.z, bl));
    camPos.set(camTgt.x + dist * Math.cos(phi) * Math.sin(th), camTgt.y + dist * Math.sin(phi), camTgt.z + dist * Math.cos(phi) * Math.cos(th));
    camera.position.copy(camPos);
    camera.lookAt(camTgt);
    camera.fov = fovFor(lerp(34, END.fov, bl), asp);
  }

  /* ---------- post-processing: AO, bloom, tone mapping, grain ---------- */
  const samples = TEST ? 0 : TOP ? 4 : HQ ? 2 : 0;
  const rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples });
  const composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, camera));
  let gtao = null;
  if (HQ) {
    gtao = new GTAOPass(scene, camera, 16, 16);
    gtao.output = GTAOPass.OUTPUT.Default;
    gtao.blendIntensity = 0.85;
    gtao.updateGtaoMaterial({ radius: 0.3, distanceExponent: 1.6, thickness: 1.2, scale: 1.0, samples: TOP ? 16 : 8, distanceFallOff: 1.0, screenSpaceRadius: false });
    gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: TOP ? 16 : 8 });
    // in the middle tier the occlusion is worked out on half the pixels: it is soft anyway, the saving is large
    if (!TOP) { const gs = gtao.setSize.bind(gtao); gtao.setSize = (w, h) => gs(Math.round(w / 2), Math.round(h / 2)); }
    // light decals are paint, not geometry: keep them out of the occlusion pass
    const gtaoRender = gtao.render.bind(gtao);
    gtao.render = (...args) => {
      const vis = glowDecals.map((m) => m.visible);
      glowDecals.forEach((m) => { m.visible = false; });
      gtaoRender(...args);
      glowDecals.forEach((m, i) => { m.visible = vis[i]; });
    };
    composer.addPass(gtao);
  }
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.16, 0.4, 1.6);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const grade = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uSeed: { value: 0 }, uAspect: { value: 1 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uSeed; uniform float uAspect; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        vec4 c = texture2D(tDiffuse, vUv);
        vec2 d = (vUv - 0.5) * vec2(uAspect, 1.0);
        float v = smoothstep(1.05, 0.25, length(d));
        c.rgb *= mix(0.6, 1.0, v);
        c.rgb += (h(vUv * 1024.0 + uSeed) - 0.5) * 0.02;
        gl_FragColor = c;
      }`,
  });
  composer.addPass(grade);

  /* ---------- sizing, adaptive quality ---------- */
  let quality = 1;
  let crisp = false;   // at rest: one picture in full definition; in motion: fewer pixels, every image on time
  let slow = 0;
  let stageH = 1;
  const stageEl = canvas.parentElement;
  function resize() {
    const w = stageEl.clientWidth, h = stageEl.clientHeight;
    stageH = h;
    region = null;
    const cap = SMALL ? 1.0e6 : TOP ? 2.0e6 : HQ ? 1.4e6 : 1.0e6;   // pixels drawn, at most
    let dpr = Math.min(window.devicePixelRatio || 1, TOP ? 1.5 : HQ ? 1.25 : 1, Math.sqrt(cap / (w * h)));
    dpr = Math.max(0.6, dpr * quality);
    if (crisp) dpr = Math.max(dpr, Math.min(window.devicePixelRatio || 1, 2, Math.sqrt((SMALL ? 1.5e6 : 2.6e6) / (w * h))));
    for (const t of [composer.renderTarget1, composer.renderTarget2]) if (t.samples !== (crisp ? 4 : samples)) { t.samples = crisp ? 4 : samples; t.dispose(); }
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    composer.setPixelRatio(dpr);
    composer.setSize(w, h);
    const rs = TOP ? 0.5 : 0.4;
    reflTarget.setSize(Math.max(64, Math.round(w * dpr * rs)), Math.max(64, Math.round(h * dpr * rs)));
    camera.aspect = w / h;
    grade.uniforms.uAspect.value = Math.min(1.6, w / h);
    dirty = true;
  }
  resize();

  function fovFor(base, aspect) {
    if (aspect >= 1.6) return base;
    const h = 2 * Math.atan(Math.tan((base * Math.PI) / 360) * 1.6);
    const v = (2 * Math.atan(Math.tan(h / 2) / aspect) * 180) / Math.PI;
    return Math.min(80, base + (v - base) * 0.62);
  }

  /* every shader is compiled while the loader is still up: at the start of the film all the furniture is hidden */
  function warmUp() {
    const keep = [...zones.values()].map((zn) => [zn.group, zn.group.visible, zn.group.scale.y, zn.group.position.y]);
    for (const [g] of keep) { g.visible = true; g.scale.y = 1; g.position.y = 0; }
    const tiny = new THREE.BoxGeometry(0.01, 0.01, 0.01);
    tiny.setAttribute('color', new THREE.BufferAttribute(new Float32Array(tiny.attributes.position.count * 3), 3));
    const probes = [new THREE.Mesh(tiny, M.drawerIn), new THREE.Mesh(tiny, glowMatOf())];
    probes.forEach((m) => { m.frustumCulled = false; m.position.y = -3; scene.add(m); });
    plan.group.visible = true;
    for (const L of leds) L.set(1);
    camera.position.set(...WP[8][0]); camera.lookAt(...WP[8][1]); camera.updateProjectionMatrix();
    renderer.shadowMap.needsUpdate = true;
    if (reflOn) renderReflection();
    composer.render();
    probes.forEach((m) => { scene.remove(m); });
    tiny.dispose();
    for (const [g, v, sy, py] of keep) { g.visible = v; g.scale.y = sy; g.position.y = py; }
    renderer.shadowMap.needsUpdate = true;
  }

  let first = true, frames = 0, introClock = 0, introDraw = 0, lampOn = false;
  function render(t, changed, dt, gap = 0) {
    if (!loaded) return;
    const now = performance.now();
    tNow = t;
    if (changed) lastChange = now;
    const pre = t < 0, a = pre ? t + 1 : 1, p = pre ? 0 : t;   // a: progress of the prelude, p: progress of the lighting film
    if (first) warmUp();

    // what moves by itself: the colour of the LEDs, the drawers, the first strokes of the plan
    let busy = false;
    if (!LED.equals(ledGoal)) {
      LED.lerp(ledGoal, REDUCED || TEST ? 1 : 1 - Math.exp(-dt * 7));
      if (Math.abs(LED.r - ledGoal.r) + Math.abs(LED.g - ledGoal.g) + Math.abs(LED.b - ledGoal.b) < 0.003) LED.copy(ledGoal);
      POT.copy(LED);
      for (const L of leds) L.r = -1;
      for (const dw of drawers) dw.lit = -1;
      busy = true;
    }
    if (pointer.dirty || (changed && pointer.inside)) updateHover();
    autoDrawers(t);
    if (stepDrawers(dt, pre)) busy = true;
    if (pre && !first && introDraw < 0.5) {
      // the clock only runs on frames that are really drawn, so a slow start never skips the strokes
      introClock += Math.min(dt, 0.05);
      introDraw = REDUCED || TEST ? 0.5 : 0.5 * (1 - Math.pow(1 - clamp01(introClock / 3.4), 3));
      busy = true;
    }
    const idleEnv = envStale && now - lastChange > 180;
    const still = !changed && !busy && !first && !idleEnv && now - lastChange > 240;
    if (still !== crisp && !TEST) { crisp = still; resize(); }
    if (!changed && !dirty && !idleEnv && !busy) return;
    dirty = false;

    if (pre) preCamera(a);
    else {
      const u = timeMap(p);
      const tall = camera.aspect < 0.8;
      (tall ? posTall : posWide).getPoint(u, camPos);
      (tall ? tgtTall : tgtWide).getPoint(u, camTgt);
      const seg = u * n8, i0 = Math.min(n8 - 1, Math.floor(seg));
      const fov = WP[i0][2] + (WP[i0 + 1][2] - WP[i0][2]) * smooth(seg - i0);
      camera.position.copy(camPos);
      camera.lookAt(camTgt);
      camera.fov = fovFor(fov, camera.aspect);
    }
    camera.updateProjectionMatrix();

    // the kitchen rises from the plan, zone after zone; the ceiling only exists once the camera is under it
    let rise = 0, moved = movedDrawers;
    movedDrawers = false;
    for (const zn of zones.values()) {
      const r = RISE[zn.name];
      const sc = pre && r ? riseEase(lin(a, r[0], r[1])) : 1;
      if (setZone(zn, sc)) moved = true;
      if (r) rise += Math.min(1, sc);
    }
    rise /= RISE_N;
    const ceilOn = !pre || camera.position.y < 2.5;
    zones.get('ceil').group.visible = ceilOn;
    const work = pre ? ease(a, 0.4, 0.54) * (1 - ease(a, 0.84, 0.93)) : 0;   // a neutral working light while the kitchen is built
    const night = pre ? ease(a, 0.8, 0.975) : 1;                              // then the night in which the lighting film starts

    // the plan: its first strokes draw themselves on arrival, the scroll draws the rest
    const planA = pre ? (0.32 + 0.68 * ease(a, 0.03, 0.13)) * (1 - ease(a, 0.83, 0.94)) : 0;
    plan.group.visible = planA > 0.002;
    if (plan.group.visible) {
      plan.u.uDraw.value = Math.max(introDraw, lin(a, 0.015, 0.33));
      plan.u.uAlpha.value = planA;
      plan.u.uPx.value = (2 * Math.tan((camera.fov * Math.PI) / 360)) / Math.max(1, stageH * renderer.getPixelRatio());
      plan.paper.material.opacity = 0.045 * planA * (1 - 0.6 * work);
    }

    let lit = 0;
    for (const L of leds) { const r = ease(p, L.p0, L.p1); L.set(r); lit += r; }
    lit /= leds.length;

    // the coffee nook opens, its light spills onto the inside of the doors
    // pocket doors: they swing open, then slide back into their slots in the cabinet
    const d = ease(p, 0.595, 0.632);
    const slide = ease(p, 0.636, 0.676);
    const ang = d * Math.PI / 2;
    const nookOn = nookL.r > 0 ? smooth(clamp01(nookL.r * 1.4)) : 0;
    for (const dr of doors) {
      const an = dr.sign * ang, x = -3.75 - slide * 0.318;
      if (dr.pivot.rotation.y !== an || dr.pivot.position.x !== x) { dr.pivot.rotation.y = an; dr.pivot.position.x = x; moved = true; }
      dr.dm.color.copy(LED).multiplyScalar(1.35 * nookOn * d * (1 - slide));
    }
    // an open drawer steps aside when the camera comes close
    if (!pre) for (const dw of drawers) if (dw.goal > 0 && !dw.auto && camera.position.distanceToSquared(dw.mid) < 0.5) dw.goal = 0;

    const pots = ease(p, 0.845, 0.91);
    const lamp = spots[0];
    if (work > 0 !== lampOn) {
      lampOn = work > 0;
      if (lampOn) { lamp.position.set(0.5, 11, 6.5); lamp.target.position.set(-0.7, 0, -0.4); lamp.angle = 0.5; lamp.penumbra = 0.45; lamp.decay = 0; lamp.shadow.camera.near = 5; lamp.shadow.camera.far = 19; }
      else { lamp.position.set(-0.19, 2.52, 0.05); lamp.target.position.set(-0.19, 0, 0.15); lamp.angle = 0.8; lamp.penumbra = 0.9; lamp.decay = 2; lamp.shadow.camera.near = 0.2; lamp.shadow.camera.far = 4; }
      lamp.shadow.camera.updateProjectionMatrix();
      moved = true;
    }
    spots.forEach((sp, i) => { sp.intensity = 2.6 * ease(p, 0.845 + i * 0.012, 0.89 + i * 0.012); sp.color.copy(POT); });
    if (lampOn) { lamp.intensity = 0.95 * work; lamp.color.copy(WORK_KEY); }
    dome.visible = work > 0.002;
    if (dome.visible) dome.material.color.copy(WORK_SKY).multiplyScalar(0.38 * work);
    potGlow.color.copy(POT).multiplyScalar(6 * pots).addScalar(0.035 * (1 - pots));
    hemi.intensity = night * (0.3 - 0.12 * lit + 0.06 * pots) + 0.5 * work;
    hemi.color.setRGB(0.50 + 0.45 * lit, 0.58 + 0.25 * lit, 0.77 - 0.15 * lit).lerp(WORK_SKY, work);
    hemi.groundColor.copy(NIGHT_GROUND).lerp(WORK_GROUND, work);
    moon.intensity = night * 0.42 * (1 - 0.6 * lit) + 0.25 * work;
    moon.color.copy(MOON).lerp(WORK_KEY, work);
    M.floor.aoMapIntensity = pre ? rise : 1;
    if (moved) renderer.shadowMap.needsUpdate = true;
    renderer.toneMappingExposure = 1.0 + 0.1 * lit - 0.05 * pots;
    grade.uniforms.uSeed.value = (Math.abs(t) * 97.13) % 13;

    // refresh the captured environment when the lighting has changed enough
    const sig = lit + 1.5 * pots + 0.3 * d * (1 - slide) + 2.5 * work + 1.2 * rise + 3 * (LED.g + LED.b) + (ceilOn ? 0.2 : 0);
    const delta = Math.abs(sig - envSig);
    if (envSig < 0 || (delta > 0.03 && now - envTime > envEvery) || (idleEnv && delta > 0.0005)) {
      captureEnv(); envSig = sig; envTime = now; envStale = false;
    } else if (delta > 0.0005) envStale = true;
    if (idleEnv && delta <= 0.0005) envStale = false;

    if (reflOn) renderReflection();
    const t0 = performance.now();
    composer.render();
    frames++;
    if (first) { first = false; document.body.classList.add('ready'); }
    window.__frames = frames;
    if (changed && dt > 0) {
      slow = gap > 0.036 && gap < 0.3 ? slow + 1 : Math.max(0, slow - 1);   // a tab in the background gets one frame a second: that is not a slow machine
      if (slow > 12) {
        // remember that this device struggles: the next visit starts one tier lower
        if (!Q.has('q') && !store.get('aube-q') && TIER !== 'low') store.set('aube-q-auto', TIER === 'high' ? 'medium' : 'low');
        // degrade gracefully: ambient occlusion first, then the floor reflection, then resolution
        if (gtao && gtao.enabled) gtao.enabled = false;
        else if (reflOn) { reflOn = false; reflU.uReflStrength.value = 0; }
        else if (quality > 0.6) { quality -= 0.15; resize(); }
        envEvery = 500;
        slow = 0;
      }
    }
    window.__renderMs = performance.now() - t0;
  }

  return { render, resize: () => resize(), hover, click, setKelvin: (k) => { ledGoal.copy(ledAt(k)); dirty = true; } };
}

/* monotone cubic interpolation (Fritsch-Carlson): smooth, no overshoot, flat where the data is flat */
function monotone(xs, ys) {
  const n = xs.length, dx = [], m = [], tg = new Array(n);
  for (let i = 0; i < n - 1; i++) { dx[i] = xs[i + 1] - xs[i]; m[i] = (ys[i + 1] - ys[i]) / dx[i]; }
  tg[0] = m[0]; tg[n - 1] = m[n - 2];
  for (let i = 1; i < n - 1; i++) {
    tg[i] = m[i - 1] * m[i] <= 0 ? 0 : (3 * (dx[i - 1] + dx[i])) / ((2 * dx[i] + dx[i - 1]) / m[i - 1] + (dx[i] + 2 * dx[i - 1]) / m[i]);
  }
  if (m[0] === 0) tg[0] = 0;
  if (m[n - 2] === 0) tg[n - 1] = 0;
  return (x) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const h = dx[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * tg[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * tg[i + 1];
  };
}
window.__kitchenReady = true;
