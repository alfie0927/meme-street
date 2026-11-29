// "I tied $100,000 to a balloon": a hot-air balloon with a basket of cash; its height is the money (the real price line). The burner
// roars on the climbs, bills spill out of the basket on the falls, clouds and level signs ($200K...) slide past. A pure function of t.
// window.__R: see devhud.js (+ K: metres per 100% of the start, levels: [dollars])
const T3 = THREE, R = window.__R, W = 1080, H = 1920, Q = window.__Q || 2 / 3, F = 'Montserrat, sans-serif';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), hs = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const rn = new T3.WebGLRenderer({canvas: document.getElementById('gl'), antialias: Q >= 1, preserveDrawingBuffer: true}); rn.setSize(Math.round(W * Q), Math.round(H * Q), false); rn.setPixelRatio(1);
rn.shadowMap.enabled = true; T3.ColorManagement.legacyMode = false; rn.outputEncoding = T3.sRGBEncoding; rn.toneMapping = T3.ACESFilmicToneMapping; rn.toneMappingExposure = 1.05;
const scene = new T3.Scene(), cam = new T3.PerspectiveCamera(40, W / H, .1, 3000), ox = document.getElementById('c').getContext('2d');
const M = (col, o = {}) => new T3.MeshStandardMaterial(Object.assign({color: col, roughness: .7}, o));
const TX = [], tex = (w, h, fn, rep) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); TX.push(() => { fn(c.getContext('2d'), w, h); t.needsUpdate = true; });      // (redrawn once the font is in)
   t.encoding = T3.sRGBEncoding; if (rep) { t.wrapS = t.wrapT = T3.RepeatWrapping; t.repeat.set(rep, rep); } return t; };
const HUD = window.HUD, B = HUD.B, K = R.K || 26, alt = v => 2 + (v / B - 1) * K;

// the sky (a gradient dome that rides with the camera), sun, fog
const sky = new T3.Mesh(new T3.SphereGeometry(1500, 32, 16), new T3.MeshBasicMaterial({side: T3.BackSide, fog: false, map: tex(8, 512, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#1d4fd0'); g.addColorStop(.42, '#6fb0ff'); g.addColorStop(.58, '#ffe0b0'); g.addColorStop(1, '#ffc08a'); x.fillStyle = g; x.fillRect(0, 0, w, h); })})); scene.add(sky);
scene.fog = new T3.Fog('#cfe3ff', 120, 900);
scene.add(new T3.HemisphereLight('#dff0ff', '#7a9a5a', 1.0)); const sun = new T3.DirectionalLight('#fff0d0', 2.1); sun.position.set(-40, 80, 30); scene.add(sun);
// the ground: a patchwork of fields, a launch pad of grass, a few trees and barns near the start
const fields = tex(1024, 1024, (x, w) => { const C = ['#7cc45a', '#a7d36a', '#e3cf6a', '#5ea84a', '#c9b45a', '#8fcf6f']; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { x.fillStyle = C[Math.floor(hs(i * 8 + j) * C.length)]; x.fillRect(i * 128, j * 128, 128, 128); }
  x.strokeStyle = 'rgba(60,80,30,.5)'; x.lineWidth = 5; for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(i * 128, 0); x.lineTo(i * 128, w); x.stroke(); x.beginPath(); x.moveTo(0, i * 128); x.lineTo(w, i * 128); x.stroke(); } }, 40);
const ground = new T3.Mesh(new T3.PlaneGeometry(4000, 4000), new T3.MeshStandardMaterial({map: fields, roughness: .95})); ground.rotation.x = -Math.PI / 2; scene.add(ground);
for (let i = 0; i < 90; i++) { const x = (hs(i) - .5) * 160, z = -hs(i + 1) * 160 + 20; if (Math.abs(x) < 6 && z > -10) continue;
  if (i % 6) { const tr = new T3.Group(), c = new T3.Mesh(new T3.ConeGeometry(1.6, 4.5, 7), M(i % 3 ? '#2f7a45' : '#3d9152')); c.position.y = 3; tr.add(c, new T3.Mesh(new T3.CylinderGeometry(.25, .3, 1.6, 6), M('#6b4a2e'))); tr.position.set(x, .8, z); scene.add(tr); }
  else { const b = new T3.Group(), body = new T3.Mesh(new T3.BoxGeometry(5, 3.4, 4), M('#b8322e')); body.position.y = 1.7; const roof = new T3.Mesh(new T3.CylinderGeometry(2.3, 2.3, 4.2, 3), M('#e9e2d0')); roof.rotation.set(Math.PI / 2, 0, Math.PI / 2); roof.position.y = 4.2; b.add(body, roof); b.position.set(x, 0, z); scene.add(b); } }
// clouds at every height, both sides and behind, so the climb is felt
for (let i = 0; i < 70; i++) { const c = new T3.Group(), mat = new T3.MeshStandardMaterial({color: '#ffffff', roughness: 1, transparent: true, opacity: .93});
  for (let k = 0; k < 5; k++) { const b = new T3.Mesh(new T3.SphereGeometry(1.4 + hs(i * 5 + k) * 1.6, 14, 10), mat); b.position.set(k * 1.7 - 3.4, hs(i + k) * .9, hs(i * 3 + k) * 1.2); c.add(b); }
  const side = hs(i + 50) < .5 ? -1 : 1; c.position.set(side * (7 + hs(i + 2) * 16), 10 + hs(i + 3) * 95, -6 - hs(i + 9) * 40); c.scale.setScalar(.8 + hs(i + 7)); scene.add(c); }
// level signs: a floating banner on the left at each round sum
function banner(text, y) { const t = tex(512, 180, (x, w, h) => { x.fillStyle = '#ffd23f'; x.beginPath(); x.roundRect(6, 6, w - 12, h - 12, 40); x.fill(); x.lineWidth = 10; x.strokeStyle = '#000'; x.stroke(); x.fillStyle = '#111'; x.font = `900 110px ${F}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, w / 2, h / 2 + 6); });
  const m = new T3.Mesh(new T3.PlaneGeometry(3.8, 1.33), new T3.MeshBasicMaterial({map: t, transparent: true})); m.position.set(-5.6, y, -1); scene.add(m);
  const line = new T3.Mesh(new T3.BoxGeometry(26, .06, .06), new T3.MeshBasicMaterial({color: '#ffffff', transparent: true, opacity: .55})); line.position.set(2, y - 1.1, -1.5); scene.add(line); }
(R.levels || []).forEach(v => banner('$' + Math.round(v / 1000) + 'K', alt(v) + 4.5));

// the balloon: striped envelope (a lathe), burner and flame, ropes, a wicker basket full of cash
const bal = new T3.Group(); scene.add(bal);
const gores = tex(1024, 512, (x, w, h) => { const C = ['#ffd23f', '#ff4d5e', '#ffd23f', '#2bd47d']; for (let i = 0; i < 16; i++) { x.fillStyle = C[i % 4]; x.fillRect(i * w / 16, 0, w / 16 + 1, h); }
  x.fillStyle = 'rgba(255,255,255,.9)'; x.fillRect(0, h * .46, w, h * .1); x.fillStyle = '#111'; x.font = `900 46px ${F}`; x.textAlign = 'center'; x.textBaseline = 'middle'; for (let i = 0; i < 4; i++) x.fillText('$ $ $', (i + .5) * w / 4, h * .515); });
const prof = []; for (let i = 0; i <= 24; i++) { const a = i / 24, y = 2.7 + a * 7.6, r = a < .62 ? .55 + 2.75 * Math.sin(a / .62 * Math.PI / 2) : 3.3 * Math.sqrt(Math.max(0, 1 - Math.pow((a - .62) / .38, 2))); prof.push(new T3.Vector2(Math.max(.01, r), y)); }
const env = new T3.Mesh(new T3.LatheGeometry(prof, 48), new T3.MeshStandardMaterial({map: gores, roughness: .55, side: T3.DoubleSide})); bal.add(env);
const basket = new T3.Mesh(new T3.BoxGeometry(1.7, 1.1, 1.7), new T3.MeshStandardMaterial({roughness: .9, map: tex(256, 256, (x, w) => { x.fillStyle = '#9a6a35'; x.fillRect(0, 0, w, w); x.strokeStyle = '#6b4520'; x.lineWidth = 6; for (let i = 0; i < 16; i++) { x.beginPath(); x.moveTo(0, i * 16); x.lineTo(w, i * 16 + 8); x.stroke(); x.beginPath(); x.moveTo(i * 16, 0); x.lineTo(i * 16 + 6, w); x.stroke(); } }, 1)}));
basket.position.y = .55; bal.add(basket); const rim = new T3.Mesh(new T3.TorusGeometry(1.2, .09, 6, 4), M('#5a3a1a')); rim.rotation.set(Math.PI / 2, 0, Math.PI / 4); rim.position.y = 1.1; bal.add(rim);
for (let i = 0; i < 7; i++) { const b = new T3.Mesh(new T3.BoxGeometry(.62, .2, .3), M('#86b86a')); b.position.set((hs(i) - .5) * .9, 1.12 + (i % 3) * .14, (hs(i + 4) - .5) * .9); b.rotation.set((hs(i + 1) - .5) * .5, hs(i + 2) * 3, (hs(i + 3) - .5) * .5); bal.add(b);
  const band = new T3.Mesh(new T3.BoxGeometry(.14, .21, .31), M('#f2efe6')); band.position.copy(b.position); band.rotation.copy(b.rotation); bal.add(band); }
[[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => { const p0 = new T3.Vector3(a * .8, 1.1, b * .8), p1 = new T3.Vector3(a * .45, 2.75, b * .45), d = p1.clone().sub(p0);
  const r = new T3.Mesh(new T3.CylinderGeometry(.025, .025, d.length(), 4), M('#3a2a1a')); r.position.copy(p0).addScaledVector(d, .5); r.quaternion.setFromUnitVectors(new T3.Vector3(0, 1, 0), d.normalize()); bal.add(r); });
const burner = new T3.Mesh(new T3.CylinderGeometry(.22, .3, .35, 10), M('#555', {metalness: .8, roughness: .3})); burner.position.y = 2.35; bal.add(burner);
const flame = new T3.Mesh(new T3.ConeGeometry(.28, 1.2, 12), new T3.MeshBasicMaterial({color: '#ffb02e', transparent: true, opacity: .9})); flame.position.y = 3.05; bal.add(flame);
const glow = new T3.PointLight('#ff9a3a', 0, 9, 2); glow.position.y = 3.6; bal.add(glow);
// bills that spill out on the falls: bill j leaves when the cash count drops below j
const bill = new T3.MeshStandardMaterial({color: '#cfe0c0', roughness: .8, side: T3.DoubleSide}), bills = [];
const CN = 26, cnt = t => Math.round(HUD.val(t) / B * CN), outs = [];
{ let prev = cnt(0); for (let t = 0; t <= R.T; t += 1 / 30) { const c = cnt(t); if (c < prev) for (let j = prev - 1; j >= c; j--) for (let r = 0; r < 3; r++) outs.push([t + r * .07, outs.length]); prev = c; } }
outs.forEach(() => { const m = new T3.Mesh(new T3.PlaneGeometry(1.0, .45), bill); scene.add(m); bills.push(m); });

const altAt = t => alt(HUD.val(t));
// smooth curves (the raw daily line zigzags ~8 times a second: a balloon or camera that follows it shakes). A 120 Hz table, box-filtered
// three times (close to a Gaussian): the balloon over ~0.5 s, the camera over ~1.1 s. The counter and chart above stay exact.
const HZ = 120, NS = Math.ceil((R.T + 2) * HZ), raw = Float64Array.from({length: NS}, (_, i) => altAt(i / HZ - 1));
const blur = (a, r) => { let x = a; for (let pass = 0; pass < 3; pass++) { const o = new Float64Array(x.length); let acc = 0, w = 0;
  for (let i = -r; i < x.length; i++) { if (i + r < x.length) { acc += x[i + r]; w++; } if (i - r - 1 >= 0) { acc -= x[i - r - 1]; w--; } if (i >= 0) o[i] = acc / w; } x = o; } return x; };
const balS = blur(raw, Math.round(.16 * HZ)), camS = blur(raw, Math.round(.26 * HZ));
const at = (a, t) => { const x = (t + 1) * HZ, i = Math.max(0, Math.min(NS - 2, Math.floor(x))), f = Math.max(0, Math.min(1, x - i)); return a[i] + (a[i + 1] - a[i]) * f; };
const smooth = t => at(camS, t);
function frame(t) {
  const y = at(balS, t), vy = (at(balS, t + .1) - at(balS, t - .1)) / .2; bal.position.set(Math.sin(t * .4) * .25, y, 0); bal.rotation.y = t * .35; bal.rotation.z = Math.sin(t * .9) * .03;
  const heat = cl(vy / 6); flame.scale.set(1 + heat * .4, .3 + heat * 1.6 + Math.sin(t * 37) * .08 * heat, 1 + heat * .4); flame.visible = heat > .02; glow.intensity = 4 * heat;
  outs.forEach(([et, i]) => { const m = bills[i], d = t - et; if (d < 0 || d > 3) { m.visible = false; return; } m.visible = true; const y0 = at(balS, et) + 1.1;
    m.position.set(Math.sin(i * 1.7) * .5 + Math.sin(d * 2.4 + i) * (.6 + d * .9), y0 + 1.2 * d - 3.4 * d * d * .5 - d * .6, Math.cos(i * 2.1) * .5 + Math.cos(d * 2 + i) * .5 * d); m.rotation.set(d * 5 + i, d * 3.3 + i * .7, d * 2); });
  const cy = smooth(t) + 5.4, a = Math.sin(t * .22) * .18;
  cam.position.set(Math.sin(a) * 37, cy + 1.6 + Math.max(0, 1.4 - t) * 2.2, Math.cos(a) * 37 - Math.max(0, 1.4 - t) * 6); cam.lookAt(0, cy + .9, 0); sky.position.copy(cam.position);      // (frame 0: a small push in from wider, already moving)
  rn.render(scene, cam); ox.clearRect(0, 0, W, H); HUD.draw(ox, t);
}
function cover() { frame((R.cover || {}).t || R.T / 2); HUD.cover(ox); }
window.render = t => window.__coverOn ? cover() : frame(t);
window.overlaps = () => [];
window.ready = document.fonts.load(`900 40px ${F}`).then(() => document.fonts.load(`800 40px ${F}`)).then(() => { TX.forEach(f => f()); frame(0); return true; });
