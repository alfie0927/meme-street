// "I froze $100,000 in ice": a block of ice with a cash stack frozen inside, on a steel tray under a heat lamp. The block's size is
// the money (the real price line): it melts on the falls (drips run down its face, the puddle spreads, the lamp glows hotter) and
// grows back with frost on the rises. A pure function of t. window.__R: see devhud.js
const T3 = THREE, R = window.__R, W = 1080, H = 1920, Q = window.__Q || 2 / 3, F = 'Montserrat, sans-serif';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), hs = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }, ease = x => 1 - Math.pow(1 - cl(x), 3);
const rn = new T3.WebGLRenderer({canvas: document.getElementById('gl'), antialias: Q >= 1, preserveDrawingBuffer: true}); rn.setSize(Math.round(W * Q), Math.round(H * Q), false); rn.setPixelRatio(1);
rn.shadowMap.enabled = true; rn.shadowMap.type = T3.PCFSoftShadowMap; T3.ColorManagement.legacyMode = false; rn.outputEncoding = T3.sRGBEncoding; rn.toneMapping = T3.ACESFilmicToneMapping;
const scene = new T3.Scene(), cam = new T3.PerspectiveCamera(36, W / H, .05, 200), ox = document.getElementById('c').getContext('2d');
scene.background = new T3.Color('#0d1622');
const M = (col, o = {}) => new T3.MeshStandardMaterial(Object.assign({color: col, roughness: .7}, o));
const TX = [], tex = (w, h, fn, rep) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); t.encoding = T3.sRGBEncoding;
  TX.push(() => { fn(c.getContext('2d'), w, h); t.needsUpdate = true; }); if (rep) { t.wrapS = t.wrapT = T3.RepeatWrapping; t.repeat.set(rep, rep); } return t; };
const HUD = window.HUD, B = HUD.B, val = t => HUD.val(t);

// the room: a checker-tiled kitchen floor far below, a white marble counter, a teal tiled wall
const counter = new T3.Mesh(new T3.BoxGeometry(14, .6, 8), new T3.MeshStandardMaterial({roughness: .25, map: tex(512, 512, (x, w) => { x.fillStyle = '#eef0f2'; x.fillRect(0, 0, w, w);
  for (let i = 0; i < 26; i++) { x.strokeStyle = `rgba(120,130,145,${.15 + hs(i) * .25})`; x.lineWidth = 1 + hs(i + 1) * 2; x.beginPath(); x.moveTo(hs(i + 2) * w, 0); x.bezierCurveTo(hs(i + 3) * w, w * .3, hs(i + 4) * w, w * .7, hs(i + 5) * w, w); x.stroke(); } }, 2)}));
counter.position.y = -.3; counter.receiveShadow = true; scene.add(counter);
const wall = new T3.Mesh(new T3.PlaneGeometry(30, 20), new T3.MeshStandardMaterial({roughness: .4, map: tex(512, 512, (x, w) => { x.fillStyle = '#1f8a8a'; x.fillRect(0, 0, w, w); x.strokeStyle = '#d9f2ee'; x.lineWidth = 6;
  for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, w); x.stroke(); x.beginPath(); x.moveTo(0, i * 64); x.lineTo(w, i * 64); x.stroke(); } }, 6)})); wall.position.set(0, 6, -4); scene.add(wall);
scene.add(new T3.HemisphereLight('#cfe8ff', '#1a2030', .55));
const key = new T3.DirectionalLight('#ffffff', 1.1); key.position.set(-5, 8, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); scene.add(key);
// the heat lamp: a red dome on a cord, its bulb and its light
const lamp = new T3.Group(); scene.add(lamp);
const shade = new T3.Mesh(new T3.SphereGeometry(1.3, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), M('#c8242f', {metalness: .5, roughness: .35, side: T3.DoubleSide})); lamp.add(shade);
const bulb = new T3.Mesh(new T3.SphereGeometry(.5, 20, 12), new T3.MeshBasicMaterial({color: '#ff8a3a'})); bulb.position.y = .05; lamp.add(bulb);
const cord = new T3.Mesh(new T3.CylinderGeometry(.05, .05, 8), M('#111')); cord.position.y = 5.2; lamp.add(cord);
const heat = new T3.PointLight('#ff6a2a', 0, 14, 1.6); heat.position.y = -.4; lamp.add(heat);
// the tray, the puddle, the ice block and the cash frozen inside it
const tray = new T3.Mesh(new T3.CylinderGeometry(2.4, 2.25, .14, 48), M('#b9c2cc', {metalness: .85, roughness: .25})); tray.position.y = .07; tray.receiveShadow = true; scene.add(tray);
const puddle = new T3.Mesh(new T3.CircleGeometry(1, 48), new T3.MeshStandardMaterial({color: '#8fd3ff', roughness: .05, metalness: .3, transparent: true, opacity: .7})); puddle.rotation.x = -Math.PI / 2; puddle.position.y = .15; scene.add(puddle);
const BW = 2.6, BH = 3.4;
const frost = tex(256, 256, (x, w) => { x.fillStyle = '#d8f1ff'; x.fillRect(0, 0, w, w); for (let i = 0; i < 140; i++) { x.fillStyle = `rgba(255,255,255,${hs(i) * .7})`; x.beginPath(); x.arc(hs(i + 1) * w, hs(i + 2) * w, 1 + hs(i + 3) * 9, 0, 7); x.fill(); }
  x.strokeStyle = 'rgba(255,255,255,.6)'; x.lineWidth = 2; for (let i = 0; i < 12; i++) { x.beginPath(); x.moveTo(hs(i + 7) * w, hs(i + 8) * w); x.lineTo(hs(i + 9) * w, hs(i + 10) * w); x.stroke(); } });
const ice = new T3.Mesh(new T3.BoxGeometry(BW, BH, BW, 1, 1, 1), new T3.MeshStandardMaterial({map: frost, color: '#a8dcff', transparent: true, opacity: .74, roughness: .1, metalness: .1, emissive: '#3a8fd0', emissiveIntensity: .22, depthWrite: false}));
const edges = new T3.LineSegments(new T3.EdgesGeometry(new T3.BoxGeometry(BW, BH, BW)), new T3.LineBasicMaterial({color: '#ffffff', transparent: true, opacity: .75})); ice.add(edges);
scene.add(ice);
const billT = tex(512, 220, (x, w, h) => { x.fillStyle = '#b5dc9c'; x.fillRect(0, 0, w, h); x.strokeStyle = '#4c6b45'; x.lineWidth = 10; x.strokeRect(10, 10, w - 20, h - 20); x.fillStyle = '#4c6b45'; x.font = `900 120px ${F}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('$100', w / 2, h / 2 + 6); });
const cash = new T3.Group(); scene.add(cash);
for (let i = 0; i < 14; i++) { const b = new T3.Mesh(new T3.BoxGeometry(1.5, .1, .68), [M('#8fbf78'), M('#8fbf78'), new T3.MeshStandardMaterial({map: billT, roughness: .8}), M('#8fbf78'), M('#8fbf78'), M('#8fbf78')]);
  b.position.set((hs(i) - .5) * .12, .12 + i * .11, (hs(i + 4) - .5) * .1); b.rotation.y = (hs(i + 2) - .5) * .25; cash.add(b); }
const band = new T3.Mesh(new T3.BoxGeometry(.3, 1.6, .7), M('#e8d08a')); band.position.y = .85; cash.add(band);
// drips: each runs down the front face then drops, only while the money is falling
const dripM = new T3.MeshStandardMaterial({color: '#bfe9ff', roughness: .05, transparent: true, opacity: .85}), drips = [];
for (let i = 0; i < 26; i++) { const d = new T3.Mesh(new T3.SphereGeometry(.07, 10, 8), dripM); d.scale.set(1, 1.8, 1); scene.add(d); drips.push(d); }

const size = v => { const r = v / B; return {y: Math.pow(r, 2.2), xz: Math.pow(r, 1.1)}; };      // (the fall is shown big: a 27% fall leaves half the block, the counter keeps the true dollars)
function frame(t) {
  const v = val(t), s = size(v), dv = (val(t + .1) - val(t - .1)) / .2 / B, melt = cl(-dv * 6), grow = cl(dv * 6);
  ice.scale.set(s.xz, s.y, s.xz); ice.position.y = .14 + BH * s.y / 2; ice.material.opacity = .72 + .15 * grow; ice.material.emissiveIntensity = .22 + .4 * grow;
  cash.scale.setScalar(Math.min(s.xz, s.y * 1.45) * 1.0); cash.position.y = .3;
  const lost = cl(1 - v / B, 0, 1); puddle.scale.setScalar(BW * .62 + lost * 3.2 + melt * .15); puddle.material.opacity = cl(lost * 4) * .75;
  const swing = Math.sin(t * 1.3) * .12; lamp.position.set(1.6 + Math.sin(swing) * .3, 4.6, 1.4); shade.visible = bulb.visible = cord.visible = false;      // (the lamp is off-frame above: only its heat shows, so the block fills the frame and the chart strip stays clear)
  const on = cl(t / .35); bulb.material.color.setRGB(1, .35 + .35 * melt, .12 * (1 - melt)); heat.intensity = on * (2 + 7 * melt) * (.92 + .08 * Math.sin(t * 31));
  drips.forEach((d, i) => { const per = .9, ph = hs(i) * per, cyc = Math.floor((t - ph) / per), st = cyc * per + ph, u = (t - st) / per;
    const go = cl(-((val(st + .1) - val(st - .1)) / .2 / B) * 6); if (st < 0 || go < .15) { d.visible = false; return; } d.visible = true;
    const hw = BW * s.xz / 2, top = .14 + BH * s.y, side = i % 2 ? 1 : -1, fx = (hs(i + cyc * 3) - .5) * 2 * hw;
    if (u < .7) d.position.set(i % 3 ? fx : side * hw, top - (top - .2) * ease(u / .7) * .95, i % 3 ? hw + .03 : fx * .9); else { const k = (u - .7) / .3; d.position.set(i % 3 ? fx : side * (hw + k * .4), .2 - k * .05, i % 3 ? hw + .03 + k * .5 : fx * .9); } });
  const a = -.25 + t * .03, dist = 12.2 - ease(t / 1.6) * 1.3; cam.position.set(Math.sin(a) * dist, 3.5, Math.cos(a) * dist); cam.lookAt(0, 2.0, 0); rn.render(scene, cam);
  ox.clearRect(0, 0, W, H); HUD.draw(ox, t);
}
function cover() { frame((R.cover || {}).t || R.T / 2); HUD.cover(ox); }
window.render = t => window.__coverOn ? cover() : frame(t);
window.overlaps = () => [];
window.ready = document.fonts.load(`900 40px ${F}`).then(() => document.fonts.load(`800 40px ${F}`)).then(() => { TX.forEach(f => f()); frame(0); return true; });
