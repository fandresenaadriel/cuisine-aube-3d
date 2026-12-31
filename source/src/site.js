/* Cuisine Aube, moteur d'animations du site. Sans dépendance.
   Textes : lum (les lettres s'allument), slice (tranches), stand (les mots se dressent), rise (derrière une ligne), deep (depuis la profondeur),
   track (légende qui s'écarte), fill (mot à mot au défilement), count (compteur). Éléments : slit, lamp, rule, up, draw. */
(() => {
'use strict';
const D = document, R = D.documentElement, $ = (s, r = D) => r.querySelector(s), $$ = (s, r = D) => [...r.querySelectorAll(s)];
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const SMALL = matchMedia('(max-width: 760px)').matches;
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), lerp = (a, b, k) => a + (b - a) * k, ease = (x) => x * x * (3 - 2 * x), lin = (p, a, b) => clamp((p - a) / (b - a));
const A = window.Aube = { REDUCED, SMALL, clamp, lerp, ease, lin, $, $$ };

/* ---------- one scroll loop for the whole page ---------- */
const subs = new Set(); let queued = false;
function tick() { queued = false; const vh = innerHeight; subs.forEach((s) => { const r = s.el.getBoundingClientRect(); if (r.bottom > -vh * 0.5 && r.top < vh * 1.5) { s.fn(r, vh); s.live = true; } else if (s.live) { s.fn(r, vh); s.live = false; } }); }
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(tick); } };
A.onScroll = (el, fn) => { const s = { el, fn, live: true }; subs.add(s); ask(); return s; };
A.ask = ask;
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask, { passive: true });

/* ---------- splitting: the reading stays intact for screen readers and copy-paste ---------- */
function splitWords(el, inner) {
  let w = 0;
  const walk = (node) => {
    for (const ch of [...node.childNodes]) {
      if (ch.nodeType === 3) {
        const f = D.createDocumentFragment();
        for (const part of ch.textContent.split(/([ \n\t\r]+)/)) {
          if (!part) continue;
          if (/^[ \n\t\r]+$/.test(part)) { f.appendChild(D.createTextNode(' ')); continue; }
          const s = D.createElement('span'); s.className = 'wd'; s.style.setProperty('--w', w++);
          if (inner) { const i = D.createElement('span'); i.className = 'wi'; i.style.setProperty('--w', w - 1); i.textContent = part; s.appendChild(i); } else s.textContent = part;
          f.appendChild(s);
        }
        node.replaceChild(f, ch);
      } else if (ch.nodeType === 1 && !/^(BR|SVG|IMG|BUTTON|INPUT)$/i.test(ch.tagName)) walk(ch);
    }
  };
  walk(el); return w;
}
function splitChars(el) {
  if (!el.hasAttribute('aria-label') && /^H[1-6]$/.test(el.tagName)) el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
  splitWords(el); const all = [];
  $$('.wd', el).forEach((wd) => { const t = [...wd.textContent]; wd.textContent = ''; t.forEach((c) => { const s = D.createElement('span'); s.className = 'c'; s.textContent = c; wd.appendChild(s); all.push(s); }); if (el.hasAttribute('aria-label')) wd.setAttribute('aria-hidden', 'true'); });
  const mid = (all.length - 1) / 2; all.forEach((s, i) => { s.style.setProperty('--i', i); s.style.setProperty('--o', (i - mid).toFixed(1)); s.style.setProperty('--m', Math.abs(i - mid).toFixed(1)); });
  return all.length;
}
/* the title in horizontal bands, each one sliding back into line; removed once they are aligned */
function playSlice(el) {
  const lh = parseFloat(getComputedStyle(el).lineHeight) || 60, n = Math.max(4, Math.min(12, Math.round(el.offsetHeight / lh) * 4)), src = el.innerHTML, w = el.offsetWidth; el.classList.add('slicing');
  const sl = [];
  for (let k = 0; k < n; k++) {
    const s = D.createElement('span'); s.className = 'sl'; s.setAttribute('aria-hidden', 'true'); s.innerHTML = src;
    s.style.setProperty('--a', (k / n * 100 - (k ? 0.05 : 14)).toFixed(3) + '%'); s.style.setProperty('--b', (100 - (k + 1) / n * 100 - (k < n - 1 ? 0.05 : 18)).toFixed(3) + '%');
    s.style.setProperty('--x', ((k % 2 ? 1 : -1) * (0.1 + ((k * 7) % 5) * 0.045) * w).toFixed(0) + 'px'); s.style.setProperty('--k', k); sl.push(s);
  }
  el.append(...sl); const done = () => { sl.forEach((s) => s.remove()); el.classList.remove('slicing'); };
  sl[n - 1].addEventListener('animationend', done, { once: true }); setTimeout(done, 3200);
}
const mctx = D.createElement('canvas').getContext('2d');
function prepCount(el) {
  const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize); mctx.font = cs.fontWeight + ' ' + fs + 'px ' + cs.fontFamily;
  const t = el.textContent; el.setAttribute('aria-label', t); el.textContent = ''; let w = 0;
  for (const c of t) {
    if (/\d/.test(c)) { const d = D.createElement('span'); d.className = 'dg'; d.setAttribute('aria-hidden', 'true'); d.dataset.v = c; d.style.width = (mctx.measureText(c).width / fs).toFixed(3) + 'em'; const s = D.createElement('span'); s.style.setProperty('--w', w++); for (let k = 0; k < 10; k++) { const i = D.createElement('i'); i.textContent = k; s.appendChild(i); } d.appendChild(s); el.appendChild(d); }
    else { const s = D.createElement('span'); s.setAttribute('aria-hidden', 'true'); s.textContent = c; el.appendChild(s); }
  }
}

/* every piece of text gets an entrance: the ones written in the page, and a quiet one for all the others */
function prep(root = D) {
  if (REDUCED) return;
  $$('main :is(p, h3, h4, dt, dd, li, figcaption, summary > span:not(.no)), footer :is(p, .f-grid > *)', root).forEach((el) => {
    if (el.closest('[data-fx], [data-still], .film, .menu, .sw, .v3, .rl-ui, .stack, .vid, .idx, nav, .cine') || el.querySelector('[data-fx], p, ul, ol, dl, button, a.btn, figure, img, svg') || !el.textContent.trim()) return;
    el.dataset.fx = 'rise';
  });
  $$('main .btn, main .g-ctrl button', root).forEach((b) => { if (!b.closest('[data-still], .film, .v3, .stack, .rl-ui, .cine, .vid, .up')) b.classList.add('up'); });
  $$('[data-fx]', root).forEach((el) => {
    if (el._fx) return; el._fx = 1; const k = el.dataset.fx;
    if (k === 'lum' || k === 'deep' || k === 'track') splitChars(el);
    else if (k === 'stand') splitWords(el); else if (k === 'rise') splitWords(el, true); else if (k === 'count') prepCount(el);
    else if (k === 'fill') { splitWords(el); const ws = $$('.wd', el); A.onScroll(el, (r, vh) => { const p = lin(vh - r.top, vh * 0.16, vh * 0.42 + r.height * 0.9), n = p * (ws.length + 0.5); ws.forEach((w, i) => w.classList.toggle('on', i < n)); }); }
  });
}
function enter(el) {
  if (el.classList.contains('in')) return; el.classList.add('in');
  if (el.dataset.fx === 'slice' && !REDUCED) playSlice(el);
  if (el.dataset.fx === 'count') requestAnimationFrame(() => requestAnimationFrame(() => $$('.dg', el).forEach((d) => { d.firstChild.style.transform = 'translateY(-' + d.dataset.v + 'em)'; })));
}
A.enter = enter;
A.arm = (el, kind) => { if (REDUCED) return; el.dataset.fx = kind; el.dataset.wait = ''; if (el._fx) return; el._fx = 1; if (kind === 'lum' || kind === 'deep' || kind === 'track') splitChars(el); else splitWords(el, kind === 'rise'); };
A.replay = (el) => { el.classList.remove('in'); void el.offsetWidth; el.classList.add('in'); };
const io = new IntersectionObserver((es) => { es.forEach((e) => { if (e.isIntersecting) { io.unobserve(e.target); enter(e.target); } }); }, { rootMargin: '0px 0px -5% 0px', threshold: 0.06 });
const SEL = '[data-fx]:not([data-fx="fill"]):not([data-wait]), .slit:not([data-wait]), .lamp, .rule, .up, .draw, .faq details';
function watch(root = D) { $$(SEL, root).forEach((el) => { if (!el._io) { el._io = 1; io.observe(el); } }); }
/* neighbours enter one after the other */
function stagger() {
  $$('[data-stagger]').forEach((p) => { const st = parseFloat(p.dataset.stagger) || 0.09; [...p.children].forEach((c, i) => { c.style.setProperty('--d', (i % 6 * st).toFixed(2) + 's'); $$('.slit, .lamp, .rule, [data-fx], .up', c).forEach((x) => x.style.setProperty('--d', (i % 6 * st + (x.matches('[data-fx], .up') ? 0.15 : 0)).toFixed(2) + 's')); }); });
}

/* ---------- labels that roll ---------- */
$$('.nav a, .f-grid a, .btn').forEach((a) => { if (a.querySelector('.roll')) return; const t = [...a.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim()); if (!t) return; const s = D.createElement('span'); s.className = 'roll'; const x = t.textContent.trim(); s.innerHTML = '<span></span><span aria-hidden="true"></span>'; s.children[0].textContent = x; s.children[1].textContent = x; a.replaceChild(s, t); });

/* ---------- header and menu ---------- */
const top = $('.top'), HERO = !!$('.rl'); let lastY = scrollY;   // sur une page de texte, l'en-tête devient plein dès qu'on défile
addEventListener('scroll', () => { const y = scrollY; if (!top) return; if (!D.body.classList.contains('home')) top.classList.toggle('solid', y > (HERO ? innerHeight * 0.5 : 24)); if (Math.abs(y - lastY) > 6) { top.classList.toggle('up', y > lastY && y > 300 && !R.classList.contains('menu-open')); lastY = y; } }, { passive: true });
const burger = $('.burger'), menu = $('.menu');
function setMenu(on) {
  R.classList.toggle('menu-open', on); burger.setAttribute('aria-expanded', String(on)); menu.inert = !on; D.body.style.overflow = on ? 'hidden' : '';
  if (on && !REDUCED) $$('a[data-l]', menu).forEach((a, i) => { a.classList.remove('in'); a.style.setProperty('--d', 0.28 + i * 0.1 + 's'); a.style.setProperty('--st', '34ms'); void a.offsetWidth; a.classList.add('in'); });
}
if (burger) { menu.inert = true; if (!REDUCED) $$('a[data-l]', menu).forEach((a) => { a.dataset.fx = 'lum'; a.dataset.wait = ''; }); burger.addEventListener('click', () => setMenu(!R.classList.contains('menu-open'))); addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); }); }

/* ---------- from page to page: the screen closes on a line of light ---------- */
const pt = $('.pt'), ptL = pt && $('span', pt), KEY = 'aube-pt';
const ss = { get: (k) => { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v); } catch (e) {} } };
A.ss = ss;
/* the colour of the light, in words */
A.kName = (k) => (k < 2850 ? 'Très chaude' : k < 3500 ? 'Chaude' : k < 5000 ? 'Neutre' : 'Froide');
/* a slower graphics card gets fewer pixels while things move, and the full picture as soon as they rest */
A.Pace = class {
  constructor(key) { this.key = 'aube-q-' + key; this.q = clamp(parseFloat(ss.get(this.key)) || 1, 0.6, 1); this.e = 0.0167; this.n = 0; }
  tick(raw) { if (!(raw > 0) || raw > 0.12) return; this.e += (raw - this.e) * 0.12; if (++this.n > 9 && this.e > 0.0212 && this.q > 0.6) { this.q = Math.max(0.6, this.q * 0.86); this.n = 0; this.e = 0.0167; ss.set(this.key, this.q.toFixed(3)); } }
};
function open() { if (!R.classList.contains('pt-shut')) return; R.classList.add('pt-open'); R.classList.remove('pt-shut'); setTimeout(() => R.classList.remove('pt-open'), 1150); }
A.leave = (href, label) => { if (REDUCED || !pt) { location.href = href; return; } ptL.textContent = label || ''; ss.set(KEY, label || '1'); R.classList.add('pt-close'); setTimeout(() => { location.href = href; }, 680); setTimeout(() => R.classList.remove('pt-close'), 4200); };
D.addEventListener('click', (e) => {
  const a = e.target.closest && e.target.closest('a[href]'); if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target === '_blank' || a.hasAttribute('download')) return;
  const h = a.getAttribute('href'); if (/^(#|mailto:|tel:|https?:|\/\/)/.test(h)) return;
  const u = new URL(a.href, location.href); if (u.pathname === location.pathname && u.hash) return;
  e.preventDefault(); if (R.classList.contains('menu-open')) setMenu(false); const rl = a.querySelector('.roll > span'); A.leave(a.href, a.dataset.t || (rl || a).textContent.trim().split('\n')[0].slice(0, 40));
});
addEventListener('pageshow', (e) => { if (e.persisted) { R.classList.remove('pt-close', 'pt-shut', 'pt-open'); } });

/* ---------- pictures that follow the pointer in the index ---------- */
$$('.idx').forEach((ul) => {
  if (!matchMedia('(hover: hover)').matches || SMALL) return;
  const peek = D.createElement('div'); peek.className = 'peek'; peek.setAttribute('aria-hidden', 'true'); const ims = $$('a[data-img]', ul).map((a) => { const i = new Image(); i.dataset.src = a.dataset.img; i.alt = ''; peek.appendChild(i); return i; }); D.body.appendChild(peek);
  let x = 0, y = 0, tx = 0, ty = 0, on = false, raf = 0;
  const loop = () => { x += (tx - x) * 0.14; y += (ty - y) * 0.14; peek.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0) rotate(' + clamp((tx - x) * 0.02, -5, 5).toFixed(2) + 'deg)'; if (on || Math.abs(tx - x) + Math.abs(ty - y) > 0.5) raf = requestAnimationFrame(loop); else raf = 0; };
  const go = () => { if (!raf) raf = requestAnimationFrame(loop); };
  ul.addEventListener('pointermove', (e) => { tx = Math.min(innerWidth - peek.offsetWidth - 20, e.clientX + 36); ty = clamp(e.clientY - peek.offsetHeight / 2, 80, innerHeight - peek.offsetHeight - 10); if (!on) { x = tx; y = ty; } go(); });
  $$('a[data-img]', ul).forEach((a, i) => a.addEventListener('pointerenter', () => { ims.forEach((m, j) => { if (Math.abs(i - j) < 2 && !m.src) m.src = m.dataset.src; m.classList.toggle('on', i === j); }); on = true; peek.classList.add('on'); go(); }));
  ul.addEventListener('pointerleave', () => { on = false; peek.classList.remove('on'); });
});

/* ---------- frame in frame, next page, method numbers ---------- */
$$('.frm').forEach((f) => { const t = $('.frm-txt', f); A.onScroll(f, (r, vh) => { const p = clamp(-r.top / Math.max(1, r.height - vh)), k = REDUCED ? 1 : ease(lin(p, 0.06, 0.62)); f.style.setProperty('--f', k.toFixed(4)); const e = $('.frm-end', f); if (e && k > 0.96) $$('[data-wait]', e).forEach(enter); }); });
$$('.next').forEach((n) => A.onScroll(n, (r, vh) => { const k = REDUCED ? 1 : ease(lin(vh - r.top, vh * 0.02, vh * 0.8)); n.style.setProperty('--s', k.toFixed(4)); if (k > 0.72) $$('[data-wait]', n).forEach(enter); }));
$$('.mst .big').forEach((b) => A.onScroll(b, (r, vh) => b.style.setProperty('--s', (REDUCED ? 1 : ease(lin(vh - r.top, vh * 0.2, vh * 0.75))).toFixed(4))));
$$('[data-par]').forEach((el) => { if (REDUCED) return; const k = parseFloat(el.dataset.par); A.onScroll(el.parentElement, (r, vh) => { el.style.translate = '0 ' + (((r.top + r.height / 2) / vh - 0.5) * k * 100).toFixed(2) + 'px'; }); });

/* ---------- galleries, comparisons, films ---------- */
$$('.proj').forEach((p) => {
  const g = $('.gallery', p); if (!g) return; const figs = $$('figure', g);
  const step = (d) => { const l = g.getBoundingClientRect().left, pad = parseFloat(getComputedStyle(g).paddingLeft); const i = figs.findIndex((f) => f.getBoundingClientRect().left - l - pad > -8); const n = figs[clamp((i < 0 ? figs.length - 1 : i) + d, 0, figs.length - 1)]; g.scrollTo({ left: n.offsetLeft - g.offsetLeft - pad, behavior: REDUCED ? 'auto' : 'smooth' }); };
  $$('[data-g]', p).forEach((b) => b.addEventListener('click', () => step(b.dataset.g === 'next' ? 1 : -1)));
  /* the arrows are there whenever a photo is waiting outside the frame */
  const c = $('.g-ctrl', p), fit = () => c && c.classList.toggle('off', g.scrollWidth <= g.clientWidth + 6); fit(); addEventListener('resize', fit, { passive: true }); addEventListener('load', fit);
  g.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { e.preventDefault(); step(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); } });
});
$$('.pair').forEach((p) => { const set = (e) => { const r = p.getBoundingClientRect(); p.style.setProperty('--x', clamp((e.clientX - r.left) / r.width * 100, 0, 100).toFixed(2) + '%'); }; p.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' || e.buttons) set(e); }); p.addEventListener('pointerdown', set); });
$$('.vid').forEach((v) => { const m = $('video', v), b = $('button', v); if (!b) return; b.addEventListener('click', () => { v.classList.add('on'); m.controls = true; $$('.vid video').forEach((o) => { if (o !== m) o.pause(); }); m.play().catch(() => {}); }); });

/* ---------- start ---------- */
const start = () => { R.classList.add('fx-ready'); prep(); stagger(); const go = () => { watch(); ask(); }; if (R.classList.contains('pt-shut')) { const f = D.fonts && D.fonts.ready ? Promise.race([D.fonts.ready, new Promise((r) => setTimeout(r, 900))]) : Promise.resolve(); let done = false; const show = () => { if (done) return; done = true; open(); setTimeout(go, 380); A.opened = performance.now(); (A.onOpen || []).forEach((fn) => fn()); }; f.then(() => { requestAnimationFrame(show); setTimeout(show, 180); /* a tab in the background gets no frames: the page opens anyway */ }); } else { go(); A.opened = performance.now(); (A.onOpen || []).forEach((fn) => fn()); } };
A.whenOpen = (fn) => { if (A.opened) fn(); else (A.onOpen = A.onOpen || []).push(fn); };
if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
/* a bookmark or a link to a section still lands in the right place once everything has its size */
addEventListener('load', () => { if (location.hash.length > 1) { const t = D.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) t.scrollIntoView({ behavior: 'auto' }); } ask(); });
})();
