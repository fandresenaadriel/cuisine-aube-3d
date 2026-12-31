/* Cinema section: one real photo per kitchen, displaced by its depth map so that the camera seems to move in the room.
   The photo stays bright and whole: on a computer it stands beside the words, on a phone the words sit below it, on a dark ground. */
(() => {
/* cy: photos framed a little higher (+) or lower (-) where the screen cuts them; z: seen from closer; dk: the whitest rooms are toned down a touch */
const SCENES = [
  { key: 'daniel', dk: 1.08, cy: -0.2 },
  { key: 'caroline', dk: 0.96, cy: 0 },
  { key: 'olivier', dk: 1, cy: 0 },
  { key: 'onyxdore', dk: 0.98, cy: 0.1 },
  { key: 'cathedrale', dk: 0.94, cy: 1, z: 1.24 },
  { key: 'quartznoir', dk: 1, cy: 0.3 },
  { key: 'marbre', dk: 0.9, cy: 0 },
  { key: 'noyerblanc', dk: 1, cy: 0 }
];
const sec = document.getElementById('cuisines'), stage = sec.querySelector('.cine-stage'), cv = document.getElementById('cine-gl');
const fb = sec.querySelector('.cine-fb'), txts = [...sec.querySelectorAll('.cine-txt')], cur = document.getElementById('cine-cur'), led = document.getElementById('cine-led'), hint = document.getElementById('cine-hint');
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches, A = window.Aube;
const N = SCENES.length, V = window.AUBE_V ? '?v=' + window.AUBE_V : '';   /* photo and relief always from the same version */
const state = () => { const top = sec.getBoundingClientRect().top, len = sec.offsetHeight - innerHeight, p = Math.min(1, Math.max(0, -top / len)), f = Math.min(N - 1e-4, p * N), i = Math.floor(f); return { i, t: f - i, p }; };
let active = -1;
/* the words of the kitchen on screen: its name arrives letter by letter, from the depth of the room */
function words(st) {
  if (active < 0 && sec.getBoundingClientRect().top > innerHeight * .5) return;   /* the first name waits until its photo is on screen */
  if (st.i !== active) {
    active = st.i; txts.forEach((el, j) => { const on = j === st.i; el.classList.toggle('on', on); if (on && A) el.querySelectorAll('[data-fx]').forEach((q) => A.replay(q)); });
    cur.textContent = String(st.i + 1).padStart(2, '0'); fb.style.backgroundImage = `url(cine/${SCENES[st.i].key}.webp${V})`;
  }
  hint.classList.toggle('off', st.p > 0.02); led.style.setProperty('--p', st.p.toFixed(4));   /* the bar follows the eight kitchens, like on the 3D page */
}
const ease = (x) => x * x * (3 - 2 * x);
const gl = cv.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });
if (!gl) { sec.classList.add('nogl'); const go = () => words(state()); addEventListener('scroll', go, { passive: true }); go(); return; }
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;varying vec2 v;
uniform sampler2D uImg,uDep;uniform vec2 uRes,uImgRes,uOff;uniform float uZoom,uAmp,uFade,uDark,uCy;
void main(){
  float sa=uRes.x/uRes.y, ia=uImgRes.x/uImgRes.y;
  vec2 k = sa>ia ? vec2(1.,ia/sa) : vec2(sa/ia,1.);
  vec2 uv0=.5+(v-.5)*k/uZoom+vec2(0.,uCy), uv=uv0;
  for(int i=0;i<5;i++){ float d=texture2D(uDep,clamp(uv,0.,1.)).r; uv=uv0+uOff*(d-.5)*uAmp; }
  gl_FragColor=vec4(texture2D(uImg,clamp(uv,0.,1.)).rgb*uDark*uFade,1.);
}`;
const sh = (t, src) => { const o = gl.createShader(t); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
const prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
const ap = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(ap); gl.vertexAttribPointer(ap, 2, gl.FLOAT, false, 0, 0);
const U = {}; for (const n of ['uImg', 'uDep', 'uRes', 'uImgRes', 'uOff', 'uZoom', 'uAmp', 'uFade', 'uDark', 'uCy']) U[n] = gl.getUniformLocation(prog, n);
gl.uniform1i(U.uImg, 0); gl.uniform1i(U.uDep, 1);
const mkTex = (unit) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); return t; };
const loadImg = (src) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
let dirty = true, visible = false, mx = 0, my = 0, smx = 0, smy = 0, W = 0, H = 0;
const S = SCENES.map((s) => ({ ...s, img: null, texI: mkTex(0), texD: mkTex(1), loaded: false, loading: null }));
function up(unit, tex, im) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); }
function load(i) {
  const s = S[i]; if (!s || s.loading) return;
  s.loading = Promise.all([loadImg('cine/' + s.key + '.webp' + V), loadImg('relief/' + s.key + '.webp' + V)]).then(([a, b]) => { s.img = a; up(0, s.texI, a); up(1, s.texD, b); s.loaded = true; dirty = true; }).catch(() => {});
}
function resize() {
  const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2, Math.sqrt(2.6e6 / Math.max(1, r.width * r.height)));
  W = Math.max(2, Math.round(r.width * d)); H = Math.max(2, Math.round(r.height * d)); cv.width = W; cv.height = H; gl.viewport(0, 0, W, H); dirty = true;
}
addEventListener('resize', resize, { passive: true }); resize();
/* scroll → which kitchen, how far into it; mouse → a little extra glide */
addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') { mx = (e.clientX / innerWidth - .5) * 2; my = (e.clientY / innerHeight - .5) * 2; dirty = true; } }, { passive: true });
function frame() {
  if (visible) requestAnimationFrame(frame);
  const st = state(), s = S[st.i], was = active; words(st); if (was !== active) dirty = true; load(st.i); load(st.i + 1);
  smx += (mx - smx) * .06; smy += (my - smy) * .06; if (Math.abs(mx - smx) + Math.abs(my - smy) > 1e-3) dirty = true;
  if (!dirty || !s.loaded) return; dirty = false;
  /* the camera slides across while you scroll and moves in a touch; the photo dips to black between two kitchens */
  const g = REDUCED ? 0 : (st.t - .5) * 2, zoom = (s.z || 1) * (1.07 + (REDUCED ? 0 : st.t * .05)), first = st.i === 0 ? 1 : Math.min(1, st.t / .1), last = st.i === N - 1 ? 1 : Math.min(1, (1 - st.t) / .08);
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, s.texI); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, s.texD);
  const sa = W / H, iw = s.img.naturalWidth, ih = s.img.naturalHeight, ia = iw / ih;
  gl.uniform2f(U.uRes, W, H); gl.uniform2f(U.uImgRes, iw, ih); gl.uniform2f(U.uOff, g * .075 + smx * .03, -st.t * .024 + smy * .02);
  gl.uniform1f(U.uCy, s.cy * Math.max(0, .49 - (sa > ia ? ia / sa : 1) * .5 / zoom)); gl.uniform1f(U.uZoom, zoom); gl.uniform1f(U.uAmp, .42); gl.uniform1f(U.uFade, ease(Math.min(first, last))); gl.uniform1f(U.uDark, s.dk);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
new IntersectionObserver((en) => { const v = en[0].isIntersecting; if (v && !visible) { visible = true; dirty = true; requestAnimationFrame(frame); } else if (!v) visible = false; }, { rootMargin: '20% 0px' }).observe(sec);
addEventListener('scroll', () => { dirty = true; }, { passive: true });
load(0);
window.__cine = { S, state, gl };
})();
