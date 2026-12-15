// ChimeraMX's page: the hero's LED panel. The Chimera family's dot mark is lit on a field of unlit LEDs, its node red,
// pulsing on the demo song's beat (174 BPM, every other beat). Still for readers who prefer less motion.
(function () {
  'use strict';
  var ROWS = [
    '......######......', '.....########.....', '.....########.....', '......######......', '......######......',
    '.......####.......', '.##.....##.....##.', '#####........#####', '######..oo..######', '#######.oo.#######',
    '#######....#######', '######......######', '#####........#####', '.##............##.'
  ];
  var LIT = [[230, 232, 235], [212, 214, 217], [191, 194, 197], [167, 171, 175], [137, 142, 147]];
  var G0 = [2.823, 3.481], G1 = [13.149, 16.217];         // the light on the triangles, from the top left
  var NODE = [252, 70, 70], UNLIT = [48, 53, 59];
  var BEAT = 60 / 174 * 2;                                  // seconds between pulses

  var canvas = document.getElementById('panel');
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext('2d');
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var W = 0, H = 0, dpr = 1, pitch = 14, ox = 0, oy = 0, field = null, running = false, visible = true, raf = 0;

  function litColor(bx, by) {
    var dx = G1[0] - G0[0], dy = G1[1] - G0[1];
    var t = ((bx - G0[0]) * dx + (by - G0[1]) * dy) / (dx * dx + dy * dy);
    t = Math.max(0, Math.min(1, t)) * (LIT.length - 1);
    var i = Math.min(LIT.length - 2, Math.floor(t)), f = t - i;
    return LIT[i].map(function (v, k) { return Math.round(v + (LIT[i + 1][k] - v) * f); });
  }
  function rgb(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a === undefined ? 1 : a) + ')'; }

  function layout() {
    var r = canvas.getBoundingClientRect();
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    var narrow = W < 860;
    pitch = narrow ? Math.max(8, Math.min(11, Math.floor(W / 36))) : Math.max(12, Math.min(19, Math.floor(W / 70)));
    var content = Math.min(W, 1120) - 32, left = (W - content) / 2;
    var cx = narrow ? W / 2 : left + content * 0.79, cy = narrow ? 24 + 7 * pitch : H / 2;
    ox = Math.round((cx - 9 * pitch) / pitch) * pitch;
    oy = Math.round((cy - 7 * pitch) / pitch) * pitch;
    // the still part, drawn once: the unlit LEDs (fading at the edges and away from the mark) and the triangles
    field = document.createElement('canvas');
    field.width = canvas.width; field.height = canvas.height;
    var f = field.getContext('2d');
    f.setTransform(dpr, 0, 0, dpr, 0, 0);
    var mx = ox + 9 * pitch, my = oy + 7 * pitch, reach = Math.max(W, H) * (narrow ? 0.9 : 0.62);
    for (var y = (oy % pitch) - pitch; y < H + pitch; y += pitch) {
      for (var x = (ox % pitch) - pitch; x < W + pitch; x += pitch) {
        var bx = Math.round((x - ox) / pitch), by = Math.round((y - oy) / pitch);
        var k = (by >= 0 && by < 14 && bx >= 0 && bx < 18) ? ROWS[by].charAt(bx) : '.';
        var px = x + pitch / 2, py = y + pitch / 2;
        if (k === '#') {
          f.fillStyle = rgb(litColor(bx + 0.5, by + 0.5));
          f.beginPath(); f.arc(px, py, pitch * 0.39, 0, 2 * Math.PI); f.fill();
        } else if (k === '.') {
          var edge = Math.min(px, W - px, py * 1.6, (H - py) * 1.6) / (pitch * 6);
          var near = 1 - Math.hypot(px - mx, py - my) / reach;
          var a = 0.9 * Math.max(0, Math.min(1, edge)) * Math.max(0.18, Math.min(1, near * 1.4));
          if (a > 0.02) {
            f.fillStyle = rgb(UNLIT, a);
            f.beginPath(); f.arc(px, py, pitch * 0.25, 0, 2 * Math.PI); f.fill();
          }
        }
      }
    }
  }

  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(field, 0, 0);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var phase = still ? 0.5 : ((t / 1000) % BEAT) / BEAT;
    var e = still ? 0.35 : Math.exp(-5 * phase);              // a hit, then the decay
    var nx = ox + 9 * pitch, ny = oy + 9 * pitch;             // between the four node LEDs
    var g = ctx.createRadialGradient(nx, ny, 0, nx, ny, pitch * (2.2 + 1.4 * e));
    g.addColorStop(0, rgb(NODE, 0.28 + 0.42 * e));
    g.addColorStop(1, rgb(NODE, 0));
    ctx.fillStyle = g;
    ctx.fillRect(nx - pitch * 4, ny - pitch * 4, pitch * 8, pitch * 8);
    var c = NODE.map(function (v, i) { return Math.round(v + ([255, 190, 190][i] - v) * 0.45 * e); });
    ctx.fillStyle = rgb(c);
    [[8, 8], [9, 8], [8, 9], [9, 9]].forEach(function (b) {
      ctx.beginPath();
      ctx.arc(ox + (b[0] + 0.5) * pitch, oy + (b[1] + 0.5) * pitch, pitch * 0.39, 0, 2 * Math.PI);
      ctx.fill();
    });
  }

  function loop(t) {
    draw(t);
    raf = (running && visible && !document.hidden) ? window.requestAnimationFrame(loop) : 0;
  }
  function start() {
    if (still) { draw(0); return; }
    running = true;
    if (!raf) raf = window.requestAnimationFrame(loop);
  }

  layout();
  start();
  var timer = 0;
  window.addEventListener('resize', function () {
    window.clearTimeout(timer);
    timer = window.setTimeout(function () { layout(); draw(performance.now()); }, 120);
  });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) start(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (visible) start();
    }).observe(canvas);
  }
})();
