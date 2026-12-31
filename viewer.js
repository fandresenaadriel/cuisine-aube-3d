/* Le modèle Blender de chaque cuisine, en temps réel : montage pièce par pièce au défilement, puis visite libre.
   Lumière cuite dans Cycles (jour et DEL séparés), matières rendues à plat, reflets captés dans la pièce. WebGL2 pur, aucune bibliothèque. */
const A = window.Aube, K = window.AUBE_K, { clamp, lerp, ease, lin, REDUCED, $, $$ } = A;
const box = $('.v3[data-m]');

/* ---------- small maths ---------- */
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, mix3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
function viewM(e, t, up = [0, 0, 1]) { const z = norm(sub(e, t)); let x = cross(up, z); if (Math.hypot(...x) < 1e-4) x = [1, 0, 0]; x = norm(x); const y = cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; }
function persp(f, a, n, r) { const t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, (2 * r * n) / (n - r), 0]; }
function mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; }
const cat = (a, b, c, d, t) => a.map((_, i) => 0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t * t * t));

const VS = `#version 300 es
precision highp float;precision highp int;
layout(location=0) in vec4 aP;layout(location=1) in vec4 aN;layout(location=2) in vec2 aU;layout(location=3) in vec2 aL;
uniform mat4 uVP;uniform vec3 uLo,uSp;uniform highp sampler2D uO;
out vec3 vP;out vec3 vN;out vec2 vU,vL;flat out float vS;
void main(){int id=int(aP.w+.5);vec4 a=texelFetch(uO,ivec2(0,id),0),b=texelFetch(uO,ivec2(1,id),0),c=texelFetch(uO,ivec2(2,id),0);
  vec3 p=uLo+aP.xyz/65535.*uSp; vec3 q=(p-a.xyz)*c.xyz; float s=sin(b.w),k=cos(b.w); q=vec3(k*q.x-s*q.y,s*q.x+k*q.y,q.z)+a.xyz+b.xyz;
  vec3 n=aN.xyz/max(c.xyz,vec3(.05)); n=normalize(vec3(k*n.x-s*n.y,s*n.x+k*n.y,n.z));
  vP=q;vN=n;vU=aU/1000.;vL=aL;vS=c.w; gl_Position=a.w<.5?vec4(2.,2.,2.,1.):uVP*vec4(q,1.);}`;
const FS = `#version 300 es
precision highp float;
in vec3 vP;in vec3 vN;in vec2 vU,vL;flat in float vS;layout(location=0) out vec4 oC;
uniform sampler2D uT,uLj,uLl,uLe;uniform samplerCube uE;uniform vec3 uEye,uCol,uEm,uTint,uBL,uBH,uEP;uniform vec4 uR;/* rough, metal, coat, alpha */uniform vec4 uW;/* day, led, baked, exposure */uniform vec3 uLR;uniform float uTS,uHasT,uKind,uEnv,uLin,uMip,uSun,uDay,uOn;uniform vec4 uC0,uC1;uniform float uOut;uniform vec4 uSl;
vec3 lm(sampler2D t,float r){return pow(texture(t,vL).rgb,vec3(2.4))*r;}
vec3 agx(vec3 c){
  c=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956)*c;
  c=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859)*c;
  c=clamp((log2(max(c,1e-10))+12.47393)/16.500009,0.,1.);
  vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232; /* contrast: in the shadows it scales the whole colour, so a dark wood stays brown instead of turning red */ float y0=max(dot(c,vec3(.34,.45,.21)),1e-4),y1=max(.42+(y0-.42)*1.14,0.); c=clamp(mix(c*(y1/y0),.42+(c-.42)*1.14,smoothstep(.2,.46,y0)),0.,1.);
  c=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405)*c;
  c=pow(max(c,0.),vec3(2.2)); c=clamp(mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187)*c,0.,1.);
  return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}
float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){
  /* the wall that rises above a sloped roof is not drawn */ if(uKind>.5&&uKind<1.5&&(dot(uC0,vec4(vP,1.))>.03||dot(uC1,vec4(vP,1.))>.03))discard; /* seen from outside, the walls and the floor stop at the corners of the room */ if(uOut>.5&&uKind>.5&&uKind<1.5&&(vP.x<uBL.x-.006||vP.y<uBL.y-.006||vP.x>uBH.x+.006||vP.y>uBH.y+.006))discard;
  vec3 V=normalize(uEye-vP),N=normalize(vN); if(!gl_FrontFacing)N=-N;
  vec3 c;
  if(uKind>1.5&&uKind<2.5){c=uEm*uDay;}                     /* window backdrop */
  else{
    vec3 al=uHasT>.5?texture(uT,vU/uTS).rgb:uCol;
    /* light: soft daylight while pieces land, the baked room once they are in place */
    vec3 an=mix(vec3(.42,.39,.36),vec3(.9,.88,.86),N.z*.5+.5)*.52+vec3(1.,.96,.9)*max(dot(N,normalize(vec3(.42,-.72,.62))),0.)*.78; an*=uSun*uDay;
    vec3 L;
    if(uKind<.5){vec3 bk=lm(uLj,uLR.x)*uW.x+lm(uLl,uLR.y)*uW.y*uTint; L=mix(an,bk,uW.z);}
    else if(uKind<1.5){vec3 bk=lm(uLj,uLR.x)*uW.x+lm(uLl,uLR.y)*uW.y*uTint; L=mix(lm(uLe,uLR.z)*uW.x,bk,uW.z);}
    else L=an+.12*uDay;
    /* the part of the floor that is still waiting for its marble: a plain grey slab, not a black hole */ if(uSl.z>uSl.x&&vP.x>uSl.x&&vP.x<uSl.z&&vP.y>uSl.y&&vP.y<uSl.w){al=vec3(.27,.262,.25)*(.95+.05*hs(floor(vP.xy*40.)));L=an*.72;}
    float nv=max(dot(N,V),0.),ro=uR.y>.5?max(uR.x,.5):uR.x; vec3 F0=mix(vec3(.04),al,uR.y); vec3 F=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);
    L+=(.035+.1*uR.y)*uW.z; /* never a pitch-black side */ c=al*mix(1.-.5*F,vec3(.52),uR.y)*L; /* brushed steel also keeps part of the light it receives */
    if(uEnv>0.){vec3 R=reflect(-V,N),iv=1./(abs(R)+1e-5)*sign(R); vec3 t1=(uBH-vP)*iv,t2=(uBL-vP)*iv,tm=max(t1,t2); float d=max(min(min(tm.x,tm.y),tm.z),.05); vec3 Q=vP+R*d-uEP;
      vec3 en=textureLod(uE,Q,ro*uMip).rgb; float sh=uR.y>.5?1.:clamp(dot(L,vec3(.33))*1.6+.25,0.,1.); c+=en*F*sh*uEnv*mix(1.,.68,uR.y); if(uR.z>0.){float fc=.04+.96*pow(1.-nv,5.); c+=textureLod(uE,Q,.6).rgb*fc*uR.z*sh*uEnv;}}
    c+=uEm*(uKind>2.5&&uKind<3.5?uTint:uOn>.5?pow(al,vec3(2.6))*1.25:vec3(1.)); /* lit from inside, the stone shows its veins */
  }
  if(uLin>.5){oC=vec4(min(c,vec3(24.)),1.);return;}
  c=agx(c*uW.w)+(hs(gl_FragCoord.xy)-.5)/255.; oC=vec4(c*uR.w,uR.w);}`;
const LV = `#version 300 es
layout(location=0) in vec3 aP;uniform mat4 uVP;out float vT;void main(){vT=aP.z;gl_Position=uVP*vec4(aP.xy,.012,1.);}`;
const LF = `#version 300 es
precision highp float;in float vT;uniform float uP,uA;uniform vec3 uC;out vec4 o;void main(){if(vT>uP)discard;float h=smoothstep(uP-.03,uP,vT);float a=uA;o=vec4(mix(uC,vec3(1.,.93,.8),h)*a,a);}`;

const VQ = window.AUBE_V ? '?v=' + window.AUBE_V : '';
class Viewer {
  constructor(sec) {
    this.sec = sec; this.run = $('.v3-run', sec); this.st = $('.v3-stage', sec); this.cv = $('canvas', sec); this.key = sec.dataset.m; this.arts = $$('.v3-ph article', sec); this.met = $('.v3-meter b', sec); this.load_ = $('.v3-load', sec);
    this.p = 0; this.sp = -1; this.act = -1; this.led = 1; this.day = 0; this.ledC = 1; this.dayC = 0; this.kel = 3000; this.kc = 3000; this.free = false; this.vis = false; this.cap = 0; this.pace = new A.Pace('v3'); this.capT = 0;
    this.orb = { a: -0.72, e: 0.42, d: 1, ta: -0.72, te: 0.42, td: 1, idle: 0 }; this.arts.forEach((x) => { const h = $('h3', x), p = $('p:not(.no)', x); A.arm(h, 'lum'); h.style.setProperty('--st', '46ms'); A.arm(p, 'rise'); p.style.setProperty('--d', '.25s'); });
  }
  async start() {
    const gl = this.gl = this.cv.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' }); if (!gl) throw new Error('webgl2');
    this.cbf = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'); const an = gl.getExtension('EXT_texture_filter_anisotropic'); this.an = an ? [an.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT))] : null;
    const bar = (v) => this.load_.style.setProperty('--l', v); bar(0.08);
    await new Promise((ok, no) => { const s = document.createElement('script'); s.src = `k/${this.key}/model.js${VQ}`; s.onload = ok; s.onerror = no; document.head.appendChild(s); }); const M = this.M = window.AUBE_M; bar(0.45);
    this.prog = this.mk(VS, FS); this.lprog = this.mk(LV, LF); this.build(M); bar(0.6);
    const im = (s) => new Promise((ok) => { const i = new Image(); i.decoding = 'async'; i.onload = () => ok(i); i.onerror = () => ok(null); i.src = s; }); let done = 0; const names = [...new Set(M.g.filter((g) => g.t).map((g) => g.t))], lms = ['Sj', 'Sl', 'Se', 'Fj', 'Fl'], tot = names.length + lms.length, tick = (i) => { bar(0.6 + 0.4 * ++done / tot); return i; };
    this.T = {}; const reps = {}; M.g.forEach((g) => { if (g.t) reps[g.t] = g.rep; });
    await Promise.all([...names.map((n) => im(`k/t/${n}.webp${VQ}`).then((i) => { this.T[n] = this.tex(i, true, reps[n]); tick(); })), ...lms.map((n) => im(`k/${this.key}/lm_${n}.webp${VQ}`).then((i) => { this.T[n] = this.tex(i, false); tick(); }))]);
    this.white = this.tex(null); this.env(); this.dummy = gl.createTexture(); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_CUBE_MAP, this.dummy); for (let i = 0; i < 6; i++) gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255])); gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_MIN_FILTER, gl.NEAREST); this.ready = true; this.st.classList.add('ok'); this.ui(); this.kick();
  }
  mk(v, f) { const gl = this.gl, sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; }; const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; return { p, u: new Proxy(u, { get: (o, n) => (n in o ? o[n] : (o[n] = gl.getUniformLocation(p, n))) }) }; }
  tex(im, srgb, rep) {
    const gl = this.gl, t = gl.createTexture(); gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    if (!im) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([90, 90, 90, 255])); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); return t; }
    gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); const w = srgb ? (rep ? gl.REPEAT : gl.MIRRORED_REPEAT) : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, w); if (srgb && this.an) gl.texParameterf(gl.TEXTURE_2D, ...this.an); return t;
  }
  build(M) {
    const gl = this.gl, dec = (s, T) => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return new T(a.buffer); }, n = M.nv, p = dec(M.V.p, Uint16Array), o = dec(M.V.o, Uint16Array), nn = dec(M.V.n, Int8Array), u = dec(M.V.u, Int16Array), l = dec(M.V.l, Uint16Array), ix = dec(M.V.i, M.big ? Uint32Array : Uint16Array);
    const P = new Uint16Array(n * 4), N = new Int8Array(n * 4), U = new Int16Array(n * 2), L = new Uint16Array(n * 2); for (let i = 0; i < n; i++) { P[i * 4] = p[i]; P[i * 4 + 1] = p[n + i]; P[i * 4 + 2] = p[2 * n + i]; P[i * 4 + 3] = o[i]; N[i * 4] = nn[i]; N[i * 4 + 1] = nn[n + i]; N[i * 4 + 2] = nn[2 * n + i]; U[i * 2] = u[i]; U[i * 2 + 1] = u[n + i]; L[i * 2] = l[i]; L[i * 2 + 1] = l[n + i]; }
    this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); const at = (i, d, s, t, nz) => { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, s, t, nz, 0, 0); };
    at(0, P, 4, gl.UNSIGNED_SHORT, false); at(1, N, 4, gl.BYTE, true); at(2, U, 2, gl.SHORT, false); at(3, L, 2, gl.UNSIGNED_SHORT, true); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); gl.bindVertexArray(null); this.it = M.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT; this.is = M.big ? 4 : 2;
    M.V = null; this.O = new Float32Array(M.objs.length * 12); this.ot = gl.createTexture(); gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D, this.ot); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, 3, M.objs.length); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.NEAREST);
    this.moving = M.objs.filter((q) => q[11] > 0 && !q[12]).length;
    { const no = M.objs.length, bb = new Float32Array(no * 6).fill(1e9); for (let i = 0; i < n; i++) { const k = o[i] * 6; for (let c = 0; c < 3; c++) { const v = M.lo[c] + p[c * n + i] / 65535 * M.sp[c]; bb[k + c] = Math.min(bb[k + c], v); bb[k + 3 + c] = Math.min(bb[k + 3 + c], -v); } } this.bb = bb; }
    /* the plan: the room, then the footprint of each piece, drawn like with a pen */
    const seg = [], F = M.floor, rects = [[F[0], F[1], F[2], F[3]], ...M.plan], N0 = rects.length; rects.forEach((r, i) => { const t0 = i / N0 * 0.7, t1 = t0 + 0.3, c = [[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]], [r[0], r[1]]]; for (let k = 0; k < 4; k++) { const n2 = 12; for (let s = 0; s < n2; s++) { const f = (a) => [lerp(c[k][0], c[k + 1][0], a), lerp(c[k][1], c[k + 1][1], a), lerp(t0, t1, (k + a) / 4)]; seg.push(...f(s / n2), ...f((s + 1) / n2)); } } });
    this.lv = gl.createVertexArray(); gl.bindVertexArray(this.lv); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(seg), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null); this.ln = seg.length / 3;
    /* camera path, sized on the furniture */
    const B = M.box, cx = (B[0] + B[3]) / 2, cy = (B[1] + B[4]) / 2, w = Math.max(3.4, B[3] - B[0]), d = Math.max(3, B[4] - B[1]), S = this.S = Math.min(9.3, Math.max(w + 0.9, (d + 0.9) * 1.16)); this.C = [cx, cy, 0.95]; this.w = w; this.d = d; const cam = CAMS[this.key], tall = this.key === 'chene' || this.key === 'noyer'; /* a full-height wall on the left: the camera goes round by the right */
    this.path = [
      { p: 0, e: [cx, cy - 0.05, S * 2.35], t: [cx, cy, 0], f: 34 }, { p: 0.09, e: [cx + S * 0.12, cy - S * 0.35, S * 2.15], t: [cx, cy, 0.1], f: 34 }, { p: 0.25, e: [cx + S * 0.95, cy - S * 1.15, S * 1.05], t: [cx, cy, 0.6], f: 34 },
      { p: 0.46, e: [cx + S * (tall ? 0.62 : 0.15), cy - S * (tall ? 1.4 : 1.55), S * 0.72], t: [cx, cy + 0.1, 0.8], f: 33 }, { p: 0.64, e: [cx + S * (tall ? 0.7 : -0.62), cy - S * 1.2, S * 0.52], t: [cx + (tall ? -0.1 : 0.1), cy + 0.1, 0.95], f: 34 }, { p: 0.8, e: [lerp(cx, cam.p[0], 0.9), cam.p[1] - S * 0.16, cam.p[2] + 0.25], t: cam.t, f: cam.f + 2 }, { p: 0.9, e: cam.p, t: cam.t, f: cam.f }, { p: 1, e: cam.p, t: cam.t, f: cam.f }];
  }
  env() { const gl = this.gl, n = this.en = A.SMALL ? 64 : 128; this.mip = Math.log2(n) - 1.2; this.ct = gl.createTexture(); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_CUBE_MAP, this.ct); const hf = !!this.cbf; for (let i = 0; i < 6; i++) gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, 0, hf ? gl.RGBA16F : gl.RGBA8, n, n, 0, gl.RGBA, hf ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null); gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.generateMipmap(gl.TEXTURE_CUBE_MAP); this.fb = gl.createFramebuffer(); this.rb = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, this.rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, n, n); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.rb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X, this.ct, 0); this.envOk = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null); this.ep = [this.C[0], this.C[1] - this.d * 0.18, 1.45]; }
  probe(L) { if (!this.envOk) return; const gl = this.gl, n = this.en, D = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], Up = [[0, -1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0], [0, -1, 0]]; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, n, n); const pr = persp(Math.PI / 2, 1, 0.05, 40); for (let i = 0; i < 6; i++) { gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, this.ct, 0); gl.clearColor(0.02, 0.015, 0.01, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); this.scene(mul(pr, viewM(this.ep, [this.ep[0] + D[i][0], this.ep[1] + D[i][1], this.ep[2] + D[i][2]], Up[i])), this.ep, L, true); } gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_CUBE_MAP, this.ct); gl.generateMipmap(gl.TEXTURE_CUBE_MAP); }
  near() { const b = this.bb, e = this.ep, no = this.M.objs.length; this.nr = new Uint8Array(no); for (let i = 0; i < no; i++) { let d = 0, m = 0; for (let c = 0; c < 3; c++) { const lo = b[i * 6 + c], hi = -b[i * 6 + 3 + c]; m = Math.max(m, hi - lo); d += Math.pow(Math.max(lo - e[c], e[c] - hi, 0), 2); } if (m < 0.75 && d < 1.1) this.nr[i] = 1; } }
  pieces(p) {
    const Q = this.M.objs, O = this.O; let n = 0; const net = lin(p, 0.7, 0.8);
    for (let i = 0; i < Q.length; i++) { const q = Q[i], j = i * 12, st = q[11] <= 0; let e = 1, v = 1; if (!st) { v = p >= q[10] ? 1 : 0; const x = clamp((p - q[10]) / (q[11] - q[10])); e = 1 - Math.pow(1 - x, 3); if (v && x >= 1 && !q[12]) n++; } if ((q[12] && net >= 1) || (q[13] && !this.ins) || (this.prb && this.nr[i])) v = 0; const r = 1 - e;
      O[j] = q[0]; O[j + 1] = q[1]; O[j + 2] = q[2]; O[j + 3] = v; O[j + 4] = q[3] * r; O[j + 5] = q[4] * r; O[j + 6] = q[5] * r; O[j + 7] = q[6] * r; const k = q[12] ? 1 - net : 1; O[j + 8] = lerp(q[7], 1, e) * k; O[j + 9] = lerp(q[8], 1, e) * k; O[j + 10] = lerp(q[9], 1, e) * k; O[j + 11] = e; }
    const gl = this.gl; gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D, this.ot); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, Q.length, gl.RGBA, gl.FLOAT, O); return n;
  }
  scene(vp, eye, L, linear) {
    const gl = this.gl, M = this.M, { p, u } = this.prog; gl.useProgram(p); gl.bindVertexArray(this.vao); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND);
    gl.uniformMatrix4fv(u.uVP, false, vp); gl.uniform3fv(u.uEye, eye); gl.uniform3fv(u.uLo, M.lo); gl.uniform3fv(u.uSp, M.sp); [['uT', 0], ['uLj', 1], ['uLl', 2], ['uLe', 3], ['uE', 7], ['uO', 8]].forEach(([n, i]) => gl.uniform1i(u[n], i));
    gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D, this.ot); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.T.Se || this.white); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_CUBE_MAP, linear ? this.dummy : this.ct);
    const F = M.floor; gl.uniform3f(u.uBL, F[0], F[1], 0); gl.uniform3f(u.uBH, F[2], F[3], 2.65); gl.uniform3fv(u.uEP, this.ep); /* seen from outside, the walls are cut a little under the roof: the marks its beams leave go with them */ const dn = this.ins ? 0 : this.key === 'arche' ? 0.4 : 0.08, ro = (M.roof || []).map((q) => [q[0], q[1], q[2], q[3] + dn]), no = [0, 0, 0, -1]; gl.uniform4fv(u.uC0, ro[0] || no); gl.uniform4fv(u.uC1, ro[1] || no); gl.uniform3fv(u.uTint, L.tint); gl.uniform4f(u.uW, L.day, L.led, L.bake, L.exp); gl.uniform1f(u.uDay, L.sky); gl.uniform1f(u.uSun, L.sun); gl.uniform1f(u.uLin, linear ? 1 : 0); gl.uniform1f(u.uOut, this.ins ? 0 : 1); gl.uniform1f(u.uMip, this.mip);
    const has = !!this.T.Fj, env = linear || !this.envOk ? 0 : 1, draw = (g) => {
      if (this.key === 'foret' && /Parquet/.test(g.n || '')) gl.uniform4f(u.uSl, -0.02, -3.35, 6, 0); else gl.uniform4f(u.uSl, 1, 1, 0, 0);
      gl.uniform1f(u.uEnv, /Marbre noir/.test(g.n || '') ? env * 0.3 : env);   /* a white room reflected in full would turn the black marble grey */
      const led = /LED|Ruban|Ampoule/i.test(g.n || ''), ext = g.p === 4, gls = g.p === 5, onyx = /Onyx_Lum/.test(g.n || ''), kind = ext ? 2 : g.p === 3 ? 4 : led ? 3 : g.p === 1 ? 1 : 0; gl.uniform1f(u.uKind, kind); gl.uniform1f(u.uOn, onyx ? 1 : 0);
      const S = g.p === 1, a = this.T[S ? 'Sj' : 'Fj'] || this.white, b = this.T[S ? 'Sl' : 'Fl'] || this.white; gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, a); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, b); gl.uniform3f(u.uLR, has ? M.lm[S ? 'Sj' : 'Fj'] : 3, has ? M.lm[S ? 'Sl' : 'Fl'] : 0.5, M.lm.Se || 3);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g.t ? this.T[g.t] : this.white); gl.uniform1f(u.uHasT, g.t ? 1 : 0); gl.uniform1f(u.uTS, g.ts || 1); gl.uniform3fv(u.uCol, g.col); gl.uniform4f(u.uR, g.r, g.m, Math.min(0.6, g.coat || 0), gls ? 0.16 : 1);
      if (ext) gl.uniform3f(u.uEm, 2.6 * L.win, 2.9 * L.win, 3.3 * L.win); else if (led) { const e = 5.5 * L.ledv + 0.05; gl.uniform3f(u.uEm, e, e * 0.82, e * 0.62); } else if (onyx) { const e = 0.9 * L.ledv; gl.uniform3f(u.uEm, e, e * 0.86, e * 0.62); } else gl.uniform3f(u.uEm, 0, 0, 0);
      if (g.p === 1) { gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); } else gl.disable(gl.CULL_FACE); gl.drawElements(gl.TRIANGLES, g.c, this.it, g.a * this.is);
    };
    const seeOut = eye[2] < 2.75; M.g.forEach((g) => { if (g.p !== 5 && (g.p !== 4 || seeOut || this.key === 'onyx')) draw(g); }); if (!linear) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); M.g.forEach((g) => { if (g.p === 5) draw(g); }); gl.depthMask(true); gl.disable(gl.BLEND); } gl.bindVertexArray(null);
  }
  camAt(p) { const P = this.path; let i = 0; while (i < P.length - 2 && p > P[i + 1].p) i++; const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], t = ease(lin(p, b.p, c.p)) * 0.4 + lin(p, b.p, c.p) * 0.6; return { e: i >= P.length - 3 ? mix3(b.e, c.e, t) : cat(a.e, b.e, c.e, d.e, t), t: mix3(b.t, c.t, t), f: lerp(b.f, c.f, t) }; }
  /* when the coffee corner lights up, the camera turns towards it: it would sit behind the words, or out of a phone's frame */
  look(p, small) { const c = this.camAt(p), q = CAFE[this.key], k = q ? ease(lin(p, q[4] || 0.79, q[5] || 0.9)) * (small ? q[6] === undefined ? 0.94 : q[6] : q[3]) : 0; return k > 0 ? { e: c.e, t: mix3(c.t, q, k), f: c.f } : c; }
  kick() { if (!this.raf && this.vis) this.raf = requestAnimationFrame((n) => this.frame(n)); }
  frame(now) {
    this.raf = 0; if (!this.ready) return; const rw = (now - (this.last || now)) / 1000, dt = Math.min(0.06, rw || 0.016); this.last = now; const gl = this.gl, M = this.M; let mv = false;
    if (this.sp < 0 || REDUCED) this.sp = this.p; const d = this.p - this.sp; this.sp += d * (1 - Math.exp(-dt * 7)); if (Math.abs(d) > 5e-5) mv = true; else this.sp = this.p; const p = clamp(this.sp / 0.9), free = this.sp > 0.915;
    if (free !== this.free) { this.free = free; this.st.classList.toggle('free', free); this.orb.idle = now + 900; if (free) { this.fromCam = this.look(1, this.W / this.H < 0.85); this.fk = 0; this.preset(0, true); } }
    let i = -1; PH[this.key].forEach((q, j) => { if (p >= q) i = j; }); if (i !== this.act) { this.act = i; this.arts.forEach((x, j) => { const on = j === i; x.classList.toggle('on', on); if (on) $$('[data-fx]', x).forEach((q) => A.replay(q)); }); }
    if (p !== this.pp) { this.pp = p; this.n = this.pieces(p); if (this.met) this.met.textContent = Math.round(this.n / this.moving * (+this.sec.dataset.n || this.moving)); /* reflections: every frame, or ten times a second on a slow card */ if (this.pace.q === 1 || now - this.capT > 100) this.cap = 0; else this.owe = 1; }
    /* light: by day while it is being built, then night falls and the strips come on one after the other */
    const nt = ease(lin(p, 0.8, 0.88)), lp = lin(p, 0.835, 0.915), on = this.led ? A.lamp(lp) : 0, dy = this.free || p >= 0.999 ? this.day : 0; this.ledC += (on - this.ledC) * (this.free ? Math.min(1, dt * 9) : 1); this.dayC += (dy - this.dayC) * Math.min(1, dt * 5); this.kc += (this.kel - this.kc) * Math.min(1, dt * 7); if (Math.abs(on - this.ledC) > 0.004 || Math.abs(dy - this.dayC) > 0.004 || Math.abs(this.kc - this.kel) > 2) { mv = true; this.cap = 0; }
    const X = LOOK[this.key], night = nt * (1 - this.dayC), L = { day: lerp(X.d, X.n, night), led: X.l * this.ledC * (1 - 0.6 * this.dayC), ledv: this.ledC, bake: ease(lin(p, 0.66, 0.82)), exp: lerp(X.xd, X.xn, nt * (1 - this.dayC)), sky: lerp(1, 0.1, night), sun: X.s, win: lerp(1.1, 0.012, night), tint: A.tint(this.kc) };
    if (this.owe && !mv) { this.cap = 0; this.owe = 0; } this.size(mv || this.mv0 ? this.pace.q : 1); const W = this.W, H = this.H, small = W / H < 0.85; let cam = this.look(p, small);
    /* the model turns by itself only where the card keeps up: elsewhere it stands still, in full definition, until it is dragged */
    const roll = this.free && this.orb.auto && !REDUCED && this.pace.q > 0.84;
    if (this.free) { const o = this.orb; if (now > o.idle && roll) { o.ta = o.b0 + Math.sin((now - o.idle) * 0.00024) * o.sw; mv = true; } o.a += (o.ta - o.a) * Math.min(1, dt * 7); o.e += (o.te - o.e) * Math.min(1, dt * 7); o.d += (o.td - o.d) * Math.min(1, dt * 5); if (Math.abs(o.ta - o.a) + Math.abs(o.te - o.e) + Math.abs(o.td - o.d) > 5e-4) mv = true; const R = this.S * 1.62 * o.d, c = this.C, t = o.tg || c, oc = { e: [t[0] - Math.sin(o.a) * Math.cos(o.e) * R, t[1] - Math.cos(o.a) * Math.cos(o.e) * R, t[2] + Math.sin(o.e) * R], t, f: o.f || 34 }; this.fk = Math.min(1, this.fk + dt / 1.7); if (this.fk < 1) mv = true; const k = ease(this.fk), f = this.fromCam; cam = { e: mix3(f.e, oc.e, k), t: mix3(f.t, oc.t, k), f: lerp(f.f, oc.f, k) }; this.lastCam = cam; }
    /* seen from outside, the ceiling and its beams step aside */
    const F = M.floor, ins = cam.e[2] < 2.7 && cam.e[0] > F[0] - 1.2 && cam.e[0] < F[2] + 1.2 && cam.e[1] > F[1] - 1.9 && cam.e[1] < F[3] + 0.5; if (ins !== this.ins) { this.ins = ins; this.pieces(p); }
    if (this.cap === 0) { const k = this.ins; this.ins = this.prb = true; if (!this.nr) this.near(); this.pieces(p); this.probe(L); this.ins = k; this.prb = false; this.pieces(p); this.cap = 1; this.capT = now; }
    /* on a wide screen the room sits to the right of the captions, on a phone above them */
    const asp = W / H, fv = small ? 2 * Math.atan(Math.tan(cam.f * Math.PI / 360) * (asp < 0.62 ? 1.5 : 1.2)) : cam.f * Math.PI / 180, sh = this.free ? 1 - ease(this.fk) : 1, inn = lin(p, 0.72, 0.84), P = persp(fv, asp, 0.08, 60); if (!small) P[8] = -0.2 * sh * (1 - inn * 0.65); else P[9] = -0.24 * sh * (1 - inn * 0.2) - 0.13 * (1 - sh);   /* and above the buttons of the free visit */
    const vp = mul(P, viewM(cam.e, cam.t, cam.e[2] - cam.t[2] > 3 * Math.hypot(cam.e[0] - cam.t[0], cam.e[1] - cam.t[1]) ? [0, 1, 0] : [0, 0, 1])); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.clearColor(0.043, 0.031, 0.02, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); this.scene(vp, cam.e, L, false);
    const la = 1 - lin(p, 0.3, 0.48); if (la > 0) { const { p: q, u } = this.lprog; gl.useProgram(q); gl.bindVertexArray(this.lv); gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.uniformMatrix4fv(u.uVP, false, vp); gl.uniform1f(u.uP, lin(p, 0, 0.13) * 1.05); gl.uniform1f(u.uA, la); gl.uniform3f(u.uC, 0.42, 0.29, 0.13); gl.drawArrays(gl.LINES, 0, this.ln); gl.disable(gl.BLEND); gl.bindVertexArray(null); }
    /* slower machine: fewer pixels while it moves, never fewer pieces; full definition at rest */
    if (mv && this.mv0) this.pace.tick(rw); const back = !mv && this.mv0; this.mv0 = mv;
    if (mv || back || roll) this.kick();
  }
  size(q = 1) { const r = this.st.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2, Math.sqrt(2.9e6 / Math.max(1, r.width * r.height))) * q, w = Math.round(r.width * d), h = Math.round(r.height * d); if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; } this.W = w; this.H = h; }
  preset(i, first) {
    const o = this.orb, c = this.C; o.auto = i === 0; if (!first) this.fromCam = this.lastCam; this.fk = 0; const c0 = CAMS[this.key]; o.f = 34; o.tg = [c[0], c[1], 0.9];
    const lk = LOOK[this.key], bx = this.st.getBoundingClientRect(), tall = bx.width / bx.height < 0.85, O = (tall && lk.om) || lk.o || [-0.72, 0.42]; /* om: the whole room seen on a phone, from further back */ if (i === 0) { o.ta = O[0]; o.te = O[1]; o.td = O[2] || 1; } else if (i === 1) { o.ta = 0; o.te = 0.1; o.td = tall ? 1.36 : 0.98; } else if (i === 2) { const v = sub(c0.p, c0.t), l = Math.hypot(...v); o.tg = [...c0.t]; o.td = l / (this.S * 1.62); o.ta = Math.atan2(-v[0], -v[1]); o.te = Math.asin(v[2] / l); o.f = c0.f + 3; } else { o.ta = 0; o.te = 1.45; o.td = tall ? 1.5 : 1.12; o.tg = [c[0], c[1], 0]; }
    /* the visit stays on the open side of the room: never behind the cabinets */ o.b0 = o.ta; const LM = { quartz: [-0.4, 0.36], noyer: [-0.46, 0.3], arche: [-0.72, 1], chene: [-1.1, 0.12], clair: [-1.1, 0.3] }[this.key] || [-1, 1]; o.mn = i === 2 ? o.ta - 0.5 : i === 3 ? -3.1 : LM[0]; o.mx = i === 2 ? o.ta + 0.5 : i === 3 ? 3.1 : LM[1]; o.sw = i === 3 ? 0.2 : i === 2 ? 0.16 : Math.min(0.3, o.b0 - o.mn, o.mx - o.b0);
    o.a = o.ta; o.e = o.te; o.d = o.td; o.idle = performance.now() + 2600; this.kick();
  }
  ui() {
    const cv = this.cv, o = this.orb; let on = null; cv.addEventListener('pointerdown', (e) => { if (!this.free) return; on = [e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); o.auto = false; }); cv.addEventListener('pointermove', (e) => { if (!on) return; const x = e.clientX - on[0], y = e.clientY - on[1]; on = [e.clientX, e.clientY]; o.ta = clamp(o.ta + x * 0.0056, o.mn, o.mx); o.te = clamp(o.te + y * 0.004, -0.02, 1.5); this.kick(); }); const up = () => { on = null; }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.tabIndex = 0; cv.setAttribute('role', 'application'); cv.setAttribute('aria-label', 'Modèle 3D de la cuisine. Flèches pour tourner.'); cv.addEventListener('keydown', (e) => { const k = { ArrowLeft: [-0.16, 0], ArrowRight: [0.16, 0] }[e.key]; if (!k || !this.free) return; e.preventDefault(); o.auto = false; o.ta = clamp(o.ta + k[0], o.mn, o.mx); this.kick(); });
    const vb = $$('[data-v]', this.sec); vb.forEach((b) => b.addEventListener('click', () => { vb.forEach((q) => q.setAttribute('aria-pressed', String(q === b))); this.preset(+b.dataset.v); }));
    const tg = (s, k) => { const b = $(s, this.sec); b.addEventListener('click', () => { this[k] = this[k] ? 0 : 1; b.setAttribute('aria-pressed', String(!!this[k])); this.kick(); }); }; tg('[data-led]', 'led'); tg('[data-day]', 'day');
    const kb = $('[data-k]', this.sec), KS = [2700, 3000, 4000, 6000]; kb.addEventListener('click', () => { this.kel = KS[(KS.indexOf(this.kel) + 1) % 4]; kb.setAttribute('aria-label', 'Changer la couleur de la lumière, ' + A.kName(this.kel).toLowerCase() + ' en ce moment'); document.documentElement.style.setProperty('--led', A.cssK(this.kel)); this.kick(); });
    $('[data-re]', this.sec).addEventListener('click', () => { scrollTo({ top: this.run.getBoundingClientRect().top + scrollY, behavior: REDUCED ? 'auto' : 'smooth' }); });
  }
}
/* thresholds of the captions; the hero's camera, where the lights come on; balance of day and strips */
const PH = window.AUBE_P, CAMS = window.AUBE_C, LOOK = window.AUBE_L, CAFE = { arche: [2.1, 5.7, 1.5, 0.62, 0.6, 0.74, 0.5], chene: [0.5, 1.35, 1.36, 0.74], noyer: [0.55, 1.25, 1.5, 0.72], ligne: [0.48, 3.9, 1.5, 0.7] };
if (box) {
  const v = new Viewer(box); window.__v3 = v; let asked = false; const fail = (e) => { console.warn('3D temps réel indisponible', e); const m = $('.vid video', document); v.st.classList.add('ok'); const f = document.createElement('video'); f.className = 'v3-vid'; f.muted = f.loop = f.playsInline = f.autoplay = true; f.src = m ? m.getAttribute('src').replace('film.mp4', 'assemblage.mp4') : ''; v.st.insertBefore(f, v.cv.nextSibling); };
  const go = () => { if (!asked) { asked = true; v.start().catch(fail); } };
  new IntersectionObserver((e) => { if (e[0].isIntersecting) go(); }, { rootMargin: '140% 0px' }).observe(box); new IntersectionObserver((e) => { v.vis = e[0].isIntersecting; v.kick(); }, { rootMargin: '4% 0px' }).observe(v.st);
  A.onScroll(v.run, (r, vh) => { v.p = clamp(-r.top / Math.max(1, r.height - vh)); v.kick(); }); addEventListener('resize', () => v.kick(), { passive: true });
}
