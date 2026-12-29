/* Borda um nome num <canvas>, ponto por ponto.
   A direção de cada ponto sai do próprio traço da letra (ponto cheio: a linha atravessa o traço),
   e o brilho muda com a direção, como acontece com linha de verdade. */
(function () {
  'use strict';
  var LINHAS = {
    marinho: { nome: 'azul-marinho', rgb: [30, 41, 92] },
    rosa: { nome: 'rosa', rgb: [214, 84, 124] },
    ouro: { nome: 'dourado', rgb: [190, 134, 34] },
    verde: { nome: 'verde', rgb: [62, 118, 88] },
    margarida: { nome: 'amarelo', rgb: [255, 206, 40] },
    cafe: { nome: 'marrom', rgb: [122, 76, 46] }
  };

  function borra(a, w, h, r) {                       // média móvel nos dois eixos
    var b = new Float32Array(a.length), n = 2 * r + 1, x, y, s;
    for (y = 0; y < h; y++) { s = 0; for (x = -r; x < w; x++) { if (x + r < w) s += a[y * w + x + r]; if (x - r - 1 >= 0) s -= a[y * w + x - r - 1]; if (x >= 0) b[y * w + x] = s / n; } }
    var c = new Float32Array(a.length);
    for (x = 0; x < w; x++) { s = 0; for (y = -r; y < h; y++) { if (y + r < h) s += b[(y + r) * w + x]; if (y - r - 1 >= 0) s -= b[(y - r - 1) * w + x]; if (y >= 0) c[y * w + x] = s / n; } }
    return c;
  }

  function planeja(cv, texto) {
    var W = cv.width, H = cv.height, m = document.createElement('canvas'); m.width = W; m.height = H;
    var c = m.getContext('2d', { willReadFrequently: true });
    var fs = H * .66; c.font = fs + 'px Lobster';
    var lg = c.measureText(texto).width; if (lg > W * .93) { fs *= W * .93 / lg; c.font = fs + 'px Lobster'; lg = c.measureText(texto).width; }
    var x0 = (W - lg) / 2, y0 = H * .74;
    c.fillStyle = '#000'; c.fillText(texto, x0, y0);
    var w = W >> 1, h = H >> 1, p = document.createElement('canvas'); p.width = w; p.height = h;
    var pc = p.getContext('2d', { willReadFrequently: true }); pc.drawImage(m, 0, 0, w, h);
    var d = pc.getImageData(0, 0, w, h).data, a = new Float32Array(w * h), i, x, y;
    for (i = 0; i < a.length; i++) a[i] = d[i * 4 + 3] / 255;
    var b = borra(borra(a, w, h, 2), w, h, 2), xx = new Float32Array(w * h), xy = new Float32Array(w * h), yy = new Float32Array(w * h);
    for (y = 1; y < h - 1; y++) for (x = 1; x < w - 1; x++) { i = y * w + x; var gx = b[i + 1] - b[i - 1], gy = b[i + w] - b[i - w]; xx[i] = gx * gx; xy[i] = gx * gy; yy[i] = gy * gy; }
    var r = Math.max(3, Math.round(fs / 34)); xx = borra(xx, w, h, r); xy = borra(xy, w, h, r); yy = borra(yy, w, h, r);
    var passo = Math.max(2, fs / 90), pts = [], max = fs / 9, sem = 7;
    function rnd() { sem = sem * 16807 % 2147483647; return sem / 2147483647; }
    for (y = 1; y < h - 1; y += passo) for (x = 1; x < w - 1; x += passo) {
      var px = x + rnd() * passo, py = y + rnd() * passo; i = (py | 0) * w + (px | 0); if (!(a[i] > .5)) continue;
      var t = .5 * Math.atan2(2 * xy[i], xx[i] - yy[i]), ux = Math.cos(t), uy = Math.sin(t), k, e = [0, 0];
      for (var s = 0; s < 2; s++) { var q = s ? -1 : 1; for (k = 0; k < max; k++) { var ix = (px + ux * q * k) | 0, iy = (py + uy * q * k) | 0; if (ix < 0 || iy < 0 || ix >= w || iy >= h || a[iy * w + ix] < .45) break; } e[s] = k; }
      if (e[0] + e[1] < 3) continue;
      var luz = Math.pow(Math.abs(Math.cos(t - .9)), 1.6);
      pts.push([(px + ux * e[0]) * 2, (py + uy * e[0]) * 2, (px - ux * e[1]) * 2, (py - uy * e[1]) * 2, .74 + luz * .52 + (rnd() - .5) * .2, px * 2 + rnd() * 5]);
    }
    pts.sort(function (p1, p2) { return p1[5] - p2[5]; });
    return { mascara: m, pts: pts, x0: x0, x1: x0 + lg, fs: fs };
  }

  function tom(rgb, k) { return 'rgb(' + rgb.map(function (v) { return Math.round(k <= 1 ? v * k : v + (255 - v) * (k - 1) * .85); }).join(',') + ')'; }

  /* opc: { linha, animar, agulha: elemento, aoFim } */
  function bordar(cv, texto, opc) {
    opc = opc || {}; texto = (texto || '').trim();
    var id = cv._vez = (cv._vez || 0) + 1, c = cv.getContext('2d'), L = (LINHAS[opc.linha] || LINHAS.marinho).rgb, ag = opc.agulha;
    return (document.fonts ? document.fonts.load('80px Lobster', 'Aç') : Promise.resolve()).then(function () {
      if (cv._vez !== id) return;
      c.clearRect(0, 0, cv.width, cv.height); if (ag) ag.style.opacity = 0;
      if (!texto) return;
      var P = planeja(cv, texto), base = document.createElement('canvas'); base.width = cv.width; base.height = cv.height;
      var bc = base.getContext('2d'); bc.drawImage(P.mascara, 0, 0); bc.globalCompositeOperation = 'source-in'; bc.fillStyle = tom(L, .62); bc.fillRect(0, 0, base.width, base.height);
      var n = 0, xa = 0, esp = Math.max(1.5, P.fs / 62); c.lineCap = 'round';
      function ate(x) {
        if (x > xa) { c.save(); c.beginPath(); c.rect(xa, 0, x - xa, cv.height); c.clip(); c.shadowColor = 'rgba(28,34,70,.42)'; c.shadowBlur = P.fs / 26; c.shadowOffsetX = P.fs / 70; c.shadowOffsetY = P.fs / 34; c.drawImage(base, 0, 0); c.restore(); xa = x; }
        c.lineWidth = esp;
        for (; n < P.pts.length && P.pts[n][5] <= x; n++) { var p = P.pts[n]; c.strokeStyle = tom(L, p[4]); c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(p[2], p[3]); c.stroke(); }
      }
      if (!opc.animar) { ate(cv.width); return; }
      var de = opc.desde || 0, t0 = 0, dur = Math.min(2100, 650 + texto.length * 170); if (de) ate(de);
      return new Promise(function (fim) {
        function quadro(t) {
          if (cv._vez !== id) return fim(); t0 = t0 || t; var k = Math.min(1, (t - t0) / dur), ini = Math.max(de, P.x0 - 6), x = ini + (P.x1 + 14 - ini) * k;
          ate(k === 1 ? cv.width : x);
          if (ag) { var u = P.pts[Math.max(0, n - 1)]; if (u) { var s = Math.abs(Math.sin(t / 38)); ag.style.left = u[0] / cv.width * 100 + '%'; ag.style.top = u[1] / cv.height * 100 + '%'; ag.style.transform = 'translate(-50%,' + (-100 - s * 16) + '%)'; } ag.style.opacity = k < 1 ? 1 : 0; }
          if (k < 1) requestAnimationFrame(quadro); else fim();
        }
        requestAnimationFrame(quadro);
      });
    });
  }
  window.Bordado = { bordar: bordar, LINHAS: LINHAS };
})();
