// The lab kit: what every lab reel's page is given (src/studio/lab.py copies it beside the page; KIT.md is its manual).
// It does three jobs: (1) small tools so a page need not rewrite them (smoothing, the price line in time, outlined text, captions,
// a three.js stage); (2) the list of sounds the page asks for; (3) the SMOOTHNESS PROBE: it watches where every 3D object, every
// drawn shape, every word and every HTML element is on each frame, with no help from the page, and reports anything that
// reverses direction or stutters many times a second (the owner, 2026-11-29: "the animation is so jerky... it shouldn't be like that").
window.KIT = (() => {
  const R = window.__R || {}, W = 1080, H = 1920, Q = window.__Q || 1, T = R.T || 30;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const ease = { out: x => 1 - Math.pow(1 - cl(x), 3), in: x => Math.pow(cl(x), 3), io: x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; },
    back: x => { x = cl(x); const k = 1.7; return 1 + (k + 1) * Math.pow(x - 1, 3) + k * Math.pow(x - 1, 2); },
    spring: x => { x = cl(x); return 1 - Math.exp(-6 * x) * Math.cos(9 * x); } };      // (one soft overshoot, settles: never a shake)
  const tween = (t, t0, d, f = ease.out) => f((t - t0) / d);

  // ---- smoothing: a function of time made to GLIDE (a 120 Hz table, box-filtered three times: close to a Gaussian over `secs`)
  function smooth(fn, secs = .5, len = T) {
    const HZ = 120, n = Math.ceil((len + 2) * HZ), r = Math.max(1, Math.round(secs / 3 * HZ)); let x = Float64Array.from({length: n}, (_, i) => fn(i / HZ - 1));
    for (let pass = 0; pass < 3; pass++) { const o = new Float64Array(n); let acc = 0, w = 0;
      for (let i = -r; i < n; i++) { if (i + r < n) { acc += x[i + r]; w++; } if (i - r - 1 >= 0) { acc -= x[i - r - 1]; w--; } if (i >= 0) o[i] = acc / w; } x = o; }
    return t => { const p = (t + 1) * HZ, i = Math.max(0, Math.min(n - 2, Math.floor(p))), f = cl(p - i); return x[i] + (x[i + 1] - x[i]) * f; };
  }
  // ---- a real price line played between t0 and t1: exact values for DIGITS and thin chart lines, glide values for anything that MOVES
  function series(P, t0, t1, base = 100000) {
    const n = P.length - 1, k = t => cl((t - t0) / (t1 - t0)) * n, at = i => base * P[Math.max(0, Math.min(n, i))] / P[0];
    const price = t => { const x = k(t), i = Math.floor(x), f = x - i; return P[i] + (P[Math.min(n, i + 1)] - P[i]) * f; }, exact = t => base * price(t) / P[0];
    const hi = P.indexOf(Math.max(...P)), lo = P.indexOf(Math.min(...P));
    return {n, k, at, price, exact, glide: smooth(exact, .5), slow: smooth(exact, 1.1), hi, lo, tOf: i => t0 + i / n * (t1 - t0), peak: at(hi), low: at(lo), end: at(n), t0, t1,
            first: v => { for (let i = 0; i <= n; i++) if (v >= base ? at(i) >= v : at(i) <= v) return i; return -1; }};      // (the first day the money was at or past v: above the start counts up, below it counts down)
  }
  const money = v => (v < 0 ? '-$' : '$') + Math.round(Math.abs(v)).toLocaleString('en-US'), pct = (v, sign = true) => (sign && v > 0 ? '+' : '') + Math.round(v) + '%';

  // ---- pages
  function canvas(id = 'c') { let c = document.getElementById(id); if (!c) { c = document.createElement('canvas'); c.id = id; c.width = W; c.height = H; c.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px'; document.body.appendChild(c); } return c.getContext('2d'); }
  function three(o = {}) {      // a WebGL layer under the 2D layer, sized by the filming quality (__Q)
    const T3 = window.THREE, el = document.createElement('canvas'); el.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px'; document.body.insertBefore(el, document.body.firstChild);
    const renderer = new T3.WebGLRenderer({canvas: el, antialias: Q >= 1, preserveDrawingBuffer: true, alpha: !!o.alpha}); renderer.setSize(Math.round(W * Q), Math.round(H * Q), false); renderer.setPixelRatio(1);
    renderer.shadowMap.enabled = o.shadows !== false; renderer.shadowMap.type = T3.PCFSoftShadowMap; T3.ColorManagement.legacyMode = false; renderer.outputEncoding = T3.sRGBEncoding; renderer.toneMapping = T3.ACESFilmicToneMapping;
    const scene = new T3.Scene(); if (o.bg) scene.background = new T3.Color(o.bg); const camera = new T3.PerspectiveCamera(o.fov || 40, W / H, o.near || .1, o.far || 2000);
    return {renderer, scene, camera, draw: () => renderer.render(scene, camera)};
  }
  function texture(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; redraw.push(() => { fn(c.getContext('2d'), w, h); t.needsUpdate = true; }); fn(c.getContext('2d'), w, h); return t; }
  const redraw = [];      // (textures with words are drawn again once the fonts are in)
  const fonts = (...names) => Promise.all(names.map(f => document.fonts.load(`700 40px "${f}"`).then(() => document.fonts.load(`400 40px "${f}"`)))).then(() => { redraw.forEach(f => f()); return true; });

  // ---- words on a 2D canvas: bold, outlined, never wider than `max`
  function text(ctx, s, x, y, size, fill = '#fff', o = {}) {
    const font = z => `${o.weight || 900} ${z}px ${o.font || 'Montserrat, sans-serif'}`; ctx.save(); ctx.font = font(size); const w = ctx.measureText(s).width, max = o.max || 980; if (w > max) size *= max / w;
    ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.scale != null) ctx.scale(o.scale, o.scale); ctx.globalAlpha *= o.alpha == null ? 1 : o.alpha;
    ctx.font = font(size); ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    if (o.stroke !== false) { ctx.lineWidth = size * (o.thick || .19); ctx.strokeStyle = o.stroke || '#000'; ctx.strokeText(s, 0, 0); } ctx.fillStyle = fill; ctx.fillText(s, 0, 0); ctx.restore(); return size;
  }
  // ---- a narrated reel's captions (R.caps: the voice's own word times): the words of now, each lighting up as it is said
  function words(t) { const c = (R.caps || []).find(c => t >= c.t0 && t < c.t1); return c ? c.words.map(w => ({text: w.text, said: t >= w.t0 - .06, hot: w.hot})) : []; }
  function captions(ctx, t, o = {}) {
    const ws = words(t); if (!ws.length) return; const size = o.size || 74, font = `900 ${size}px ${o.font || 'Montserrat, sans-serif'}`; ctx.save(); ctx.font = font; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    const gap = size * .28, wd = ws.map(w => ctx.measureText(w.text).width), total = wd.reduce((a, b) => a + b, 0) + gap * (ws.length - 1), k = Math.min(1, 940 / total); ctx.translate(540, o.y || 1400); ctx.scale(k, k); let x = -total / 2;
    ws.forEach((w, i) => { ctx.textAlign = 'left'; ctx.lineWidth = size * .2; ctx.strokeStyle = o.stroke || '#000'; ctx.strokeText(w.text, x, 0); ctx.fillStyle = !w.said ? (o.dim || 'rgba(255,255,255,.45)') : w.hot ? (o.hot || '#ffd23f') : (o.color || '#fff'); ctx.fillText(w.text, x, 0); x += wd[i] + gap; }); ctx.restore();
  }
  // ---- the captions (the owner's guide, 2026-12-11, section 7): one small sentence-case line near the top (y about 0.17 of the
  // height, ~44 px) on an opaque black band over a black matte (top 394 px, fading out by 518); words appear AS THEY ARE SPOKEN: already said grey, the newest white, the keyword
  // on a pale-blue pill. The band is sized for the whole group from its first word, so nothing jumps.
  function msCaptions(ctx, t, o = {}) {
    if (o.matte !== false) { const g = ctx.createLinearGradient(0, 0, 0, 518); g.addColorStop(0, '#000'); g.addColorStop(394 / 518, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)');      // (the playbook 4.6: an opaque
      ctx.save(); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 518); ctx.restore(); }                                                                                      //  matte to y 0.205, clear by 0.27)
    const ws = words(t); if (!ws.length) return; const size = o.size || 44, F = `600 ${size}px Montserrat, sans-serif`, gap = size * .32, Y = o.y || 326, pad = size * .45, MAXW = 960, LH = size * 1.3;
    ctx.save(); ctx.font = F; ctx.textBaseline = 'middle'; const pw = size * .36, wd = ws.map(w => ctx.measureText(w.text).width + (w.hot ? pw * 2 : 0));
    const span = (i, j) => wd.slice(i, j).reduce((a, b) => a + b, 0) + gap * Math.max(0, j - i - 1);
    // a group too wide for one line breaks into two lines of near-equal width at the same size (2026-12-11: shrinking it made half-size captions the checker refused)
    let cut = ws.length; if (span(0, ws.length) > MAXW - pad * 2 && ws.length > 1) { let best = 1e9; for (let i = 1; i < ws.length; i++) { const d = Math.max(span(0, i), span(i, ws.length)); if (d < best) { best = d; cut = i; } } }
    const lines = cut < ws.length ? [[0, cut], [cut, ws.length]] : [[0, ws.length]], tot = Math.max(...lines.map(([i, j]) => span(i, j))), hh = (lines.length - 1) * LH;
    const k = Math.min(1, (MAXW - pad * 2) / tot);
    const cap = (R.caps || []).find(c => t >= c.t0 && t < c.t1), age = cap ? t - cap.t0 : 1, a = ease.out(cl(age / .18));
    ctx.translate(540, Y - hh / 2 * k); ctx.scale(k, k); ctx.globalAlpha = a;
    const top = -size * .5 - pad * .8, bot = hh + size * .5 + pad * .8;
    ctx.fillStyle = '#000'; ctx.beginPath(); ctx.roundRect(-tot / 2 - pad, top, tot + pad * 2, bot - top, size * .3); ctx.fill();
    if (PR.on && a > .3) { const m = ctx.getTransform(), sx = W / ctx.canvas.width, sy = H / ctx.canvas.height, X = x => (m.a * x + m.e) * sx, Yd = y => (m.d * y + m.f) * sy;   // (the band is its own box: other words under it are a clash, 2026-12-11: titles hid behind it)
      PR.boxes.push(['caption band', X(-tot / 2 - pad), Yd(top), X(tot / 2 + pad), Yd(bot)]); }
    PR.cap = true; let last = -1; ws.forEach((w, i) => { if (w.said) last = i; });
    lines.forEach(([i0, i1], li) => { let x = -span(i0, i1) / 2; const y = li * LH + size * .03;
      for (let i = i0; i < i1; i++) { const w = ws[i];
        if (w.said) {
          if (w.hot) { ctx.fillStyle = o.pill || '#bfe2ff'; ctx.beginPath(); ctx.roundRect(x, y - size * .65, wd[i], size * 1.24, size * .5); ctx.fill(); ctx.fillStyle = '#0b1622'; ctx.textAlign = 'center'; ctx.fillText(w.text, x + wd[i] / 2, y); }
          else { ctx.fillStyle = i === last ? '#fff' : '#8c8c8c'; ctx.textAlign = 'left'; ctx.fillText(w.text, x, y); } }
        x += wd[i] + gap; } });
    PR.cap = false; ctx.restore();
  }
  // ---- what is HEARD: the page names each sound once, at set-up, at the second its picture happens
  const heard = []; const sound = (t, kind, gain) => { heard.push(gain == null ? [+(+t).toFixed(2), kind] : [+(+t).toFixed(2), kind, gain]); };
  window.__events = () => heard.slice().sort((a, b) => a[0] - b[0]);
  window.overlaps = window.overlaps || (() => []);

  // ---- the smoothness probe
  const PR = {on: false, f: null, boxes: []};
  const note = (key, x, y) => { if (isFinite(x) && isFinite(y)) PR.f.push([key, x, y]); };      // (what it is, where it is; WHICH one it is is settled in smoothness())
  if (window.THREE && THREE.WebGLRenderer) { const Real = THREE.WebGLRenderer, v = new THREE.Vector3();
    THREE.WebGLRenderer = function (p) { const r = new Real(p), draw = r.render;
      r.render = function (scene, cam) { if (!PR.on) return draw.apply(r, arguments);      // (probing: no picture is drawn, only where things are)
        scene.updateMatrixWorld(); if (cam.parent === null) cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
        scene.traverseVisible(o => { if (!(o.isMesh || o.isSprite || o.isLine || o.isPoints)) return; v.setFromMatrixPosition(o.matrixWorld).project(cam); if (Math.abs(v.z) > 1 || Math.abs(v.x) > 1.3 || Math.abs(v.y) > 1.3) return;
          note('3D ' + (o.name || (o.geometry && o.geometry.type) || 'object') + ' ' + o.id, (v.x + 1) / 2 * W, (1 - v.y) / 2 * H); }); };
      return r; }; }
  { const C = CanvasRenderingContext2D.prototype, dev = (c, x, y) => { const m = c.getTransform(); return [(m.a * x + m.c * y + m.e) * W / c.canvas.width, (m.b * x + m.d * y + m.f) * H / c.canvas.height]; };
    const live = c => PR.on && c.canvas.isConnected, grow = (c, x, y) => { const b = c.__b; if (!b) return; const p = dev(c, x, y); b[0] = Math.min(b[0], p[0]); b[1] = Math.min(b[1], p[1]); b[2] = Math.max(b[2], p[0]); b[3] = Math.max(b[3], p[1]); };
    const wrap = (name, f) => { const o = C[name]; if (o) C[name] = function () { if (live(this)) f(this, arguments); return o.apply(this, arguments); }; };
    wrap('fillText', (c, a) => { const p = dev(c, a[1], a[2]); note('words "' + String(a[0]).replace(/[\d.,$%+\-]/g, '').trim().slice(0, 22) + '"', ...p);
      const m = c.getTransform(), k = Math.hypot(m.a, m.b) * W / c.canvas.width, w = c.measureText(String(a[0])).width * k, h = (parseFloat((c.font.match(/(\d+(?:\.\d+)?)px/) || [0, 30])[1]) || 30) * k,
        al = c.globalAlpha, x0 = c.textAlign === 'center' ? p[0] - w / 2 : c.textAlign === 'right' || c.textAlign === 'end' ? p[0] - w : p[0];
      if (!PR.cap && al > .3 && w > 8 && String(a[0]).trim()) PR.boxes.push([String(a[0]).trim(), x0, p[1] - h / 2, x0 + w, p[1] + h / 2]); });
    wrap('drawImage', (c, a) => { const s = a[0], x = a.length > 5 ? a[5] : a[1], y = a.length > 5 ? a[6] : a[2]; note('image ' + (s.id || (s.src || '').slice(-18) || s.width + 'x' + s.height), ...dev(c, x, y)); });
    wrap('beginPath', c => { c.__b = [1e9, 1e9, -1e9, -1e9]; });
    for (const n of ['moveTo', 'lineTo']) wrap(n, (c, a) => grow(c, a[0], a[1]));
    wrap('bezierCurveTo', (c, a) => grow(c, a[4], a[5])); wrap('quadraticCurveTo', (c, a) => grow(c, a[2], a[3]));
    wrap('arc', (c, a) => { grow(c, a[0] - a[2], a[1] - a[2]); grow(c, a[0] + a[2], a[1] + a[2]); }); wrap('ellipse', (c, a) => { const r = Math.max(a[2], a[3]); grow(c, a[0] - r, a[1] - r); grow(c, a[0] + r, a[1] + r); });
    for (const n of ['rect', 'roundRect']) wrap(n, (c, a) => { grow(c, a[0], a[1]); grow(c, a[0] + a[2], a[1] + a[3]); });
    const shape = (c, style) => { const b = c.__b; if (!b || b[2] < b[0]) return; const w = b[2] - b[0], h = b[3] - b[1]; if (Math.max(w, h) < 60 || Math.min(w, h) > 1800) return;      // (small bits and full-frame washes are not judged; a shape is known by its colour and size)
      note('shape ' + (typeof style === 'string' ? style : 'gradient'), (b[0] + b[2]) / 2, (b[1] + b[3]) / 2); };
    wrap('fill', c => shape(c, c.fillStyle)); wrap('stroke', c => shape(c, c.strokeStyle));
    wrap('fillRect', (c, a) => { const p = dev(c, a[0], a[1]), q = dev(c, a[0] + a[2], a[1] + a[3]); c.__b = [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; shape(c, c.fillStyle); c.__b = null; }); }
  function dom() { let i = 0; for (const e of document.body.querySelectorAll('*')) { i++; if (e.tagName === 'CANVAS' || e.tagName === 'SCRIPT' || e.tagName === 'STYLE') continue; const r = e.getBoundingClientRect(); if (r.width < 40 || r.height < 16 || r.width >= W && r.height >= H) continue;
      if (getComputedStyle(e).opacity === '0' || getComputedStyle(e).visibility === 'hidden') continue; note('element ' + (e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.className && e.className.baseVal == null ? '.' + String(e.className).split(' ')[0] : '')) + ' ' + i, r.left + r.width / 2, r.top + r.height / 2); } }
  // Walk the whole reel at `fps` and judge every track. Jerky: on one axis a thing REVERSES direction `REV` times or more inside a
  // second, each time moving MINV px a frame or more before and after; or it STUTTERS (stands still between moves, again and again).
  async function smoothness(len = T, fps = 30) {
    const MINV = 1.2, REV = 4, n = Math.round(len * fps), tracks = new Map(); PR.on = true;
    // Things of one kind (the same word, the same colour of shape) are told apart by FOLLOWING them: each is matched to the nearest
    // one of its kind in the frame before, within NEAR px; one that finds no match starts a new track.
    const NEAR = 140; let prev = new Map(), ids = 0;
    const over = [], count = new Float64Array(n);
    try { for (let i = 0; i < n; i++) { PR.f = []; PR.boxes = []; await window.render(i / fps); dom(); count[i] = PR.f.length;
        const B = PR.boxes; for (let p = 0; p < B.length; p++) for (let q = p + 1; q < B.length; q++) { const a = B[p], b = B[q]; if (a[0] === b[0]) continue;
          const ix = Math.min(a[3], b[3]) - Math.max(a[1], b[1]), iy = Math.min(a[4], b[4]) - Math.max(a[2], b[2]); if (ix <= 0 || iy <= 0) continue;
          const sm = Math.min((a[3] - a[1]) * (a[4] - a[2]), (b[3] - b[1]) * (b[4] - b[2])); const band = a[0] === 'caption band' || b[0] === 'caption band';
          if (band ? iy > .15 * Math.min(a[4] - a[2], b[4] - b[2]) && ix > 8 : ix * iy > .3 * sm) over.push([i, a[0].slice(0, 24), b[0].slice(0, 24)]); } const now = new Map(), byKey = new Map();
        for (const [key, x, y] of PR.f) { let a = byKey.get(key); if (!a) byKey.set(key, a = []); a.push([x, y]); }
        for (const [key, pts] of byKey) { const old = prev.get(key) || [], pairs = [], cur = pts.map(p => ({x: p[0], y: p[1], id: null}));
          cur.forEach((c, ci) => old.forEach((o, oi) => { const d = Math.hypot(c.x - o.x, c.y - o.y); if (d < NEAR) pairs.push([d, ci, oi]); })); pairs.sort((p, q) => p[0] - q[0]); const used = new Set();
          for (const [, ci, oi] of pairs) if (cur[ci].id == null && !used.has(oi)) { cur[ci].id = old[oi].id; used.add(oi); }
          for (const c of cur) { if (c.id == null) { c.id = key + ' (' + (++ids) + ')'; tracks.set(c.id, []); } tracks.get(c.id).push([i, c.x, c.y]); } now.set(key, cur); }
        prev = now; } } finally { PR.on = false; }
    const bad = [];
    for (const [id, a] of tracks) { if (a.length < 10) continue; let worst = null;
      for (const ax of [1, 2]) { const rev = [], halt = []; let pv = 0, still = 0;
        for (let j = 1; j < a.length; j++) { if (a[j][0] !== a[j - 1][0] + 1) { pv = 0; still = 0; continue; } const v = a[j][ax] - a[j - 1][ax];
          if (Math.abs(v) < .05) { still++; continue; } if (Math.abs(v) < MINV) { still = 0; continue; }
          if (pv && Math.sign(v) !== Math.sign(pv)) rev.push(a[j][0]); else if (pv && still >= 1 && still <= 4) halt.push(a[j][0]); pv = v; still = 0; }
        for (const [kind, ev, need] of [['reverses direction', rev, REV], ['stops and starts', halt, 5]]) for (let s = 0; s + need - 1 < ev.length; s++) { let e = s; while (e + 1 < ev.length && ev[e + 1] - ev[s] < fps) e++;
          if (e - s + 1 >= need && (!worst || e - s + 1 > worst.times)) worst = {what: id, how: kind, times: e - s + 1, axis: ax === 1 ? 'left-right' : 'up-down', t0: +(ev[s] / fps).toFixed(1), t1: +(ev[e] / fps).toFixed(1)}; } }
      if (worst) { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of a) if (q[0] >= worst.t0 * fps && q[0] <= worst.t1 * fps) { x0 = Math.min(x0, q[1]); x1 = Math.max(x1, q[1]); y0 = Math.min(y0, q[2]); y1 = Math.max(y1, q[2]); }
        if (Math.max(x1 - x0, y1 - y0) < 26 && /^shape /.test(id)) worst = null; }      // (a small drawn shape that flickers in place, a talking mouth's outline changing shape: not a thing travelling to and fro)
      if (worst) { const q = a.find(q => q[0] >= worst.t0 * fps) || a[0]; worst.what = id.replace(/ \(\d+\)$/, ''); worst.x = Math.round(q[1]); worst.y = Math.round(q[2]); bad.push(worst); } }
    bad.sort((p, q) => q.times - p.times); let fast = 0, at = 0;      // (and the moment things move fastest: the checker looks at consecutive frames there)
    const speed = new Float64Array(n); for (const a of tracks.values()) for (let j = 1; j < a.length; j++) if (a[j][0] === a[j - 1][0] + 1) speed[a[j][0]] += Math.min(80, Math.hypot(a[j][1] - a[j - 1][1], a[j][2] - a[j - 1][2]));
    for (let i = 0; i + 12 < n; i++) { let s = 0; for (let j = 0; j < 12; j++) s += speed[i + j]; if (s > fast) { fast = s; at = i; } }
    // words over words: runs of frames where two different texts overlap (3 frames or more: a cross-fade of one frame is let pass)
    const clash = []; { let run = null; for (const [i, a, b] of over) { if (run && run.a === a && run.b === b && i <= run.i1 + 1) run.i1 = i; else { if (run) clash.push(run); run = {a, b, i0: i, i1: i}; } } if (run) clash.push(run); }
    const words = clash.filter(r => r.i1 - r.i0 >= 2).map(r => ({t0: +(r.i0 / fps).toFixed(2), t1: +(r.i1 / fps).toFixed(2), a: r.a, b: r.b})).slice(0, 6);
    // the stage empties: what is drawn falls under a third of the reel's usual for 0.2 s or more (a cut to an empty set, a scene built up from nothing)
    const srt = Array.from(count).sort((p, q) => p - q), usual = srt[Math.floor(n / 2)] || 0, empty = [];
    { let s0 = -1; for (let i = Math.round(fps * .5); i <= n; i++) { const lo = i < n && count[i] < usual / 3; if (lo && s0 < 0) s0 = i; if (!lo && s0 >= 0) { if (i - s0 >= fps * .2 && i < n - fps * 1.2) empty.push({t0: +(s0 / fps).toFixed(2), t1: +(i / fps).toFixed(2)}); s0 = -1; } } }
    return {tracks: tracks.size, jerky: bad.slice(0, 8), fastest: +(at / fps).toFixed(2), words, empty: empty.slice(0, 6)};
  }
  return {R, W, H, Q, T, data: R.data || {}, cl, lerp, hash, ease, tween, smooth, series, money, pct, canvas, three, texture, fonts, text, words, captions, msCaptions, sound, smoothness,
          cover: () => !!window.__coverOn, SAFE: {top: 250, bottom: 1480, left: 60, right: 1020}};
})();
