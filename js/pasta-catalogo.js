/* ============================================================
   Pasta do Enxoval: adaptação em JavaScript puro do "Frosted Folder Lookbook".
   Uma pasta de plástico dourado sobre a mesa: inclina na direção do ponteiro,
   um brilho cruza o plástico, o clipe pega a luz. Ao abrir, o prendedor sai,
   a capa gira na lombada e as 6 categorias deslizam para a mesa; cada folha
   é um link para a página da categoria. Fechar devolve tudo para dentro.
   Marcação em index.html ([data-pasta]); estilos em css/pasta-catalogo.css.
   ============================================================ */
(function () {
  'use strict';
  var root = document.querySelector('[data-pasta]');
  if (!root) return;

  // ---------- geometria (sem DOM) ----------
  var ASPECT = 0.75, SPINE = 0.07, HINT_H = 44, PRINT_RATIO = 1.36;
  function clamp01(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  var PAPER = [
    { dx: 0.05, dy: -0.04, w: 0.9, h: 0.955, r: -1.6 },
    { dx: 0.062, dy: 0.004, w: 0.94, h: 0.93, r: 1.1 },
    { dx: 0.055, dy: 0.036, w: 0.86, h: 0.96, r: -0.5 }
  ];
  // pilha dentro da pasta e ângulos sobre a mesa: 6 folhas
  var STACK = [{ dx: -0.02, r: -2.2 }, { dx: 0.025, r: 1.4 }, { dx: -0.01, r: -0.8 }, { dx: 0.015, r: 0.6 }, { dx: -0.024, r: 1.8 }, { dx: 0.02, r: -1.2 }];
  var SPREAD_R = [-3, 1.6, -1.4, 2.8, -2, 1.2];

  function layoutFor(W, H, n) {
    var compact = W < 700;
    var g = compact ? 16 : W < 1100 ? 40 : 56;
    var vp = compact ? 18 : 28;
    var extra = compact ? 64 : 0;   // no celular, o botão sobe acima da barra fixa "Fale conosco"
    var cy = (H - vp - HINT_H - extra) / 2;
    var areaH = cy * 2 - vp * 2;
    var fh = Math.max(120, Math.round(compact
      ? Math.min(areaH / 1.14, (W - g * 2) / 1.1 / ASPECT)
      : Math.min(areaH / 1.3, H * 0.66, (W / 2 - g) / 1.23 / ASPECT)));
    var fw = Math.round(fh * ASPECT);
    var closed = { x: W / 2 - fw / 2, y: cy - fh / 2 };
    // 6 folhas: 3 colunas x 2 linhas no computador, 2 x 3 no celular
    var cols = compact ? 2 : 3;
    var rows = Math.ceil(n / cols);
    var gap = Math.max(12, Math.round(fw * 0.06));
    var turn = Math.sin(((compact ? 1.5 : 3) * Math.PI) / 180) * (PRINT_RATIO / 2);
    var pw = Math.floor(Math.min(
      (W - g * 2 - gap * (cols - 1)) / (cols + turn * 2),
      fw * 0.66,
      (areaH - gap * (rows - 1)) / rows / PRINT_RATIO));
    var ph = Math.round(pw * PRINT_RATIO);
    var cards = [];
    for (var i = 0; i < n; i++) {
      var c = i % cols, r = Math.floor(i / cols), inRow = Math.min(cols, n - r * cols);
      cards.push({
        x: W / 2 + (c - (inRow - 1) / 2) * (pw + gap),
        y: cy + (r - (rows - 1) / 2) * (ph + gap),
        r: compact ? SPREAD_R[i % 6] * 0.5 : SPREAD_R[i % 6]
      });
    }
    var bcW = fw * (compact ? 0.24 : 0.27);
    var jaw = { x: closed.x + fw - (bcW * 8) / 120, y: closed.y + fh * 0.415 };
    var hintTop = H - vp - HINT_H - extra;
    var rest = compact
      ? { x: W / 2 + fw * 0.3, y: closed.y + fh + (hintTop - closed.y - fh) * 0.52, r: -16 }
      : { x: jaw.x + fw * 0.43 + bcW * 0.92, y: closed.y + fh * 0.97, r: 18 };
    var via = compact ? { x: jaw.x + bcW * 0.55, y: jaw.y + (rest.y - jaw.y) * 0.35 } : { x: jaw.x + (rest.x - jaw.x) * 0.85, y: jaw.y };
    return { W: W, H: H, compact: compact, g: g, vp: vp, extra: extra, cy: cy, fw: fw, fh: fh, closed: closed, pw: pw, ph: ph, gap: gap, cards: cards, n: n, bcW: bcW, jaw: jaw, rest: rest, via: via };
  }

  function restState(n, open) {
    var v = open ? 1 : 0, p = [], vp = [];
    for (var i = 0; i < n; i++) { p.push(v); vp.push(0); }
    return { cover: v, vc: 0, clip: v, vk: 0, prints: p, vp: vp };
  }

  // molas: abrindo, o clipe sai, a capa gira e pousa, as folhas saem do topo da pilha; fechando, o inverso
  function step(S, open, ms) {
    var n = S.prints.length, left = Math.min(ms, 100) / 1000;
    while (left > 1e-6) {
      var dt = Math.min(left, 0.008); left -= dt;
      var clipTo = open || S.cover > 0.02 ? 1 : 0;
      S.vk += ((clipTo - S.clip) * 110 - S.vk * 19) * dt; S.clip += S.vk * dt;
      var home = true;
      for (var i = 0; i < n; i++) if (S.prints[i] > 0.06) home = false;
      var coverTo = open ? (S.clip > 0.4 || S.cover > 0.001 ? 1.07 : -0.07) : home ? -0.07 : 1.07;
      S.vc += ((coverTo - S.cover) * 22 - S.vc * 5.4) * dt; S.cover += S.vc * dt;
      if (S.cover > 1) { S.cover = 1; S.vc = S.vc > 0.3 ? -S.vc * 0.3 : 0; }
      else if (S.cover < 0) { S.cover = 0; S.vc = S.vc < -0.3 ? -S.vc * 0.24 : 0; }
      for (i = 0; i < n; i++) {
        var p = S.prints[i];
        var to = open
          ? ((S.cover > 0.56 && (i === n - 1 || S.prints[i + 1] > 0.2)) || p > 0.02 ? 1 : 0)
          : (i === 0 || S.prints[i - 1] < 0.8 || p < 0.98 ? 0 : 1);
        S.vp[i] += ((to - p) * 90 - S.vp[i] * 15.5) * dt; S.prints[i] = p + S.vp[i] * dt;
      }
    }
    var goal = open ? 1 : 0;
    var still = Math.abs(S.clip - goal) < 0.002 && Math.abs(S.vk) < 0.02 && S.cover === goal && S.vc === 0;
    for (var j = 0; j < n; j++) if (Math.abs(S.prints[j] - goal) > 0.002 || Math.abs(S.vp[j]) > 0.02) still = false;
    if (still) { S.clip = goal; S.vk = 0; for (j = 0; j < n; j++) { S.prints[j] = goal; S.vp[j] = 0; } }
    return still;
  }

  function pose(L, S, lift) {
    var angle = clamp01(S.cover) * 180, cos = Math.cos((angle * Math.PI) / 180);
    var leftEdge = L.compact ? 0 : Math.min(0, SPINE * L.fw + (1 - SPINE) * L.fw * cos);
    var bx = L.W / 2 - (leftEdge + L.fw) / 2, by = L.closed.y, prints = [];
    for (var i = 0; i < L.n; i++) {
      var k = STACK[i % 6], p = S.prints[i], pc = clamp01(p);
      var hx = bx + L.fw * (0.535 + k.dx);
      var hy = by + L.fh * (0.04 + i * 0.012) + L.ph / 2 - lift * (1 - clamp01(S.cover * 6)) * (0.06 + 0.012 * i) * L.fh;
      var c = L.cards[i];
      var swing = Math.max(-5, Math.min(5, S.vp[i] * 1.5)) * (c.x < hx ? 1 : -1);
      prints.push({ x: hx + (c.x - hx) * p, y: hy + (c.y - hy) * p, r: k.r + (c.r - k.r) * p + swing * Math.sin(pc * Math.PI), p: p });
    }
    var u = Math.max(0, Math.min(1.02, S.clip));
    var jx = (1 - u) * (1 - u) * L.jaw.x + 2 * (1 - u) * u * L.via.x + u * u * L.rest.x;
    var jy = (1 - u) * (1 - u) * L.jaw.y + 2 * (1 - u) * u * L.via.y + u * u * L.rest.y;
    return { bx: bx, by: by, angle: angle, front: angle < 90, flash: Math.sin((angle * Math.PI) / 180) * 0.2, clip: { x: jx, y: jy, r: L.rest.r * u }, prints: prints };
  }

  // ---------- montagem do DOM (as folhas já vêm no HTML como links) ----------
  var NS = 'http://www.w3.org/2000/svg';
  var shell = root.querySelector('.pc-shell');
  var sheets = Array.prototype.slice.call(shell.querySelectorAll('.pc-sheet'), 0, 6);
  var n = sheets.length;
  var hint = root.querySelector('.pc-hint');
  var hintTxt = hint.querySelector('span');
  var cover = shell.querySelector('.pc-cover');
  var face = shell.querySelector('.pc-face');

  var back = document.createElement('div'); back.className = 'pc-back'; back.setAttribute('aria-hidden', 'true');
  var tab = document.createElement('div'); tab.className = 'pc-tab'; tab.setAttribute('aria-hidden', 'true');
  shell.insertBefore(tab, shell.firstChild); shell.insertBefore(back, shell.firstChild);
  PAPER.forEach(function (k, i) {
    var d = document.createElement('div');
    d.className = 'pc-paper' + (i === PAPER.length - 1 ? ' pc-ruled' : '');
    d.setAttribute('aria-hidden', 'true');
    d.style.left = ((0.5 + k.dx - k.w / 2) * 100).toFixed(2) + '%';
    d.style.top = ((0.5 + k.dy - k.h / 2) * 100).toFixed(2) + '%';
    d.style.width = (k.w * 100).toFixed(2) + '%';
    d.style.height = (k.h * 100).toFixed(2) + '%';
    d.style.transform = 'rotate(' + k.r + 'deg)';
    shell.insertBefore(d, sheets[0]);
  });
  cover.style.left = SPINE * 100 + '%';
  cover.style.transformOrigin = '0 50%';
  var spine = document.createElement('div'); spine.className = 'pc-spine'; spine.style.width = SPINE * 100 + '%'; spine.setAttribute('aria-hidden', 'true');
  shell.appendChild(spine);

  // clipe de papel da capa (latão) e prendedor
  var pclip = document.createElementNS(NS, 'svg');
  pclip.setAttribute('class', 'pc-pclip'); pclip.setAttribute('viewBox', '0 0 24 94'); pclip.setAttribute('aria-hidden', 'true');
  pclip.innerHTML = '<defs><linearGradient id="pcP" x1="0" y1="0" x2="1" y2="0" gradientTransform="rotate(18 .5 .5)">' +
    '<stop offset="0" stop-color="#a88a4a"/><stop offset=".3" stop-color="#fff4d0"/><stop offset=".5" stop-color="#9a7a36"/><stop offset=".72" stop-color="#f6e6b6"/><stop offset="1" stop-color="#8a6c2c"/></linearGradient></defs>' +
    '<path d="M9 26V72a4.5 4.5 0 0 0 9 0V12a8 8 0 0 0-16 0V80a10 10 0 0 0 20 0V30" fill="none" stroke="url(#pcP)" stroke-width="2.1" stroke-linecap="round"/>';
  face.appendChild(pclip);
  var gradEl = pclip.querySelector('linearGradient');
  var bclip = document.createElementNS(NS, 'svg');
  bclip.setAttribute('class', 'pc-bclip'); bclip.setAttribute('viewBox', '0 0 120 64'); bclip.setAttribute('aria-hidden', 'true');
  bclip.innerHTML = '<defs><linearGradient id="pcW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf3dc"/><stop offset=".5" stop-color="#a48a52"/><stop offset="1" stop-color="#efe1b8"/></linearGradient>' +
    '<linearGradient id="pcB" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3226"/><stop offset=".35" stop-color="#16120c"/><stop offset="1" stop-color="#2a241b"/></linearGradient>' +
    '<linearGradient id="pcG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>' +
    '<clipPath id="pcK"><path d="M76 5h30a5 5 0 0 1 5 5v44a5 5 0 0 1-5 5H76z"/></clipPath></defs>' +
    '<path d="M80 15C60 19 46 27 31 23.5a9 9 0 1 0 0 17C46 37 60 45 80 49" fill="none" stroke="url(#pcW)" stroke-width="2.6" stroke-linecap="round"/>' +
    '<path d="M76 5h30a5 5 0 0 1 5 5v44a5 5 0 0 1-5 5H76z" fill="url(#pcB)"/>' +
    '<g clip-path="url(#pcK)"><rect x="86" y="5" width="9" height="54" fill="url(#pcG)"/></g><path d="M76 5v54" stroke="#4a4236" stroke-width="1.4"/>';
  shell.appendChild(bclip);
  var glossEl = bclip.querySelector('rect');

  // ---------- estado e pintura ----------
  var s = { L: null, S: restState(n, false), open: false, raf: 0, last: 0, reduced: false,
    mx: 0, my: 0, tx: 0, ty: 0, vx: 0, vy: 0, hover: 0, lift: 0, vl: 0 };

  function paint() {
    var L = s.L; if (!L) return;
    var P = pose(L, s.S, s.lift);
    var amp = 10 - 7.5 * (P.angle / 180);
    shell.style.transformOrigin = (L.W / 2 - P.bx).toFixed(1) + 'px ' + (L.cy - P.by).toFixed(1) + 'px';
    shell.style.transform = 'translate3d(' + P.bx.toFixed(2) + 'px,' + P.by.toFixed(2) + 'px,0) rotateX(' + (-s.ty * amp).toFixed(3) + 'deg) rotateY(' + (s.tx * amp).toFixed(3) + 'deg)';
    shell.style.setProperty('--pc-lx', (50 + s.tx * 40).toFixed(1) + '%');
    shell.style.setProperty('--pc-ly', (38 + s.ty * 34).toFixed(1) + '%');
    shell.style.setProperty('--pc-fl', P.flash.toFixed(3));
    cover.style.transform = 'rotateY(' + (-P.angle).toFixed(2) + 'deg)';
    face.style.opacity = P.front ? '1' : '0';
    for (var i = 0; i < P.prints.length; i++) {
      var el = sheets[i], q = P.prints[i];
      var deep = (1 - Math.max(0, Math.min(1, q.p))) * L.fw * 0.007 * (1 + i * 0.2);
      el.style.transform = 'translate3d(' + (q.x - L.pw / 2 - P.bx - s.tx * deep).toFixed(2) + 'px,' + (q.y - L.ph / 2 - P.by - s.ty * deep).toFixed(2) + 'px,0) rotate(' + q.r.toFixed(3) + 'deg)';
      el.style.zIndex = P.front ? '2' : '6';
    }
    bclip.style.transform = 'translate3d(' + (P.clip.x - L.jaw.x - (P.bx - L.closed.x)).toFixed(2) + 'px,' + (P.clip.y - L.jaw.y).toFixed(2) + 'px,0) rotate(' + P.clip.r.toFixed(2) + 'deg)';
    gradEl.setAttribute('gradientTransform', 'rotate(' + (18 + s.tx * 50 + s.ty * 24).toFixed(1) + ' .5 .5)');
    glossEl.setAttribute('x', (86 + s.tx * 9).toFixed(1));
  }

  function kick() {
    if (s.raf) return;
    s.last = 0;
    var tick = function () {
      var now = performance.now(), dt = s.last ? Math.min(100, now - s.last) : 16;
      s.last = now;
      var still = true;
      if (s.reduced) {
        s.S = restState(n, s.open); s.tx = s.ty = s.vx = s.vy = s.lift = s.vl = 0;
      } else {
        still = step(s.S, s.open, dt);
        var left = dt / 1000;
        while (left > 1e-6) {
          var h = Math.min(left, 0.008); left -= h;
          s.vx += ((s.mx - s.tx) * 70 - s.vx * 11.5) * h; s.tx += s.vx * h;
          s.vy += ((s.my - s.ty) * 70 - s.vy * 11.5) * h; s.ty += s.vy * h;
          s.vl += ((s.hover - s.lift) * 150 - s.vl * 14) * h; s.lift += s.vl * h;
        }
        if (Math.abs(s.mx - s.tx) > 0.002 || Math.abs(s.my - s.ty) > 0.002 || Math.abs(s.vx) > 0.01 || Math.abs(s.vy) > 0.01) still = false;
        if (Math.abs(s.hover - s.lift) > 0.003 || Math.abs(s.vl) > 0.01) still = false;
      }
      paint();
      s.raf = still ? 0 : requestAnimationFrame(tick);
    };
    s.raf = requestAnimationFrame(tick);
  }

  function applyLayout(L) {
    s.L = L;
    var fw = L.fw, fh = L.fh, pw = L.pw;
    root.style.setProperty('--pc-t', Math.max(11, Math.min(19, fw * 0.031)).toFixed(2) + 'px');
    root.style.setProperty('--pc-s', Math.max(7.5, Math.min(10.5, fw * 0.0165)).toFixed(2) + 'px');
    root.style.setProperty('--pc-c', Math.max(10, Math.min(14, pw * 0.058)).toFixed(2) + 'px');
    root.style.setProperty('--pc-m', Math.max(6, Math.round(pw * 0.05)) + 'px');
    shell.style.width = fw + 'px'; shell.style.height = fh + 'px';
    tab.style.display = L.compact ? 'none' : '';
    sheets.forEach(function (el) { el.style.width = pw + 'px'; el.style.height = L.ph + 'px'; });
    var pcH = fh * 0.17;
    pclip.setAttribute('width', (pcH * 24 / 94).toFixed(1)); pclip.setAttribute('height', pcH.toFixed(1)); pclip.style.top = (-pcH * 0.13).toFixed(1) + 'px';
    var bcW = L.bcW;
    bclip.setAttribute('width', bcW.toFixed(1)); bclip.setAttribute('height', (bcW * 64 / 120).toFixed(1));
    bclip.style.marginLeft = (fw - bcW * 104 / 120).toFixed(1) + 'px';
    bclip.style.marginTop = (fh * 0.415 - bcW * 32 / 120).toFixed(1) + 'px';
    bclip.style.transformOrigin = '80% 50%';
    hint.style.bottom = (L.vp + L.extra) + 'px'; hint.style.height = HINT_H + 'px';
    root.querySelector('.pc-rig').style.visibility = 'visible';
    paint();
  }

  function setAccess() {
    sheets.forEach(function (el) {
      el.setAttribute('aria-hidden', s.open ? 'false' : 'true');
      el.tabIndex = s.open ? 0 : -1;
    });
    hint.setAttribute('aria-expanded', s.open ? 'true' : 'false');
    hintTxt.textContent = s.open ? hint.getAttribute('data-close') : hint.getAttribute('data-open');
    root.classList.toggle('pc-open', s.open);
  }

  function toggle(next) {
    var to = next === undefined ? !s.open : next;
    if (to === s.open) return;
    s.open = to;
    if (to) s.hover = 0;
    setAccess();
    if (to && typeof gtag === 'function') { try { gtag('event', 'abrir_pasta_catalogo'); } catch (e) {} }
    kick();
  }

  // ---------- eventos ----------
  var mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  s.reduced = mq.matches;
  if (mq.addEventListener) mq.addEventListener('change', function () { s.reduced = mq.matches; kick(); });

  var ro = new ResizeObserver(function (entries) {
    var r = entries[0].contentRect;
    if (r.width < 10 || r.height < 10) return;
    applyLayout(layoutFor(r.width, r.height, n));
  });
  ro.observe(root);

  shell.addEventListener('click', function () { toggle(); });
  sheets.forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (s.open) { e.stopPropagation(); return; }        // aberta: segue o link da categoria
      e.preventDefault();                                 // fechada: o clique abre a pasta
    });
  });
  hint.addEventListener('click', function () { toggle(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && s.open) toggle(false); });

  root.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse' || s.reduced) return;
    var r = root.getBoundingClientRect();
    s.mx = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1));
    s.my = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height) * 2 - 1));
    kick();
  });
  root.addEventListener('pointerleave', function () { s.mx = s.my = 0; s.hover = 0; kick(); });
  shell.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'mouse' || s.reduced) return; s.hover = s.open ? 0 : 1; kick(); });
  shell.addEventListener('pointerleave', function (e) { if (e.pointerType !== 'mouse' || s.reduced) return; s.hover = 0; kick(); });

  setAccess();
})();
