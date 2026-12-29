/* Atelier Sheila Amorim, v3: nome bordado ao vivo, catálogo, lista e pedido pelo WhatsApp. */
(function () {
  'use strict';
  var D = JSON.parse(document.getElementById('dados').textContent), R = document.body.dataset.raiz, ZAP = '5522988241470';
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ic = function (n) { return $('#ic').content.querySelector('[data-i=' + n + ']').innerHTML; };
  var rs = function (v) { return 'R$ ' + v.toFixed(2).replace('.', ','); };
  var C = JSON.parse(document.getElementById('combos').textContent);
  var le = function (k, p) { try { var v = JSON.parse(localStorage.getItem(k)); return v === null ? p : v; } catch (e) { return p; } };
  var guarda = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };

  // medição só no site oficial, para a prévia não sujar os números
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  if (/(^|\.)ateliersheilaamorim\.com\.br$/.test(location.hostname)) {
    var g = document.createElement('script'); g.async = true; g.src = 'https://www.googletagmanager.com/gtag/js?id=G-MPB5QZX4X9'; document.head.appendChild(g);
    gtag('js', new Date()); gtag('config', 'G-MPB5QZX4X9');
  }
  var mede = function (n, p) { gtag('event', n, p || {}); };

  // ---------- nome e linha ----------
  var limpa = function (t) { return String(t || '').replace(/[^A-Za-zÀ-ÖØ-öø-ÿ' -]/g, '').replace(/\s+/g, ' ').slice(0, 16); };
  var doLink = new URLSearchParams(location.search);
  var nome = limpa(doLink.get('nome') || le('nome', '')), linha = doLink.get('linha') || le('linha', 'marinho');
  if (!Object.prototype.hasOwnProperty.call(Bordado.LINHAS, linha)) linha = 'marinho';
  var palco = $('[data-bordado=palco]'), agulha = $('.agulha'), campo = $('#nome'), mexeu = !!nome, ultimo = '';
  var NOMES = [['Luca', 'marinho'], ['Clarice', 'rosa'], ['Mathias', 'cafe'], ['Isabela', 'rosa']];

  function corDoNome() { document.documentElement.style.setProperty('--cor-nome', 'rgb(' + Bordado.LINHAS[linha].rgb + ')'); }
  function retalhos(e) { $$('canvas[data-bordado=""]', e).forEach(function (c) { Bordado.bordar(c, nome || 'Seu bebê', { linha: linha }); }); }
  function pinta(animar) {
    var t = nome.trim(), cta = $('[data-cta]'), cp = $('[data-compartilhar]');
    corDoNome();
    $('[data-titulo]').textContent = t ? 'O que vamos bordar com o nome ' + t + '?' : 'O que vamos bordar primeiro?';
    if (cta) cta.textContent = t ? 'Escolher as peças de ' + t : 'Escolher as peças';
    if (cp) cp.hidden = !t;
    palco.setAttribute('aria-label', t ? t + ' bordado em linha ' + Bordado.LINHAS[linha].nome : 'Fralda sem nome');
    retalhos(); ultimo = t; nomeia();
    var f = Bordado.bordar(palco, t, { linha: linha, animar: animar && !calmo, agulha: agulha });
    if (typeof fotografa === 'function' && f) f.then(fotografa);
  }
  function demonstra(i) {                         // até alguém escrever, o site borda nomes que já saíram do ateliê
    if (mexeu) return;
    Bordado.bordar(palco, NOMES[i][0], { linha: NOMES[i][1], animar: !calmo, agulha: agulha }).then(function () {
      if (!calmo && i < NOMES.length - 1) setTimeout(function () { demonstra(i + 1); }, 2300);
    });
  }
  // com um nome escrito, as fotos do catálogo trocam o nome bordado pelo da visitante
  var vez = 0, olho = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (x) { if (x.isIntersecting && x.target._vez !== vez) borda(x.target, true); });
  }, { threshold: .3, rootMargin: '0px 0px -8% 0px' }) : null;
  function borda(n, animar) {
    n._vez = vez; var t = nome.trim(), l = $('.limpa', n); if (!t || !l) return;
    function vai() { if (!nome.trim()) return; l.hidden = false; n.classList.add('com-nome'); $$('canvas', n).forEach(function (c) { Bordado.bordar(c, nome.trim(), { linha: linha, animar: animar && !calmo }); }); }
    if (l.src) vai(); else { l.onload = vai; l.src = l.dataset.limpa; }
  }
  function nomeia() {
    vez++; var t = nome.trim(), v = $('[data-vivo]');
    v.hidden = !t; v.textContent = t ? 'Veja o nome ' + t + ' nas peças. É um bordado ilustrativo: a arte final você aprova com a Sheila antes do pedido.' : '';
    document.body.classList.toggle('tem-nome', !!t);
    $$('.nomeia[data-nomeia]').forEach(function (n) {
      if (!t) { n.classList.remove('com-nome'); $('.limpa', n).hidden = true; return; }
      if (olho) { olho.unobserve(n); olho.observe(n); } else borda(n, false);
    });
  }
  var esp;
  function escreve(v) {
    mexeu = true; nome = limpa(v); guarda('nome', nome); clearTimeout(esp);
    esp = setTimeout(function () { if (nome.trim() !== ultimo) { pinta(true); if (nome) mede('bordou_nome'); } }, 260);
  }
  campo.value = nome;
  campo.addEventListener('focus', function () { if (!mexeu) { mexeu = true; Bordado.bordar(palco, '', { agulha: agulha }); } });
  campo.addEventListener('input', function () { var l = limpa(campo.value); if (l !== campo.value) campo.value = l; escreve(l); });
  $('[data-nome-form]').addEventListener('submit', function (e) { e.preventDefault(); campo.blur(); });
  $$('[name=linha]').forEach(function (r) {
    r.checked = r.value === linha;
    r.addEventListener('change', function () {
      linha = r.value; guarda('linha', linha);
      if (nome) return pinta(true);
      mexeu = true; corDoNome(); retalhos(); Bordado.bordar(palco, 'Luca', { linha: linha, animar: !calmo, agulha: agulha });
    });
  });
  if (nome) pinta(true); else { corDoNome(); retalhos(); demonstra(0); }

  var comp = $('[data-compartilhar]');
  if (comp) comp.addEventListener('click', function () {
    var u = location.origin + '/?nome=' + encodeURIComponent(nome.trim()) + '&linha=' + linha, t = 'Olha o nome ' + nome.trim() + ' bordado!';
    mede('compartilhou_nome');
    if (navigator.share) {
      var d = { title: t, text: t + ' ' + u };
      if (retrato && navigator.canShare && navigator.canShare({ files: [retrato] })) d.files = [retrato]; else { d.text = t; d.url = u; }
      navigator.share(d).catch(function () {});
    }
    else navigator.clipboard.writeText(u).then(function () { avisa('Link copiado'); }, function () { window.prompt('Copie o link', u); });
  });

  // imagem no formato do Stories com o nome bordado, pronta antes do toque
  var retrato = null;
  function fotografa() {
    var im = $('.hero-foto>img'); retrato = null; if (!im || !nome.trim() || !navigator.share) return;
    var n = nome.trim(), c = document.createElement('canvas'); c.width = 1080; c.height = 1920;
    (im.decode ? im.decode() : Promise.resolve()).then(function () { return document.fonts.load('700 60px Gabarito'); }).then(function () {
      if (n !== nome.trim()) return;
      var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 1080, 1920); x.drawImage(im, -20, 0, 1140, 1520);
      x.save(); x.translate(-20 + 1140 * .475, 1520 * .315); x.rotate(-.014); x.drawImage(palco, -433, -161, 866, 322); x.restore();
      x.fillStyle = '#A9BDEB'; x.fillRect(0, 1480, 1080, 440); x.fillStyle = '#fff'; for (var ly = 0; ly < 13; ly++) for (var lx = 0; lx < 33; lx++) { x.beginPath(); x.arc(lx * 34 + (ly % 2 ? 17 : 0), 1500 + ly * 34, 4, 0, 7); x.fill(); } x.beginPath(); x.roundRect(110, 1560, 860, 250, 20); x.fill(); x.fillStyle = '#1E295C'; x.textAlign = 'center';
      x.font = '700 60px Gabarito'; x.fillText('Escreva o nome do seu bebê', 540, 1675); x.font = '600 40px Gabarito'; x.fillText('ateliersheilaamorim.com.br', 540, 1750);
      c.toBlob(function (b) { if (b && n === nome.trim()) retrato = new File([b], 'nome-bordado.jpg', { type: 'image/jpeg' }); }, 'image/jpeg', .88);
    }).catch(function () {});
  }

  // assinatura bordada quando a dobra da Sheila aparece
  var ass = $('[data-assina]');
  if (ass) { var as = function () { var cs = $$('canvas', ass), o = { linha: 'margarida', animar: !calmo }; Bordado.bordar(cs[0], 'Atelier', o).then(function () { Bordado.bordar(cs[1], 'Sheila Amorim', o); }); };
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); as(); } }, { threshold: .6 }).observe(ass); else as(); }

  // varal de depoimentos: desliza, balança como pêndulo e para 5 s em cada um
  (function () {
    var cx = $('[data-varal]'); if (!cx) return;
    var li = $$('li', cx), n = li.length, corda = $('.corda path', cx), fr = $('.frase'), p = $('[data-frase-atual]'), ponto = $('.costura i'), bp = $('[data-varal-pausa]');
    var PARA = 5000, MOVE = 800, pos = 0, alvo = 0, de = 0, t0 = 0, indo = false, espera = 0, ult = 0, vel = 0, W, larg, vao, barriga, visto = false, parado = calmo, sobre = false, foco = false, puxa = null, moveu = false, raf = 0, tf = 0;
    var pend = li.map(function (_, i) { return { a: 0, v: 0, w: 5.2 + (i * 37 % 10) / 12 }; });
    cx.classList.add('solto'); fr.hidden = false;
    function suave(k) { return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; }
    function mede2() {
      W = cx.clientWidth; larg = W < 761 ? Math.min(250, W * .64) : 232; vao = larg * (W < 761 ? 1.14 : 1.3); barriga = W < 761 ? 22 : 40;
      cx.style.setProperty('--larg', larg + 'px');
      var alt = Math.max.apply(null, $$('img', cx).map(function (im) { return (larg - 16) * im.getAttribute('height') / im.getAttribute('width'); }));
      cx.style.height = Math.round(alt + barriga + 74) + 'px';
      corda.setAttribute('d', 'M-20 14Q' + W / 2 + ' ' + (14 + barriga * 2) + ' ' + (W + 20) + ' 14'); desenha(0);
    }
    function desenha(t) {
      li.forEach(function (el, i) {
        var d = ((i - pos) % n + n) % n; if (d > n / 2) d -= n;
        var x = W / 2 + d * vao, u = (x - W / 2) / (W / 2 + 20), y = 14 + barriga * (1 - u * u), m = Math.min(1, Math.abs(d)), s = 1 - .16 * m, q = pend[i];
        var brisa = calmo ? 0 : Math.sin(t / 1300 + i * 1.7) * .7;
        el.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) rotate(' + (q.a * 57.3 + brisa).toFixed(2) + 'deg) scale(' + s.toFixed(3) + ')';
        el.style.opacity = Math.max(0, Math.min(1, (n / 2 - Math.abs(d)) * 3)); el.style.zIndex = 9 - Math.round(Math.abs(d));
      });
    }
    function atual() { return ((alvo % n) + n) % n; }
    function fala(ja) {
      clearTimeout(tf); var t = '“' + li[atual()].dataset.frase + '”'; if (ja || calmo) { p.textContent = t; return; }
      p.classList.add('sai'); tf = setTimeout(function () { p.textContent = t; p.classList.remove('sai'); }, 400);
    }
    function vai(k) { if (k !== alvo) { alvo = k; fala(); } de = pos; t0 = 0; espera = 0; indo = true; if (calmo) { pos = alvo; indo = false; desenha(0); } acorda(); }
    function quadro(t) {
      if (!visto || document.hidden) { raf = 0; ult = 0; return; }
      var dt = ult ? Math.max(.004, Math.min(.034, (t - ult) / 1000)) : .016, antes = pos; ult = t;
      if (puxa) pos = puxa.pos; else if (indo) { t0 = t0 || t; var k = Math.min(1, (t - t0) / MOVE); pos = de + (alvo - de) * suave(k); if (k === 1) { pos = alvo; indo = false; } }
      else if (!parado && !sobre && !foco && !amp.open) { espera += dt * 1000; if (espera >= PARA) vai(alvo + 1); }
      ponto.style.clipPath = 'inset(0 ' + (100 - Math.min(100, espera / PARA * 100)) + '% 0 0)';
      var v = (pos - antes) * vao / dt, ac = (v - vel) / dt; vel = v; ac = Math.max(-9000, Math.min(9000, ac));
      pend.forEach(function (q) { q.v += (-q.w * q.w * q.a - 1.9 * q.v + ac * .0011) * dt; q.a = Math.max(-.3, Math.min(.3, q.a + q.v * dt)); });
      desenha(t); raf = requestAnimationFrame(quadro);
    }
    function acorda() { if (!raf && visto && !calmo) raf = requestAnimationFrame(quadro); }
    function pausa(x) { parado = x; bp.classList.toggle('parado', x); bp.setAttribute('aria-label', x ? 'Continuar os depoimentos' : 'Pausar os depoimentos'); }
    pausa(parado); if (calmo) bp.hidden = true;
    bp.addEventListener('click', function () { pausa(!parado); });
    $$('[data-varal-ir]').forEach(function (b) { b.addEventListener('click', function () { vai(alvo + +b.dataset.varalIr); }); });
    cx.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') sobre = true; });
    cx.addEventListener('pointerleave', function () { sobre = false; });
    li.forEach(function (el, i) { el.addEventListener('focusin', function () { if (!$('button', el).matches(':focus-visible')) return; foco = true; perto(i); }); });
    cx.addEventListener('focusout', function () { foco = false; });
    function perto(i) { var d = ((i - alvo) % n + n) % n; if (d > n / 2) d -= n; if (d) vai(alvo + d); return d; }
    cx.addEventListener('pointerdown', function (e) { if (e.button) return; moveu = false; puxa = { x: e.clientX, ini: pos, pos: pos, t: e.timeStamp, ux: e.clientX, v: 0 }; indo = false; });
    addEventListener('pointermove', function (e) {
      if (!puxa) return; var dx = e.clientX - puxa.x; if (Math.abs(dx) > 6) { moveu = true; cx.classList.add('puxando'); }
      var dt = Math.max(1, e.timeStamp - puxa.t); puxa.v = puxa.v * .6 + (e.clientX - puxa.ux) / dt * .4; puxa.t = e.timeStamp; puxa.ux = e.clientX;
      if (moveu) { puxa.pos = puxa.ini - dx / vao; if (calmo) { pos = puxa.pos; desenha(0); } }
    });
    function solta() { if (!puxa) return; var k = Math.round(puxa.pos - Math.max(-.6, Math.min(.6, puxa.v * .6))); pos = puxa.pos; puxa = null; cx.classList.remove('puxando'); vai(moveu ? k : alvo); }
    addEventListener('pointerup', solta); addEventListener('pointercancel', solta);
    cx.addEventListener('dragstart', function (e) { e.preventDefault(); });
    // toque num print do lado traz ele para o centro; no do centro, amplia
    cx.addEventListener('click', function (e) { var el = e.target.closest('li'); if (!el) return; if (moveu || perto(li.indexOf(el))) { e.preventDefault(); e.stopPropagation(); } });
    if ('ResizeObserver' in window) new ResizeObserver(function () { if (cx.clientWidth !== W) mede2(); }).observe(cx); else addEventListener('resize', mede2);
    document.addEventListener('visibilitychange', acorda);
    mede2(); fala(true);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visto = es[es.length - 1].isIntersecting; acorda(); }, { threshold: .25 }).observe(cx); else { visto = true; acorda(); }
  })();

  // aviso de recesso: some sozinho na data
  var rec = $('.recesso'); if (rec) rec.hidden = new Date() >= new Date(rec.dataset.ate + 'T00:00:00-03:00');

  // ---------- catálogo ----------
  var filtro = document.body.dataset.cat, busca = $('[data-busca]');
  var sem = function (t) { return t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
  function filtra() {
    var q = sem(busca.value.trim()), n = 0;
    $$('.peca').forEach(function (li) {
      var p = D[li.dataset.id], ok = (!filtro || p.cat === filtro) && (!q || sem(p.nome + ' ' + p.desc).indexOf(q) > -1);
      li.hidden = !ok; if (ok) n++;
    });
    $$('[data-filtro]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.filtro === filtro); });
    $('[data-vazio]').hidden = n > 0;
  }
  var inteira = function () { $('.pecas').classList.remove('curto'); };
  $('[data-todas]').addEventListener('click', function () { inteira(); $$('.peca')[12].querySelector('a').focus({ preventScroll: true }); });
  $$('[data-filtro]').forEach(function (b) { b.addEventListener('click', function () { filtro = b.dataset.filtro; inteira(); filtra(); }); });
  busca.addEventListener('input', function () { if (busca.value) { filtro = ''; inteira(); } filtra(); });
  $('[data-limpar]').addEventListener('click', function () { busca.value = ''; filtro = ''; filtra(); });
  filtra();

  if (!calmo && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { var v = x.target; if (x.isIntersecting) { if (!v.src) v.src = v.dataset.src; v.play().catch(function () {}); } else v.pause(); });
    }, { threshold: .35 });
    $$('video[data-src]').forEach(function (v) { io.observe(v); });
  }

  // ---------- janelas ----------
  var folha = $('#folha'), gaveta = $('#gaveta'), amp = $('#ampliar');
  function mostra(d) { if (!d.open) d.showModal(); document.documentElement.style.overflow = 'hidden'; }
  [folha, gaveta, amp].forEach(function (d) {
    d.addEventListener('click', function (e) { if (e.target === d || e.target.closest('[data-fechar]')) d.close(); });
    d.addEventListener('close', function () { if (!folha.open && !gaveta.open && !amp.open) document.documentElement.style.overflow = ''; });
  });
  var deKit = function (k) { return D[k].itens.reduce(function (s, i) { return s + D[i].ops[0][1]; }, 0); };
  var nomes = function (l) { l = l.map(function (i) { return D[i].nome.toLowerCase(); }); return l.length > 1 ? l.slice(0, -1).join(', ') + ' e ' + l[l.length - 1] : l[0]; };
  function dicaFaixa() {
    for (var k in D) { var t = D[k].tiers; if (!t) continue; var n = qtdId(k); if (!n) continue;
      var prox = t.filter(function (x) { return x[0] > n; })[0]; if (!prox) continue;
      return '<div class="g-kit"><p>Com mais ' + (prox[0] - n) + ' ' + D[k].nome.toLowerCase() + (prox[0] - n > 1 ? 's' : '') + ', cada um passa a sair por <strong>' + rs(prox[1]) + '</strong>.</p></div>';
    } return '';
  }
  // sugere fechar o kit quando a lista já tem duas ou mais peças dele
  function dicaKit() {
    for (var k in D) { if (!D[k].itens) continue;
      var tem = D[k].itens.filter(function (i) { return lista.some(function (l) { return l.id === i; }); }); if (tem.length < 2) continue;
      var falta = D[k].itens.filter(function (i) { return tem.indexOf(i) < 0; }), soma = tem.reduce(function (s, i) { return s + D[i].ops[0][1]; }, 0), por = D[k].ops[0][1];
      return '<div class="g-kit"><p>' + (falta.length ? 'Por mais <strong>' + rs(por - soma) + '</strong> você completa o ' + D[k].nome + ' com ' + nomes(falta) + '.' : 'Trocando as três peças pelo ' + D[k].nome + ', você economiza <strong>' + rs(soma - por) + '</strong>.') + '</p><button type="button" class="bt" data-kit-troca="' + k + '">' + (falta.length ? 'Completar o kit' : 'Trocar pelo kit') + '</button></div>';
    } return '';
  }
  var X = '<button type="button" class="fechar" data-fechar aria-label="Fechar">' + ic('x') + '</button>';
  var valor = function (v) { return v === null ? 'Sob consulta' : rs(v); };

  function abre(id) {
    var p = D[id]; if (!p) return;
    var im = R + 'img/v3/', E = p.eixos, viva = nome.trim() && $('.peca[data-id="' + id + '"] .nomeia');
    var nb = E ? E.tams.length : 1, ea = E ? E.ini : 0, eb = 0, qn = 1, fotosAgora = null;
    var opAtual = function () { if (E) return ea * nb + eb; var r = $('[name=op]:checked', folha); return r ? +r.value : 0; };
    var fotosDe = function (o) { return E ? E.fotos[ea] : p.opf ? p.opf[o] : p.fotos; };
    function midia(fotos) {
      var m = (p.video ? ['<video muted loop playsinline ' + (calmo ? 'controls' : 'autoplay') + ' src="' + im + p.video + '.mp4" poster="' + im + p.video + '-capa.webp"></video>'] : [])
        .concat(fotos.map(function (f, i) { return '<img src="' + im + f + '.webp" alt="' + p.nome + ', foto ' + (i + 1) + '">'; }));
      if (viva && (!p.nf || fotos.indexOf(p.nf) > -1)) { var q = viva.cloneNode(true); q.classList.remove('com-nome'); if (p.nf) m.splice(m.indexOf('<img src="' + im + p.nf + '.webp" alt="' + p.nome + ', foto ' + (fotos.indexOf(p.nf) + 1) + '">'), 1); m.unshift(q.outerHTML); }
      return m.length ? m : ['<span class="retalho"><canvas width="900" height="334" data-bordado></canvas></span>'];
    }
    var seletor = '';
    if (E) {
      var desde = function (k) { return Math.min.apply(null, E.tams.map(function (_, j) { return p.ops[k * nb + j][1]; })); };
      seletor = '<fieldset class="eixo"><legend>Escolha a linha</legend><div class="op-linhas">' + E.linhas.map(function (l, k) {
        return '<label class="op-linha"><input type="radio" name="ea" value="' + k + '"' + (k === ea ? ' checked' : '') + '><img src="' + im + l[2] + '-m.webp" alt="" style="object-position:' + l[3] + '"><span><strong>' + l[0] + '</strong><small>' + l[1] + '</small><em>desde ' + rs(desde(k)) + '</em></span></label>';
      }).join('') + '</div></fieldset><fieldset class="eixo"><legend>Escolha o tamanho</legend><div class="tams">' + E.tams.map(function (z, j) {
        var k = 30 / 80;
        return '<label class="tam"><input type="radio" name="eb" value="' + j + '"' + (j === eb ? ' checked' : '') + '><svg viewBox="0 0 34 34" aria-hidden="true"><rect x="' + (17 - z[1] * k / 2) + '" y="' + (17 - z[2] * k / 2) + '" width="' + z[1] * k + '" height="' + z[2] * k + '" rx="1.5"/></svg>' + z[0] + '</label>';
      }).join('') + '</div><div class="medida"><div class="mesa"><div class="pano"><i class="pw"></i><i class="ph"></i></div></div><p class="uso" aria-live="polite"></p></div></fieldset>';
    } else if (p.ops.length > 1) seletor = '<div class="f-ops" role="radiogroup" aria-label="Opções">' + p.ops.map(function (o, i) { return '<label><input type="radio" name="op" value="' + i + '"' + (i ? '' : ' checked') + '>' + o[0] + '</label>'; }).join('') + '</div>';
    if (p.tiers) seletor += '<div class="f-qtd"><span>Quantidade</span><div class="qtd"><button type="button" data-fq="-1" aria-label="Menos um">–</button><span data-fn>1</span><button type="button" data-fq="1" aria-label="Mais um">+</button></div></div><ul class="f-faixas">' +
      p.tiers.map(function (x, k) { return '<li data-fx="' + k + '"><span>' + (k === p.tiers.length - 1 ? x[0] + ' ou mais' : x[0] + (x[0] > 1 ? ' saquinhos' : ' saquinho')) + '</span><span>' + rs(x[1]) + ' cada</span></li>'; }).join('') + '</ul>';
    var m0 = midia(fotosAgora = fotosDe(opAtual()));
    folha.innerHTML = X + '<div class="f-grade"><div class="f-midia"><div class="f-fotos" tabindex="0" aria-label="Fotos">' + m0.join('') + '</div>' +
      '<span class="f-pos"' + (m0.length > 1 ? '' : ' hidden') + '>1 de ' + m0.length + '</span>' + (p.ilus ? '<span class="ilus">Imagem ilustrativa</span>' : '') + '</div>' +
      '<form class="f-txt"><h2 id="f-nome">' + p.nome + '</h2><p class="f-preco"></p><p>' + p.desc + '</p>' + seletor +
      (p.itens ? '<div class="f-kit"><ul>' + p.itens.map(function (k) { return '<li><span>' + D[k].nome + '</span><span>' + rs(D[k].ops[0][1]) + '</span></li>'; }).join('') + '</ul><p>Separadas, ' + rs(deKit(id)) + '. No kit você economiza <strong>' + rs(deKit(id) - p.ops[0][1]) + '</strong>.</p></div>' : '') +
      (p.kit ? '<div class="f-kit"><p><strong>Leve no ' + D[p.kit].nome + '</strong>: ' + nomes(D[p.kit].itens) + ' por ' + rs(D[p.kit].ops[0][1]) + '. Separadas, ' + rs(deKit(p.kit)) + '.</p><button type="button" class="bt-txt" data-abrir="' + p.kit + '">Ver o kit</button></div>' : '') +
      '<dl>' + (p.med && !E ? '<div><dt>Medida</dt><dd>' + p.med + '</dd></div>' : '') + '<div><dt>Inclui</dt><dd class="f-inc"></dd></div></dl>' +
      (nome.trim() && (p.fotos.length || p.opf) ? '<span class="etiqueta" hidden><canvas width="900" height="334" data-bordado></canvas></span>' : '') +
      '<p class="f-aviso">As fotos e o bordado são ilustrativos. Antes de fechar o pedido, a Sheila envia a arte final para você aprovar.</p><button class="bt"></button></form></div>';
    var f = $('form', folha), fx = $('.f-fotos', folha), pos = $('.f-pos', folha), pr = $('.f-preco', f), mt = m0.length;
    function galeria(fotos) {
      if (fotos === fotosAgora) return; fotosAgora = fotos;
      var troca = function () {
        var m = midia(fotos); mt = m.length; fx.innerHTML = m.join(''); fx.scrollLeft = 0; pos.hidden = mt < 2; pos.textContent = '1 de ' + mt;
        retalhos(fx); var nv = $('.nomeia', fx); if (nv) borda(nv, false); fx.classList.remove('sai');
      };
      if (calmo) troca(); else { fx.classList.add('sai'); setTimeout(troca, 230); }
    }
    function atualiza(anim) {
      var o = opAtual(), v = p.ops[o][1], u, txt, bt;
      if (p.tiers) {
        u = p.tiers.reduce(function (a, x) { return qn >= x[0] ? x[1] : a; }, p.tiers[0][1]);
        txt = rs(u * qn) + (qn > 1 ? '<small>' + rs(u) + ' cada' + (u < p.tiers[0][1] ? ', economia de ' + rs((p.tiers[0][1] - u) * qn) : '') + '</small>' : '');
        bt = 'Adicionar ' + qn + (qn > 1 ? ' saquinhos' : ' saquinho') + ' por ' + rs(u * qn);
        $('[data-fn]', f).textContent = qn; $$('[data-fx]', f).forEach(function (li, k) { li.classList.toggle('on', u === p.tiers[k][1]); });
      } else if (p.itens) { txt = '<s>' + rs(deKit(id)) + '</s> ' + rs(v); bt = 'Adicionar o kit por ' + rs(v); }
      else { txt = v === null ? 'Sob consulta' : (p.apartir ? 'A partir de ' : '') + rs(v); bt = v === null || p.apartir ? 'Adicionar à lista' : 'Adicionar por ' + rs(v); }
      pr.innerHTML = txt; $('.bt', f).textContent = bt;
      if (anim && !calmo) { pr.classList.remove('troca'); void pr.offsetWidth; pr.classList.add('troca'); }
      var inc = p.opi ? p.opi[o] : p.inc; $('.f-inc', f).textContent = inc;
      var et = $('.etiqueta', f); if (et) et.hidden = !/nome/i.test(inc) || /sem nome/i.test(inc) || !!$('.nomeia', fx);
      if (E) {
        var z = E.tams[eb], k = 1.35, pa = $('.pano', f);
        pa.style.width = z[1] * k + 'px'; pa.style.height = z[2] * k + 'px';
        $('.pw', f).textContent = z[1] + ' cm'; $('.ph', f).textContent = z[2] + ' cm';
        $('.uso', f).innerHTML = '<strong>Fralda ' + z[0].toLowerCase() + ', linha ' + E.linhas[ea][0].toLowerCase() + '</strong>' + z[3] + '.';
      }
      galeria(fotosDe(o));
    }
    f.addEventListener('change', function (e) { if (e.target.name === 'ea') ea = +e.target.value; if (e.target.name === 'eb') eb = +e.target.value; atualiza(true); });
    f.addEventListener('click', function (e) { var b = e.target.closest('[data-fq]'); if (!b) return; qn = Math.max(1, Math.min(20, qn + +b.dataset.fq)); atualiza(true); });
    f.addEventListener('submit', function (e) { e.preventDefault(); junta(id, opAtual(), qn); folha.close(); });
    fx.addEventListener('scroll', function () { pos.textContent = Math.round(fx.scrollLeft / fx.clientWidth) + 1 + ' de ' + mt; }, { passive: true });
    atualiza(false); retalhos(folha); mostra(folha); if (viva && $('.nomeia', fx)) borda($('.nomeia', fx), true); folha.scrollTop = 0; mede('ver_produto', { item: p.nome });
  }

  // ---------- lista ----------
  var lista = le('lista_v3', []); if (!Array.isArray(lista)) lista = [];
  lista = lista.filter(function (i) { return i && D[i.id] && D[i.id].ops[i.op] && i.q > 0; });
  var qtdId = function (id) { return lista.reduce(function (s, i) { return s + (i.id === id ? i.q : 0); }, 0); };
  var unit = function (i) { var p = D[i.id], v = p.ops[i.op][1]; if (v === null || !p.tiers) return v; var n = qtdId(i.id); return p.tiers.reduce(function (a, x) { return n >= x[0] ? x[1] : a; }, v); };
  var total = function () { return lista.reduce(function (s, i) { return s + (unit(i) || 0) * i.q; }, 0); };
  var conta = function () { return lista.reduce(function (s, i) { return s + i.q; }, 0); };
  var consulta = function () { return lista.some(function (i) { return D[i.id].ops[i.op][1] === null || D[i.id].apartir; }); };
  var resumo = function () { return total() ? rs(total()) : 'Sob consulta'; };
  var extra = function () { return total() && consulta() ? 'mais ajustes a confirmar com a Sheila' : ''; };
  function salva() {
    guarda('lista_v3', lista);
    var n = conta(), b = $('[data-n]');
    b.hidden = $('.fita').hidden = !n; b.textContent = n;
    $('[data-fita-n]').textContent = n + (n > 1 ? ' peças' : ' peça'); $('[data-fita-total]').textContent = resumo();
  }
  function junta(id, op, n) {
    n = n || 1; var x = lista.filter(function (i) { return i.id === id && i.op === op; })[0];
    if (x) x.q += n; else lista.push({ id: id, op: op, q: n });
    salva(); avisa(D[id].nome + ' na lista'); mede('adicionar_lista', { produto: D[id].nome });
    var b = $('.abre-lista'); b.classList.remove('pula'); void b.offsetWidth; b.classList.add('pula');
    var m = $('[data-mais="' + id + '"]'); m.classList.add('ok'); setTimeout(function () { m.classList.remove('ok'); }, 900);
  }
  function juntaCombo(k) {
    C[k].forEach(function (i) { var x = lista.filter(function (l) { return l.id === i[0] && l.op === i[1]; })[0]; if (x) x.q++; else lista.push({ id: i[0], op: i[1], q: 1 }); });
    salva(); mede('adicionar_combo', { combo: k }); desenhaLista(); mostra(gaveta);
  }
  function desenhaLista() {
    if (!lista.length) {
      gaveta.innerHTML = X + '<div class="g-in"><h2 id="g-tit">Sua lista está vazia</h2><p>Escolha as peças no catálogo. Elas ficam guardadas aqui até você enviar o pedido.</p><button type="button" class="bt" data-fechar data-ir>Ver o catálogo</button></div>';
      return;
    }
    gaveta.innerHTML = X + '<div class="g-in"><h2 id="g-tit">Minha lista</h2><div class="g-nome"><span class="etiqueta"' + (nome.trim() ? '' : ' hidden') + '><canvas width="900" height="334" data-bordado></canvas></span><label for="g-nome">Nome para bordar</label><input id="g-nome" maxlength="16" autocomplete="off" placeholder="Ainda não sei"></div><ul class="g-itens">' +
      lista.map(function (i, k) {
        var p = D[i.id], o = p.ops[i.op];
        return '<li>' + (p.fotos[0] ? '<img src="' + R + 'img/v3/' + p.fotos[0] + '-m.webp" alt="">' : '<span class="g-sem"></span>') + '<div><strong>' + p.nome + '</strong>' + (o[0] ? '<small>' + o[0] + '</small>' : '') + '<small>' + (o[1] === null ? 'Sob consulta' : (p.apartir ? 'A partir de ' : '') + rs(unit(i)) + (p.tiers ? ' cada' : '')) + '</small></div>' +
          '<div class="qtd"><button type="button" data-q="-1" data-k="' + k + '" aria-label="Tirar um: ' + p.nome + '">–</button><span>' + i.q + '</span><button type="button" data-q="1" data-k="' + k + '" aria-label="Mais um: ' + p.nome + '">+</button></div></li>';
      }).join('') +
      '</ul>' + dicaKit() + dicaFaixa() + '<div class="g-pe"><div class="g-total"><span>Total das peças</span><strong>' + resumo() + '<small>' + extra() + '</small></strong></div><p>Fotos e bordados do site são ilustrativos: a Sheila envia a arte final para você aprovar antes do pedido. Frete você combina com ela. Enviar não gera cobrança.</p><button type="button" class="bt" data-enviar>' + ic('zap') + 'Enviar pedido no WhatsApp</button></div></div>';
    var n = $('#g-nome'); n.value = nome;
    n.addEventListener('input', function () { n.value = limpa(n.value); campo.value = n.value; escreve(n.value); $('.etiqueta', gaveta).hidden = !nome.trim(); });
    retalhos(gaveta);
  }
  gaveta.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.q) {
      var k = +b.dataset.k, q = b.dataset.q; lista[k].q += +q; if (lista[k].q < 1) lista.splice(k, 1);
      salva(); desenhaLista(); ($('[data-k="' + k + '"][data-q="' + q + '"]', gaveta) || $('button', gaveta)).focus();
    }
    if ('ir' in b.dataset) $('#catalogo').scrollIntoView();
    if ('enviar' in b.dataset) envia();
    if (b.dataset.kitTroca) { var kk = b.dataset.kitTroca;
      D[kk].itens.forEach(function (i) { var x = lista.filter(function (l) { return l.id === i; })[0]; if (x && --x.q < 1) lista.splice(lista.indexOf(x), 1); });
      var y = lista.filter(function (l) { return l.id === kk; })[0]; if (y) y.q++; else lista.push({ id: kk, op: 0, q: 1 });
      salva(); desenhaLista(); avisa(D[kk].nome + ' na lista'); mede('trocou_por_kit', { kit: D[kk].nome }); }
  });
  function envia() {
    var t = nome.trim(), L = ['Oi Sheila! Vim pelo site e montei minha lista' + (t ? ' para bordar o nome *' + t + '*' : '') + ':', ''];
    lista.forEach(function (i) { var p = D[i.id], o = p.ops[i.op]; L.push(i.q + 'x ' + p.nome + (o[0] ? ' (' + o[0] + ')' : '') + ': ' + (o[1] === null ? 'sob consulta' : (p.apartir ? 'a partir de ' : '') + rs(unit(i) * i.q) + (p.tiers && i.q > 1 ? ' (' + rs(unit(i)) + ' cada)' : ''))); });
    L.push('', 'Total das peças: ' + resumo() + (extra() ? ', ' + extra() : '') + ', sem frete');
    if (t) L.push('Linha que gostei: ' + Bordado.LINHAS[linha].nome);
    L.push('', 'Gostaria de ver as opções de temas para esses itens! Sei que as fotos do site são ilustrativas e quero aprovar a arte final antes do pedido.');
    mede('clique_whatsapp', { origem: 'finalizar_pedido', itens: conta() });
    window.open('https://wa.me/' + ZAP + '?text=' + encodeURIComponent(L.join('\n')), '_blank', 'noopener');
  }

  var ta;
  function avisa(t) { var a = $('.aviso'); a.textContent = t; a.classList.add('on'); clearTimeout(ta); ta = setTimeout(function () { a.classList.remove('on'); }, 1900); }

  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-abrir],[data-mais],[data-combo],[data-lista],[data-print],[data-play],[data-zap]'); if (!t) return;
    var d = t.dataset;
    if (d.abrir) { e.preventDefault(); abre(d.abrir); }
    else if (d.mais) { if (D[d.mais].ops.length > 1) abre(d.mais); else junta(d.mais, 0); }
    else if (d.combo) juntaCombo(d.combo);
    else if ('lista' in d) { desenhaLista(); mostra(gaveta); }
    else if (d.print) { var im = $('img', amp); im.src = d.print; im.alt = $('img', t).alt; mostra(amp); }
    else if ('play' in d) {
      var v = $('[data-filme]'), q = v.parentNode; q.classList.add('tocando'); v.controls = true;
      v.play().catch(function () { q.classList.remove('tocando'); });
      if (innerWidth < 761) v.scrollIntoView({ block: 'center', behavior: calmo ? 'auto' : 'smooth' });
      mede('assistiu_filme');
    }
    else if (d.zap) mede('clique_whatsapp', { origem: d.zap });
  });
  var fil = $('[data-filme]');
  if (fil) fil.addEventListener('ended', function () { fil.controls = false; fil.parentNode.classList.remove('tocando'); fil.load(); });

  salva();
  var velho = { 'fralda-luxo': 'fraldas', 'fralda-basica': 'fraldas', babador: 'babador-babita', babita: 'babador-babita' }, ha = velho[location.hash.slice(1)] || location.hash.slice(1);
  if (D[ha]) abre(ha);
})();
