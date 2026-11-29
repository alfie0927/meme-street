// The flat layer every "device" reel shares (balloon.js, ice.js): the money counter on top, the small mystery chart drawing as
// it goes, the hook, punch captions, the IT WAS card and the cover words. The 3D page calls HUD.draw(ox, t, v, k) each frame.
// window.__R = {T, prices, run: [t0, t1], base, name, hook: [2 lines], caps: [{t0, t1, text, hot, size}], end: {t, lines},
//   coverLines: [2], coverColor, cover: {t}}
window.HUD = (() => {
  const R = window.__R, W = 1080, H = 1920, F = 'Montserrat, sans-serif', GR = '#2bd47d', RD = '#ff4d5e', GO = '#ffd23f';
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), back = x => { x = cl(x); const k = 1.7; return 1 + (k + 1) * Math.pow(x - 1, 3) + k * Math.pow(x - 1, 2); };
  const P = R.prices, n = P.length - 1, B = R.base || 100000, lo = Math.min(...P), hi = Math.max(...P);
  const k = t => cl((t - R.run[0]) / (R.run[1] - R.run[0])) * n;
  const val = t => { const x = k(t), i = Math.floor(x), f = x - i; return B * (P[i] + ((P[Math.min(n, i + 1)] || P[i]) - P[i]) * f) / P[0]; };
  function big(ox, s, x, y, size, fill, rot = 0) { ox.save(); ox.translate(x, y); ox.rotate(rot); ox.font = `900 ${size}px ${F}`; ox.textAlign = 'center'; ox.textBaseline = 'middle'; ox.lineJoin = 'round';
    ox.lineWidth = size * .19; ox.strokeStyle = '#000'; ox.strokeText(s, 0, 0); ox.fillStyle = fill; ox.fillText(s, 0, 0); ox.restore(); }
  function draw(ox, t) {
    const v = val(t), up = v >= B;
    big(ox, '$' + Math.round(v).toLocaleString('en-US'), 540, 200, 140, up ? GR : RD);
    const cx = 150, cy = 330, cw = 780, ch = 170, kk = k(t);      // (the chart: a strip under the counter, never over the object)
    ox.fillStyle = 'rgba(8,10,16,.66)'; ox.beginPath(); ox.roundRect(cx - 28, cy - 46, cw + 56, ch + 74, 26); ox.fill();
    ox.fillStyle = GO; ox.font = `800 30px ${F}`; ox.textAlign = 'left'; ox.textBaseline = 'alphabetic'; ox.fillText('MYSTERY STOCK', cx, cy - 12);
    ox.lineWidth = 6; ox.lineJoin = 'round'; ox.strokeStyle = up ? GR : RD; ox.beginPath();
    for (let i = 0; i <= Math.floor(kk); i++) { const x = cx + i / n * cw, y = cy + ch - (P[i] - lo) / (hi - lo + 1e-9) * ch; i ? ox.lineTo(x, y) : ox.moveTo(x, y); } ox.stroke();
    if (t < (R.hookT || 2.8)) { const p = back(cl(t / .25)); ox.save(); ox.translate(540, 1480); ox.scale(p, p); (R.hook || []).forEach((l, i) => big(ox, l, 0, i * 108, 90, i ? GO : '#fff')); ox.restore(); }
    const c = (R.caps || []).find(q => t >= q.t0 && t < q.t1); if (c) { const p = back(cl((t - c.t0) / .2)); ox.save(); ox.translate(540, 1530); ox.scale(p, p); big(ox, c.text, 0, 0, c.size || 96, c.hot ? GO : '#fff'); ox.restore(); }
    const E = R.end; if (E && t >= E.t) { const a = cl((t - E.t) / .3); ox.fillStyle = `rgba(6,8,14,${.9 * a})`; ox.fillRect(0, 0, W, H); ox.globalAlpha = a;
      big(ox, 'IT WAS', 540, 640, 76, '#fff'); big(ox, R.name, 540, 780, 124 * back(cl((t - E.t - .15) / .3)), GO);
      E.lines.forEach((l, i) => big(ox, l, 540, 960 + i * 86, 50, '#fff')); ox.fillStyle = '#4cc3cc'; ox.beginPath(); ox.roundRect(190, 1260, 700, 130, 65); ox.fill();
      ox.font = `900 64px ${F}`; ox.textAlign = 'center'; ox.textBaseline = 'middle'; ox.fillStyle = '#04161a'; ox.fillText('memestreet.net', 540, 1328); ox.globalAlpha = 1; }
  }
  const fit = (ox, s, size) => { ox.font = `900 ${size}px ${F}`; return Math.min(size, size * 980 / (ox.measureText(s).width + 1)); };      // (cover words never run off the frame)
  function cover(ox) { ox.clearRect(0, 1300, W, 620); const L = R.coverLines || ['', '']; big(ox, L[0], 540, 1420, fit(ox, L[0], 120), '#fff', -.04); big(ox, L[1], 540, 1565, fit(ox, L[1], 130), R.coverColor || RD, -.04); }
  return {draw, cover, val, k, B, P, n};
})();
