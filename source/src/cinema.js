/* Cinema section: a real photo per kitchen, displaced by its depth map so the camera glides through it,
   the kitchen's name drawn at a chosen depth so the island and stools pass in front of the letters. */
(() => {
const SCENES = [
  { key: 'daniel', title: 'Daniel', td: 0.84 },
  { key: 'caroline', title: 'Caroline', td: 0.9 },
  { key: 'olivier', title: 'Olivier', td: 0.9 },
  { key: 'marbre', title: 'Marbre', td: 0.88 },
  { key: 'onyxdore', title: 'Pierre dorée', td: 0.85 },
  { key: 'arche', title: 'Cathédrale', td: 0.84 },
  { key: 'quartznoir', title: 'Quartz noir', td: 0.88 },
  { key: 'noyerblanc', title: 'Noyer clair', td: 0.84 }
];
const sec = document.getElementById('cuisines'), stage = sec.querySelector('.cine-stage'), cv = document.getElementById('cine-gl');
const fb = sec.querySelector('.cine-fb'), txts = [...sec.querySelectorAll('.cine-txt')], cur = document.getElementById('cine-cur'), led = document.getElementById('cine-led'), hint = document.getElementById('cine-hint');
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const gl = cv.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });
if (!gl) { sec.classList.add('nogl'); return; }
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;varying vec2 v;
uniform sampler2D uImg,uDep,uTxt;uniform vec2 uRes,uImgRes,uOff;uniform float uZoom,uTD,uAmp,uFade,uTxtA,uDark,uSplit,uTS,uWipe;uniform vec3 uLed;
float dep(vec2 u){ return uSplit>.5 ? texture2D(uImg,vec2(u.x*.5+.5,u.y)).r : texture2D(uDep,u).r; }
vec3 pic(vec2 u){ return uSplit>.5 ? texture2D(uImg,vec2(u.x*.5,u.y)).rgb : texture2D(uImg,u).rgb; }
void main(){
  float sa=uRes.x/uRes.y, ia=uImgRes.x/uImgRes.y;
  vec2 k = sa>ia ? vec2(1.,ia/sa) : vec2(sa/ia,1.);
  vec2 p=(v-.5)*k/uZoom; vec2 uv0=.5+p; vec2 uv=uv0;
  for(int i=0;i<4;i++){ float d=dep(clamp(uv,0.,1.)); uv=uv0+uOff*(d-.5)*uAmp; }
  uv=clamp(uv,0.,1.);
  vec3 col=pic(uv); float d=dep(uv);
  /* grade: a little darker, warm, far parts sink into the dark */
  col*=uDark;
  /* the name, a plane at depth uTD, hidden where the photo is nearer */
  vec2 tuv=.5+(v-.5)/uTS+(uOff*(uTD-.5)*uAmp)/k*uZoom;
  float a=texture2D(uTxt,vec2(tuv.x,1.-tuv.y)).a*smoothstep(uWipe+.1,uWipe-.14,v.x); float vis=smoothstep(uTD+.035,uTD-.035,d);
  vec3 tc=vec3(.95,.93,.9); col=mix(col,tc,a*vis*uTxtA);
  col+=uLed*a*vis*uTxtA*.08;
  float vg=smoothstep(1.3,.55,length((v-.5)*vec2(1.,1.25))); col*=mix(.8,1.,vg);
  col*=uFade; gl_FragColor=vec4(col,1.);
}`;
const sh = (t, src) => { const o = gl.createShader(t); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
const prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
const ap = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(ap); gl.vertexAttribPointer(ap, 2, gl.FLOAT, false, 0, 0);
const U = {}; for (const n of ['uImg', 'uDep', 'uTxt', 'uRes', 'uImgRes', 'uOff', 'uZoom', 'uTD', 'uAmp', 'uFade', 'uTxtA', 'uDark', 'uLed', 'uSplit', 'uTS', 'uWipe']) U[n] = gl.getUniformLocation(prog, n);
gl.uniform1i(U.uImg, 0); gl.uniform1i(U.uDep, 1); gl.uniform1i(U.uTxt, 2);
const mkTex = (unit) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); return t; };
const loadImg = (src) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
let dirty = true, visible = false, active = -1, mx = 0, my = 0, smx = 0, smy = 0, ledRGB = [1, .78, .5];
const S = SCENES.map((s) => ({ ...s, img: null, dep: null, txt: null, texI: mkTex(0), texD: mkTex(1), texV: mkTex(0), loaded: false, loading: null, vid: null, vidOk: false }));
function up(unit, tex, im) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); }
function load(i) {
  const s = S[i]; if (!s || s.loading) return s && s.loading;
  s.loading = Promise.all([loadImg('cine/' + s.key + '.webp'), loadImg('depth/' + s.key + '.webp')]).then(([a, b]) => { s.img = a; s.dep = b; up(0, s.texI, a); up(1, s.texD, b); s.loaded = true; dirty = true; });
  return s.loading;
}
/* the name is drawn into a canvas the size of the screen, so its letters land where the overlay text would */
let W = 0, H = 0, DPR = 1, txtDirty = true;
const tc = document.createElement('canvas'), tg = tc.getContext('2d');
let shown = null; const texN = mkTex(2);
/* the name of the kitchen on screen, drawn at the full resolution of the screen so that its edges stay sharp */
function drawTitle(s) {
  const w = W, h = H; if (tc.width !== w || tc.height !== h) { tc.width = w; tc.height = h; } tg.clearRect(0, 0, w, h); tg.fillStyle = '#fff'; tg.textBaseline = 'alphabetic'; tg.textAlign = 'left';
  let fs = Math.min(w * 0.2, h * 0.4); tg.font = `400 ${fs}px "Instrument Serif", Georgia, serif`; const maxW = w * 0.9, m = tg.measureText(s.title).width; if (m > maxW) { fs *= maxW / m; tg.font = `400 ${fs}px "Instrument Serif", Georgia, serif`; }
  tg.fillText(s.title, w * 0.05, h * 0.44 + fs * 0.34); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texN); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tc); shown = s; txtDirty = false;
}
function resize() {
  const r = stage.getBoundingClientRect(); DPR = Math.min(devicePixelRatio || 1, 2, Math.sqrt(2.6e6 / Math.max(1, r.width * r.height)));
  W = Math.max(2, Math.round(r.width * DPR)); H = Math.max(2, Math.round(r.height * DPR)); cv.width = W; cv.height = H; gl.viewport(0, 0, W, H); txtDirty = true; dirty = true;
}
addEventListener('resize', resize, { passive: true }); resize();
document.fonts && document.fonts.load('400 40px "Instrument Serif"').then(() => { txtDirty = true; dirty = true; }).catch(() => {});
/* scroll → which kitchen, how far into it; mouse → a little extra glide */
addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') { mx = (e.clientX / innerWidth - .5) * 2; my = (e.clientY / innerHeight - .5) * 2; dirty = true; } }, { passive: true });
const N = S.length;
function state() {
  const top = sec.getBoundingClientRect().top, len = sec.offsetHeight - innerHeight; const p = Math.min(1, Math.max(0, -top / len));
  const f = Math.min(N - 1e-4, p * N); const i = Math.floor(f), t = f - i; return { i, t, p };
}
const ease = (x) => x * x * (3 - 2 * x);
function frame() {
  if (visible) requestAnimationFrame(frame);
  const st = state(); const s = S[st.i];
  if (!s.loaded) { load(st.i); } load(st.i + 1);
  if (st.i !== active) { active = st.i; txts.forEach((el, j) => el.classList.toggle('on', j === st.i)); cur.textContent = String(st.i + 1).padStart(2, '0'); hint.classList.toggle('off', st.p > 0.02); fb.style.backgroundImage = `url(cine/${s.key}.webp)`; dirty = true; }
  led.style.width = (ease(Math.min(1, st.t / .85)) * 26) + 'vw';
  smx += (mx - smx) * .06; smy += (my - smy) * .06; if (Math.abs(mx - smx) + Math.abs(my - smy) > 1e-3) dirty = true;
  /* only the kitchen on screen plays; the others rest */
  S.forEach((o, j) => { if (!o.vid) return; if (j === st.i && o.vidOk && visible) { if (o.vid.paused) o.vid.play().catch(() => {}); } else if (!o.vid.paused) o.vid.pause(); });
  const useVid = s.vidOk && s.vid.readyState >= 2 && !s.vid.paused;
  if (useVid) dirty = true;
  if (!dirty || !s.loaded) return; dirty = false;
  if (txtDirty || shown !== s) drawTitle(s);
  const css = getComputedStyle(document.documentElement).getPropertyValue('--led').trim(); const mm = css.match(/\d+/g); if (mm && mm.length >= 3) ledRGB = [mm[0] / 255, mm[1] / 255, mm[2] / 255];
  /* the camera: slides across while you scroll, zooms in a touch, dips to black between kitchens */
  const glide = REDUCED ? 0 : (st.t - .5) * (useVid ? 1 : 2);
  const ox = glide * .09 + smx * .035, oy = -st.t * .03 + smy * .025 - .01;
  const zoom = 1.1 + (REDUCED ? 0 : st.t * .07);
  const fade = Math.min(1, st.t / .12, (1 - st.t) / .1) * .9 + .1;
  const fadeIn = ease(Math.min(1, st.t / .18));
  const enter = ease(Math.min(1, st.t / .3));   /* the name starts farther back and larger, then settles in front of the back wall */
  const td = s.td - (1 - enter) * .22, ts = 1 + (1 - enter) * .14, wipe = -.15 + enter * 1.45;
  gl.activeTexture(gl.TEXTURE0);
  if (useVid) { gl.bindTexture(gl.TEXTURE_2D, s.texV); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, s.vid); }
  else gl.bindTexture(gl.TEXTURE_2D, s.texI);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, s.texD); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texN);
  gl.uniform2f(U.uRes, W, H); gl.uniform2f(U.uImgRes, useVid ? s.vid.videoWidth / 2 : s.img.naturalWidth, useVid ? s.vid.videoHeight : s.img.naturalHeight); gl.uniform2f(U.uOff, ox, oy); gl.uniform1f(U.uSplit, useVid ? 1 : 0);
  gl.uniform1f(U.uZoom, zoom); gl.uniform1f(U.uTD, td); gl.uniform1f(U.uTS, ts); gl.uniform1f(U.uWipe, wipe); gl.uniform1f(U.uAmp, useVid ? .22 : .55); gl.uniform1f(U.uFade, fade); gl.uniform1f(U.uTxtA, fadeIn); gl.uniform1f(U.uDark, 1.0); gl.uniform3f(U.uLed, ledRGB[0], ledRGB[1], ledRGB[2]);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
new IntersectionObserver((en) => { const v = en[0].isIntersecting; if (v && !visible) { visible = true; dirty = true; requestAnimationFrame(frame); } else if (!v) visible = false; }, { rootMargin: '20% 0px' }).observe(sec);
addEventListener('scroll', () => { dirty = true; }, { passive: true });
load(0);
window.__cine = { S, state, gl };
})();
