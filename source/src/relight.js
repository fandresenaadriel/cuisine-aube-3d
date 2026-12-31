/* Relight : chaque cuisine est un rendu Cycles découpé en groupes de lumière (sol, armoires, coin café, suspensions, jour) avec sa profondeur exacte.
   Le navigateur additionne les lumières, avance la caméra dans la pièce et place le nom derrière l'îlot. Un seul quad, aucun flou. */
(() => {
'use strict';
const A = window.Aube, K = window.AUBE_K; if (!A || !K) return;
const { clamp, lerp, ease, lin, REDUCED, $, $$ } = A; const VQ = window.AUBE_V ? '?v=' + window.AUBE_V : '';
const AGX = `vec3 agx(vec3 c){
  c=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956)*c;
  c=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859)*c;
  c=clamp((log2(max(c,1e-10))+12.47393)/16.500009,0.,1.);
  vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
  float l=dot(c,vec3(.2126,.7152,.0722)); c=l+(c-l)*uSat; c=clamp(.42+(c-.42)*uCon,0.,1.);
  c=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405)*c;
  c=pow(max(c,0.),vec3(2.2));
  c=clamp(mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187)*c,0.,1.);
  return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}
`;
/* the colour of the hanging cables is the same everywhere: worked out once per corner, not once per pixel */
const VS = `precision highp float;attribute vec2 p;varying vec2 v;varying vec3 vC;uniform vec3 uCC;uniform float uExp,uCon,uSat;
${AGX}void main(){v=p*.5+.5;vC=agx(uCC*uExp);gl_Position=vec4(p,0.,1.);}`;
/* explicit level of detail: without it, Direct3D unrolls the whole depth walk for every pixel instead of stopping at the first hit */
const HEAD = (v2, lod) => v2 ? ['#version 300 es\n#define attribute in\n#define varying out\n', '#version 300 es\nprecision highp float;\nprecision highp sampler2D;\n#define varying in\n#define TX(s,u) textureLod(s,u,0.)\nout vec4 oC;\n#define FRAG oC\n'] : ['', (lod ? '#extension GL_EXT_shader_texture_lod : enable\n#define TX(s,u) texture2DLodEXT(s,u,0.)\n' : '#define TX(s,u) texture2D(s,u)\n') + 'precision highp float;\n#define FRAG gl_FragColor\n'];
const FS = `varying vec2 v;varying vec3 vC;
uniform sampler2D uG0,uG1,uG2,uG3,uG4,uZ,uT;uniform vec3 uW0,uW1,uW2,uW3,uW4;
uniform vec2 uTan,uOff,uFull,uM;uniform vec3 uCam;uniform vec2 uNF;uniform float uPx,uZt,uExp,uTime,uTA,uSeed;uniform vec4 uTR;uniform vec3 uTC;uniform float uCon,uSat,uDim;uniform vec3 uCa[4],uCb[4];uniform vec4 uCr;
float dz(vec2 u){float i=TX(uZ,vec2((u.x-uM.x)/uM.y,u.y)).r;return 1./mix(1./uNF.y,1./uNF.x,i);}
vec3 g(sampler2D t,vec2 u,vec3 w){vec3 c=TX(t,u).rgb;return c*c*w;}
${AGX}float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
/* a letter being switched on: a first flash, a gap, a second flash, then steady */
float fl(float t){float a=smoothstep(0.,.05,t)*.7;a*=1.-.85*smoothstep(.07,.09,t)*(1.-smoothstep(.17,.2,t));a*=1.-.6*smoothstep(.26,.28,t)*(1.-smoothstep(.33,.36,t));return max(a,smoothstep(.36,.62,t));}
vec2 pj(vec3 P){return .5+P.xy/P.z/uFull*.5;}
void main(){
  vec2 r=(v*2.-1.)*uTan+uOff; vec2 u=.5+r/uFull*.5; float z;
  if(dot(uCam,uCam)<1e-7)z=dz(u);
  else{
    /* walk along the ray from the nearest thing to the farthest: whatever stands in front always wins.
       Written flat, without tests or early exits: on small graphics cards that is three times faster. h: found, b: slipping behind something thin */
    float i0=1./max(uNF.x*.98-uCam.z,.12),i1=1./(uNF.y*1.02-uCam.z),ps=1./i0,dp=0.,h=0.,b=0.,lo=ps,hi=1./i1,far=0.;
    for(int i=0;i<36;i++){float s=1./mix(i0,i1,float(i)/35.),d=dz(pj(vec3(uCam.xy+r*s,uCam.z+s))),e=d-uCam.z-s,ng=step(e,0.),jp=step(.24,dp-d)*step((s-ps)*1.25,-e),hn=ng*(1.-b)*(1.-jp)*(1.-h);
      lo=mix(lo,ps,hn);hi=mix(hi,s,hn);far=max(far,d*(1.-h));h+=hn;b=ng*max(b,jp);ps=s;dp=d;}
    for(int i=0;i<5;i++){float m=(lo+hi)*.5,q=step(dz(pj(vec3(uCam.xy+r*m,uCam.z+m)))-uCam.z-m,0.);hi=mix(hi,m,q);lo=mix(m,lo,q);}
    vec3 P=vec3(uCam.xy+r*hi,uCam.z+hi); u=pj(P); z=P.z;
    if(h<.5){ /* what the lamp or the stool was hiding: mirror the wall that shows right beside it */
      u=pj(vec3(uCam.xy+r*(far-uCam.z),far)); vec2 dr=(uCam.xy-r*uCam.z)/uFull; dr*=.0021/max(length(dr),1e-5); float n=0.,m=far*.84,f=0.;
      for(int i=0;i<34;i++){f=max(f,step(m,dz(u+dr*n)));n+=1.-f;} u+=dr*n; vec2 w=u+dr*(n+1.); if(dz(w)>m)u=w; else u+=dr*1.5; z=dz(u);}
  }
  vec2 t=vec2((u.x-uM.x)/uM.y,u.y);
  vec3 c=g(uG0,t,uW0)+g(uG1,t,uW1)+g(uG2,t,uW2)+g(uG3,t,uW3)+g(uG4,t,uW4);
  c=agx(c*uExp); float la=0.;
  if(uTA>0.){float st=uZt-uCam.z; vec2 q=(uCam.xy+r*st-uTR.xy)/uTR.zw+.5;
    /* the room dims a little behind the word, so that white letters hold on a lit wall; what stands in front of the word keeps its light */
    c*=1.-uDim*uTA*(1.-smoothstep(.3,1.05,length((q-.5)*vec2(1.06,1.04))))*smoothstep(0.,1.4,uTime)*smoothstep(uZt-.5,uZt,z);
    if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec4 k=TX(uT,vec2(q.x,1.-q.y)); float n=floor(k.g*255./12.+.5); float vis=smoothstep(uZt-.05,uZt+.05,z);
      float b=fl(uTime-n*.105-hs(vec2(n,uSeed))*.09); la=k.r*vis*uTA*mix(.13,1.,b); c=mix(c,mix(vec3(.62,.58,.52),uTC,b),la);}}
  /* hanging cables, true lines in space, in front of the letters */
  for(int i=0;i<4;i++){float w=uCr[i];if(w>0.){vec3 A=uCa[i]-uCam,B=uCb[i]-uCam;if(A.z>.1&&B.z>.1){vec2 a=A.xy/A.z,b=B.xy/B.z,ab=b-a;float h=clamp(dot(r-a,ab)/dot(ab,ab),0.,1.);float d=length(r-a-ab*h),px=uPx,hw=max(w/mix(A.z,B.z,h),px*.55);c=mix(c,vC,(1.-smoothstep(hw-px*.5,hw+px*.5,d))*step(mix(A.z,B.z,h),z+.05)*(1.-la*step(uZt-uCam.z,mix(A.z,B.z,h))));}}}
  c+=(hs(gl_FragCoord.xy+uTime)-.5)/255.; FRAG=vec4(c,1.);}`;
const lk = (k) => { const t = k / 100, c = [t <= 66 ? 255 : 329.698727446 * Math.pow(t - 60, -0.1332047592), t <= 66 ? 99.4708025861 * Math.log(t) - 161.1195681661 : 288.1221695283 * Math.pow(t - 60, -0.0755148492), t >= 66 ? 255 : 138.5177312231 * Math.log(t - 10) - 305.0447927307].map((v) => clamp(v / 255)); return c.map((v) => (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4))); };
const L3 = lk(3000);
A.tint = (k) => { /* the eye adapts: a 6000 K strip reads as cold white, not as blue */ const ad = 1 - 0.42 * Math.max(0, Math.min(1, (k - 3000) / 3000)), a = lk(k), r = a.map((v, i) => Math.pow(v / L3[i], ad)), l = 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]; return r.map((v) => v / Math.pow(l, 0.75)); };
A.cssK = (k, w = 0.4) => 'rgb(' + lk(k).map((v) => Math.round(255 * (w + (1 - w) * Math.pow(v, 1 / 2.2)))).join(' ') + ')';

class Relight {
  constructor(cv) {
    this.cv = cv; const op = { antialias: false, alpha: false, powerPreference: 'high-performance' }, g2 = cv.getContext('webgl2', op), gl = this.gl = g2 || cv.getContext('webgl', op); if (!gl) throw new Error('webgl'); const hd = HEAD(!!g2, !g2 && gl.getExtension('EXT_shader_texture_lod'));
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const p = this.p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, hd[0] + VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, hd[1] + FS)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); gl.useProgram(p);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); gl.useProgram(p); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.u = new Proxy({}, { get: (o, n) => (n in o ? o[n] : (o[n] = gl.getUniformLocation(p, n))) });
    ['uG0', 'uG1', 'uG2', 'uG3', 'uG4', 'uZ', 'uT'].forEach((n, i) => gl.uniform1i(this.u[n], i));
    this.sets = {}; this.small = innerWidth / innerHeight < 0.8; if (this.small) for (const q in K) if (K[q].dollym) K[q].dolly = K[q].dollym; gl.enable(gl.SCISSOR_TEST); this.black = this.tex(null);
    cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true; }); this.pace = new A.Pace('rl');
  }
  tex(im, near) { const gl = this.gl, t = gl.createTexture(); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, t); for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, near ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, near ? gl.NEAREST : gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, !!im && !im.getContext); if (im) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255])); return t; }
  /* the word: coverage in red, the number of the letter in green, so that each one can light up alone */
  word(txt) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), fs = 340, f = `400 ${fs}px "Instrument Serif", Georgia, serif`; x.font = f; const ls = 0.035 * fs, W = [...txt].map((ch) => x.measureText(ch).width + ls), w = W.reduce((a, b) => a + b, 0) - ls;
    c.width = Math.ceil(w + 60); c.height = Math.ceil(fs * 1.38); /* room for the accent of an Ê and the tail of a Q */ x.font = f; x.textBaseline = 'alphabetic'; x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); let px = 30; const by = fs * 1.09; x.globalCompositeOperation = 'lighter';
    [...txt].forEach((ch, i) => { x.fillStyle = 'rgb(0,' + i * 12 + ',0)'; x.fillRect(Math.round(px - ls / 2), 0, Math.round(W[i]), c.height); x.fillStyle = '#f00'; x.fillText(ch, px, by); px += W[i]; }); return c;
  }
  load(key) {
    if (this.sets[key]) return this.sets[key].p; const k = K[key], S = this.sets[key] = { ok: false, t: 0 }, sf = this.small ? 'm' : ''; S.m = this.small ? k.m : [0, 1];
    const img = (s) => new Promise((ok, no) => { const i = new Image(); i.decoding = 'async'; i.onload = () => (i.decode ? i.decode().then(() => ok(i), () => ok(i)) : ok(i)); i.onerror = no; i.src = s; });
    const fonts = document.fonts && document.fonts.load ? Promise.race([document.fonts.load('400 60px "Instrument Serif"'), new Promise((r) => setTimeout(r, 1500))]).catch(() => 0) : Promise.resolve();
    S.p = Promise.all([...k.groups.map((g, i) => img(`k/${key}/g${i}${sf}.webp${VQ}`)), img(`k/${key}/z${sf}.webp${VQ}`), fonts]).then(async (r) => {
      S.g = []; for (let i = 0; i < k.groups.length; i++) { S.g.push(this.tex(r[i])); await new Promise((q) => requestAnimationFrame(q)); }
      S.z = this.tex(r[k.groups.length], true); const w = this.word(k.word); S.wa = w.width / w.height; S.w = this.tex(w); S.ok = true; return S;
    }); return S.p;
  }
  free(key) { const S = this.sets[key]; if (!S || !S.ok) return; [...S.g, S.z, S.w].forEach((t) => this.gl.deleteTexture(t)); delete this.sets[key]; }
  size(q = 1) { const r = this.cv.getBoundingClientRect(), d = q * Math.min(devicePixelRatio || 1, 2, Math.sqrt(2.6e6 / Math.max(1, r.width * r.height))), w = Math.max(2, Math.round(r.width * d)), h = Math.max(2, Math.round(r.height * d)); if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; } this.W = w; this.H = h; }
  /* only what moves is drawn again */
  clear() { const gl = this.gl; gl.viewport(0, 0, this.W, this.H); gl.scissor(0, 0, this.W, this.H); gl.clearColor(0.02, 0.012, 0.008, 1); gl.clear(gl.COLOR_BUFFER_BIT); }
  line(x, y, w, a) { const gl = this.gl, e = Math.max(2, Math.round(this.H * 0.0025)); gl.scissor(Math.round(x), Math.round(this.H - y - e / 2), Math.round(w), e); gl.clearColor(a, 0.87 * a, 0.69 * a, 1); gl.clear(gl.COLOR_BUFFER_BIT); }
  /* rect in pixels from the top left; w: weight per group; cam in metres */
  draw(key, o) {
    const S = this.sets[key]; if (!S || !S.ok || this.lost) return false; const gl = this.gl, u = this.u, k = K[key], [x, y, w, h] = o.rect || [0, 0, this.W, this.H]; if (w < 2 || h < 2) return true;
    const Y = this.H - y - h; gl.viewport(x, Y, w, h); const sx = Math.max(0, Math.floor(x)), sy = Math.max(0, Math.floor(Y)); gl.scissor(sx, sy, Math.max(0, Math.min(this.W, Math.ceil(x + w)) - sx), Math.max(0, Math.min(this.H, Math.ceil(Y + h)) - sy));
    const asp = w / h, FX = k.tan * k.asp, FY = k.tan, zoom = o.zoom || 0.965; let tx, ty; if (asp >= k.asp) { tx = FX; ty = FX / asp; } else { ty = FY; tx = FY * asp; } tx *= zoom; ty *= zoom;
    const room = this.small ? k.m[1] * FX - tx : FX - tx, f0 = this.small ? (k.m[0] + k.m[1] / 2 - 0.5) * 2 * FX : clamp(((k.fx || 0.5) - 0.5) * 2 * FX, -Math.max(0, room), Math.max(0, room)), pan = clamp(o.pan || 0, -1, 1) * Math.max(0, room) * 0.8;
    gl.uniform2f(u.uTan, tx, ty); gl.uniform2f(u.uOff, f0 + pan, asp >= k.asp ? (k.fy || 0) * (FY - ty) : 0); gl.uniform2f(u.uFull, FX, FY); gl.uniform2f(u.uM, S.m[0], S.m[1]); gl.uniform2f(u.uNF, k.near, k.far);
    const cb = k.cab || [], ca = new Float32Array(12), cz = new Float32Array(12), cr = [0, 0, 0, 0]; cb.slice(0, 4).forEach((q, i) => { ca.set(q.slice(0, 3), i * 3); cz.set(q.slice(3, 6), i * 3); cr[i] = q[6]; }); gl.uniform3fv(u['uCa[0]'], ca); gl.uniform3fv(u['uCb[0]'], cz); gl.uniform4f(u.uCr, ...cr); gl.uniform1f(u.uPx, 2 * ty / h); const cs = [0, 0, 0];
    const c = o.cam || [0, 0, 0]; gl.uniform3f(u.uCam, c[0], c[1], Math.min(c[2], k.near - 0.7)); const tn = A.tint(o.k || 3000);
    for (let i = 0; i < 5; i++) { const g = k.groups[i]; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, g ? S.g[i] : this.black); const q = g ? o.w[i] * g.r * (g.w === undefined ? 1 : g.w) : 0, d = !g || g.id === 'jour'; gl.uniform3f(u['uW' + i], q * (d ? 1 : tn[0]), q * (d ? 1 : tn[1]), q * (d ? 1 : tn[2])); if (g && g.cg) for (let j = 0; j < 3; j++) cs[j] += g.cg[j] * o.w[i] * (g.w === undefined ? 1 : g.w) * (d ? 1 : tn[j]); } gl.uniform3f(u.uCC, cs[0], cs[1], cs[2]);
    gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, S.z); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, S.w);
    const vf = tx / FX, T = k.t, sl = vf < 0.9, Tz = this.small && T.zm ? T.zm : T.z, adv = Math.min(c[2], k.near - 0.7), tw = Math.min(T.w, sl ? 0.95 * vf * (1 - 0.92 * (k.dolly || 1) / Tz) : 0.9 * vf) * 2 * FX * Tz, th = tw / S.wa, tcx = this.small ? f0 * (Tz - adv) : sl ? f0 * Tz : (T.x - 0.5) * 2 * FX * Tz, tcy = (0.5 - (sl ? (T.ym || T.y) : T.y)) * 2 * FY * Tz;   /* on a phone the word keeps its margins even when the camera has moved in */
    gl.uniform1f(u.uZt, Tz); gl.uniform1f(u.uDim, T.dm || 0.42); gl.uniform4f(u.uTR, tcx, tcy + (o.ty || 0), tw, th); gl.uniform1f(u.uTime, o.tt === undefined ? 99 : o.tt); gl.uniform1f(u.uTA, o.ta === undefined ? 1 : o.ta); gl.uniform1f(u.uSeed, k.word.length); gl.uniform3f(u.uTC, 0.98, 0.955, 0.915);
    gl.uniform1f(u.uExp, (o.exp === undefined ? 1 : o.exp) * k.exp); gl.uniform1f(u.uCon, k.con || 1.16); gl.uniform1f(u.uSat, k.sat || 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); return true;
  }
}
A.Relight = Relight;
/* lamps come on one after the other: a flash, a gap, then steady (x: 0..1 of the lamp's own time) */
const lamp = (x) => (x <= 0 ? 0 : x < 0.12 ? 0.6 : x < 0.2 ? 0.12 : x < 0.32 ? 0.8 : x < 0.38 ? 0.45 : lerp(0.75, 1, ease(lin(x, 0.38, 1))));
A.lamp = lamp;

/* ================= hero of a kitchen: lights on when the page opens, switches under your finger ================= */
$$('.rl[data-k]').forEach((box) => {
  const key = box.dataset.k, k = K[key], st = $('.rl-stage', box), cv = $('canvas', st); let R; try { R = new Relight(cv); } catch (e) { return; }
  const n = k.groups.length, on = k.groups.map((g) => (g.off ? 0 : 1)), cur = k.groups.map(() => 0); let kel = 3000, kc = 3000, t0 = -1, mx = 0, my = 0, sx = 0, sy = 0, vis = true, p = 0, lp = -1, last = 0, raf = 0, rest = 0, was = false;
  const kick = () => { if (!raf && vis) raf = requestAnimationFrame(frame); };
  function frame(now) {
    raf = 0; const rw = (now - last) / 1000, dt = Math.min(0.05, rw || 0.016); last = now; if (!R.sets[key].ok || t0 < 0) return;
    const t = REDUCED ? 99 : (now - t0) / 1000; let mv = t < 4.6;
    sx += (mx - sx) * 0.05; sy += (my - sy) * 0.05; if (Math.abs(mx - sx) + Math.abs(my - sy) > 0.002) mv = true;
    if (Math.abs(kel - kc) > 1) { kc += (kel - kc) * Math.min(1, dt * 7); mv = true; }
    for (let i = 0; i < n; i++) { const g = k.groups[i], intro = g.id === 'jour' ? ease(lin(t, 1.9, 4.4)) : lamp(lin(t, 0.25 + i * 0.42, 1.35 + i * 0.42)), goal = on[i] * intro; const d = goal - cur[i]; if (t < 4.6) cur[i] = goal; else { cur[i] += d * Math.min(1, dt * 9); if (Math.abs(d) > 0.004) mv = true; } }
    const go = mv || Math.abs(p - lp) > 1e-5; lp = p; if (go && was) R.pace.tick(rw); was = go; R.size(go ? R.pace.q : 1); R.clear(); const q = REDUCED ? 0 : ease(clamp(p));
    if (go && !mv) { clearTimeout(rest); rest = setTimeout(kick, 120); }
    const port = R.H > R.W * 1.15; R.draw(key, { rect: port ? [0, 0, R.W, Math.round(R.H * 0.6)] : undefined, w: cur, k: kc, cam: [sx * 0.055, -sy * 0.03, q * (k.dolly || 1.1)], pan: sx * 0.35, tt: t - 0.9, ta: 1 - lin(p, 0.72, 0.98), exp: 1 - 0.75 * lin(p, 0.8, 1) }); if (port) R.line(0, R.H * 0.6, R.W, lamp(lin(t, 0.2, 1.1)));
    if (mv || (go && R.pace.q < 1 && !rest)) kick();
  }
  R.load(key).then(() => A.whenOpen(() => { st.classList.add('gl-on'); t0 = performance.now(); last = t0; kick(); })).catch(() => {});
  A.onScroll(box, (r, vh) => { const v = clamp(-r.top / Math.max(1, r.height - vh * 0.0)); if (Math.abs(v - p) > 1e-4) { p = v; kick(); } });
  new IntersectionObserver((e) => { vis = e[0].isIntersecting; if (vis) kick(); }).observe(st);
  addEventListener('resize', kick, { passive: true });
  if (matchMedia('(hover: hover)').matches) addEventListener('pointermove', (e) => { mx = (e.clientX / innerWidth - 0.5) * 2; my = (e.clientY / innerHeight - 0.5) * 2; kick(); }, { passive: true });
  $$('.sw button', box).forEach((b) => { const i = +b.dataset.i; b.addEventListener('click', () => { on[i] = on[i] ? 0 : 1; b.setAttribute('aria-pressed', String(!!on[i])); kick(); }); });
  const rg = $('.sw input', box), out = $('.sw output', box); if (rg) rg.addEventListener('input', () => { kel = +rg.value; out.textContent = A.kName(kel); document.documentElement.style.setProperty('--led', A.cssK(kel)); kick(); });
  box._rl = R;
});

/* ================= stack: framed cards that rise, light up and grow to the whole screen ================= */
$$('.stack').forEach((sec) => {
  const keys = sec.dataset.keys.split(','), N = keys.length, st = $('.rl-stage', sec), cv = $('canvas', st), fb = $('.rl-fb', st), txt = $$('.stack-txt', sec), cur = $('.stack-n b', sec), bar = $('.stack-bar i', sec); let R; try { R = new Relight(cv); } catch (e) { sec.style.display = 'none'; return; }   /* without WebGL, the eight pictures above lead to the same pages */
  let p = 0, sp = -1, vis = false, raf = 0, act = -1, mx = 0, sx = 0, last = 0, was = false; const kick = () => { if (!raf && vis) raf = requestAnimationFrame(frame); };
  const need = (i) => { for (const j of [i, i + 1, i - 1]) if (keys[j]) { const f = R.load(keys[j]); if (!R.sets[keys[j]].h) { R.sets[keys[j]].h = 1; f.then(() => { st.classList.add('gl-on'); kick(); }).catch(() => {}); } } keys.forEach((q, j) => { if (Math.abs(j - i) > 2) R.free(q); }); };
  function frame(now) {
    raf = 0; const rw = (now - last) / 1000, dt = Math.min(0.05, rw || 0.016); last = now; let mv = false;
    if (sp < 0 || REDUCED) sp = p; else { const d = p - sp; sp += d * (1 - Math.exp(-dt * 9)); if (Math.abs(d) > 1e-5) mv = true; else sp = p; }
    sx += (mx - sx) * 0.06; if (Math.abs(mx - sx) > 0.002) mv = true;
    const f = Math.min(N - 1e-4, sp * N), i = Math.floor(f), t = f - i; need(i);
    const ti = Math.min(N - 1, i + (t > 0.9 && i < N - 1 ? 0 : 0)), show = t > (i ? 0.42 : 0.2) && t < (i < N - 1 ? 0.97 : 2) ? ti : -1;
    if (show !== act) { act = show; txt.forEach((e, j) => { const o = j === show; e.classList.toggle('on', o); if (o) { $$('[data-wait]', e).forEach((q) => { q.classList.remove('in'); void q.offsetWidth; A.enter(q); }); } }); }
    cur.textContent = String(i + 1).padStart(2, '0'); bar.style.setProperty('--p', sp.toFixed(4)); if (mv && was) R.pace.tick(rw); was = mv; R.size(mv ? R.pace.q : 1); R.clear();
    const W = R.W, H = R.H, lights = (key, a) => K[key].groups.map((g, j) => (g.id === 'jour' ? ease(lin(a, 0.72, 1)) : lamp(lin(a, 0.1 + j * 0.12, 0.42 + j * 0.12))) * (g.off ? 0 : 1));
    /* the kitchen before, still full screen, dimming while the new card comes over it */
    const inn = i ? ease(lin(t, 0, 0.3)) : 1, grow = ease(lin(t, i ? 0.26 : 0.04, i ? 0.56 : 0.4));
    if (i && t < 0.58) R.draw(keys[i - 1], { rect: H > W * 1.15 ? [0, 0, W, Math.round(H * 0.62)] : undefined, w: lights(keys[i - 1], 1), exp: 1 - 0.86 * lin(t, 0, 0.34), cam: [sx * 0.045, 0, ease(1) * (K[keys[i - 1]].dolly || 1.1) * 0.9 + t * 0.12], ta: 1 - lin(t, 0, 0.12), pan: sx * 0.3 });
    const port = H > W * 1.15, HF = port ? 0.62 : 1, cw = lerp(port ? 0.8 : 0.6, 1, grow) * W, ch = lerp(port ? 0.36 : 0.62, HF, grow) * H, y = lerp(H * 1.02, lerp((H - ch) / 2, 0, port ? grow : 1) * (port ? 1 : 0) + (port ? 0 : (H - ch) / 2), inn), x = (W - cw) / 2, a = lin(t, i ? 0.16 : -0.34, i ? 0.72 : 0.6);   /* the first kitchen is already half lit when it comes on screen */
    const ok = R.draw(keys[i], { rect: [x, y, cw, ch], w: lights(keys[i], a), cam: [sx * 0.05, 0, ease(lin(t, 0.45, 1)) * (K[keys[i]].dolly || 1.1) * 0.9], tt: lin(t, i ? 0.42 : 0.2, i ? 0.78 : 0.62) * 1.7, ta: ease(lin(t, i ? 0.3 : 0.08, i ? 0.44 : 0.2)), pan: sx * 0.3 });
    /* a quick scroll can reach a kitchen before its lights have arrived: its picture stands in for it meanwhile */
    const late = !ok && t > (i ? 0.2 : 0); if (late && fb.dataset.k !== keys[i]) { fb.dataset.k = keys[i]; fb.src = 'k/' + keys[i] + '/poster.webp' + VQ; } st.classList.toggle('late', late);
    if (ok && grow < 1) R.line(x, y, cw, 1); if (ok && (grow < 1 || port) && y + ch < H) R.line(x, y + ch, cw, 1);
    if (mv) kick();
  }
  A.onScroll(sec, (r, vh) => { p = clamp(-r.top / Math.max(1, r.height - vh)); kick(); });
  new IntersectionObserver((e) => { vis = e[0].isIntersecting; if (vis) { need(Math.floor(Math.min(N - 1e-4, p * N))); kick(); } }, { rootMargin: '30% 0px' }).observe(sec);
  addEventListener('resize', kick, { passive: true });
  if (matchMedia('(hover: hover)').matches) addEventListener('pointermove', (e) => { mx = (e.clientX / innerWidth - 0.5) * 2; kick(); }, { passive: true });
  sec._rl = R;
});
})();
