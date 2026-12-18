/* Atelier Sheila Amorim, v3: nome bordado ao vivo, catálogo, lista e pedido pelo WhatsApp. */
(function () {
  'use strict';
  var D = JSON.parse(document.getElementById('dados').textContent), R = document.body.dataset.raiz, ZAP = '5522988241470';
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ic = function (n) { return $('#ic').content.querySelector('[data-i=' + n + ']').innerHTML; };
  var rs = function (v) { return 'R$ ' + v.toFixed(2).replace('.', ','); };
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
    retalhos(); ultimo = t;
    Bordado.bordar(palco, t, { linha: linha, animar: animar && !calmo, agulha: agulha });
  }
  function demonstra(i) {                         // até alguém escrever, o site borda nomes que já saíram do ateliê
    if (mexeu) return;
    Bordado.bordar(palco, NOMES[i][0], { linha: NOMES[i][1], animar: !calmo, agulha: agulha }).then(function () {
      if (!calmo && i < NOMES.length - 1) setTimeout(function () { demonstra(i + 1); }, 2300);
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
    if (navigator.share) navigator.share({ title: t, text: t, url: u }).catch(function () {});
    else navigator.clipboard.writeText(u).then(function () { avisa('Link copiado'); }, function () { window.prompt('Copie o link', u); });
  });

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
  $$('[data-filtro]').forEach(function (b) { b.addEventListener('click', function () { filtro = b.dataset.filtro; filtra(); }); });
  busca.addEventListener('input', function () { if (busca.value) filtro = ''; filtra(); });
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
  var X = '<button type="button" class="fechar" data-fechar aria-label="Fechar">' + ic('x') + '</button>';
  var valor = function (v) { return v === null ? 'Sob consulta' : rs(v); };

  function abre(id) {
    var p = D[id]; if (!p) return;
    var im = R + 'img/v3/';
    var m = (p.video ? ['<video muted loop playsinline ' + (calmo ? 'controls' : 'autoplay') + ' src="' + im + p.video + '.mp4" poster="' + im + p.video + '-capa.webp"></video>'] : [])
      .concat(p.fotos.map(function (f, i) { return '<img src="' + im + f + '.webp" alt="' + p.nome + ', foto ' + (i + 1) + '">'; }));
    if (!m.length) m = ['<span class="retalho"><canvas width="900" height="334" data-bordado></canvas></span>'];
    folha.innerHTML = X + '<div class="f-grade"><div class="f-midia"><div class="f-fotos" tabindex="0" aria-label="Fotos">' + m.join('') + '</div>' +
      (m.length > 1 ? '<span class="f-pos">1 de ' + m.length + '</span>' : '') + (p.ilus ? '<span class="ilus">Imagem ilustrativa</span>' : '') + '</div>' +
      '<form class="f-txt"><h2 id="f-nome">' + p.nome + '</h2><p class="f-preco">' + valor(p.ops[0][1]) + '</p><p>' + p.desc + '</p>' +
      (p.ops.length > 1 ? '<div class="f-ops" role="radiogroup" aria-label="Opções">' + p.ops.map(function (o, i) { return '<label><input type="radio" name="op" value="' + i + '"' + (i ? '' : ' checked') + '>' + o[0] + '</label>'; }).join('') + '</div>' : '') +
      '<dl>' + (p.med ? '<div><dt>Medida</dt><dd>' + p.med + '</dd></div>' : '') + '<div><dt>Inclui</dt><dd>' + p.inc + '</dd></div></dl>' +
      (nome.trim() && p.fotos.length ? '<span class="etiqueta"><canvas width="900" height="334" data-bordado></canvas></span>' : '') +
      '<button class="bt">Adicionar à lista</button></form></div>';
    var f = $('form', folha), fx = $('.f-fotos', folha), pos = $('.f-pos', folha);
    var op = function () { var r = $('[name=op]:checked', f); return r ? +r.value : 0; };
    f.addEventListener('change', function () { $('.f-preco', folha).textContent = valor(p.ops[op()][1]); });
    f.addEventListener('submit', function (e) { e.preventDefault(); junta(id, op()); folha.close(); });
    if (pos) fx.addEventListener('scroll', function () { pos.textContent = Math.round(fx.scrollLeft / fx.clientWidth) + 1 + ' de ' + m.length; }, { passive: true });
    retalhos(folha); mostra(folha); folha.scrollTop = 0; mede('ver_produto', { item: p.nome });
  }

  // ---------- lista ----------
  var lista = le('lista_v3', []); if (!Array.isArray(lista)) lista = [];
  lista = lista.filter(function (i) { return i && D[i.id] && D[i.id].ops[i.op] && i.q > 0; });
  var total = function () { return lista.reduce(function (s, i) { return s + (D[i.id].ops[i.op][1] || 0) * i.q; }, 0); };
  var conta = function () { return lista.reduce(function (s, i) { return s + i.q; }, 0); };
  var consulta = function () { return lista.some(function (i) { return D[i.id].ops[i.op][1] === null; }); };
  var resumo = function () { return total() ? rs(total()) : 'Sob consulta'; };
  var extra = function () { return total() && consulta() ? 'mais itens sob consulta' : ''; };
  function salva() {
    guarda('lista_v3', lista);
    var n = conta(), b = $('[data-n]');
    b.hidden = $('.fita').hidden = !n; b.textContent = n;
    $('[data-fita-n]').textContent = n + (n > 1 ? ' peças' : ' peça'); $('[data-fita-total]').textContent = resumo();
  }
  function junta(id, op) {
    var x = lista.filter(function (i) { return i.id === id && i.op === op; })[0];
    if (x) x.q++; else lista.push({ id: id, op: op, q: 1 });
    salva(); avisa(D[id].nome + ' na lista'); mede('adicionar_lista', { produto: D[id].nome });
    var b = $('.abre-lista'); b.classList.remove('pula'); void b.offsetWidth; b.classList.add('pula');
    var m = $('[data-mais="' + id + '"]'); m.classList.add('ok'); setTimeout(function () { m.classList.remove('ok'); }, 900);
  }
  function desenhaLista() {
    if (!lista.length) {
      gaveta.innerHTML = X + '<div class="g-in"><h2 id="g-tit">Sua lista está vazia</h2><p>Escolha as peças no catálogo. Elas ficam guardadas aqui até você enviar o pedido.</p><button type="button" class="bt" data-fechar data-ir>Ver o catálogo</button></div>';
      return;
    }
    gaveta.innerHTML = X + '<div class="g-in"><h2 id="g-tit">Minha lista</h2><div class="g-nome"><span class="etiqueta"' + (nome.trim() ? '' : ' hidden') + '><canvas width="900" height="334" data-bordado></canvas></span><label for="g-nome">Nome para bordar</label><input id="g-nome" maxlength="16" autocomplete="off" placeholder="Ainda não sei"></div><ul class="g-itens">' +
      lista.map(function (i, k) {
        var p = D[i.id], o = p.ops[i.op];
        return '<li>' + (p.fotos[0] ? '<img src="' + R + 'img/v3/' + p.fotos[0] + '-m.webp" alt="">' : '<span class="g-sem"></span>') + '<div><strong>' + p.nome + '</strong>' + (o[0] ? '<small>' + o[0] + '</small>' : '') + '<small>' + valor(o[1]) + '</small></div>' +
          '<div class="qtd"><button type="button" data-q="-1" data-k="' + k + '" aria-label="Tirar um: ' + p.nome + '">–</button><span>' + i.q + '</span><button type="button" data-q="1" data-k="' + k + '" aria-label="Mais um: ' + p.nome + '">+</button></div></li>';
      }).join('') +
      '</ul><div class="g-pe"><div class="g-total"><span>Total das peças</span><strong>' + resumo() + '<small>' + extra() + '</small></strong></div><p>Frete e desenho do bordado você combina com a Sheila. Enviar não gera cobrança.</p><button type="button" class="bt" data-enviar>' + ic('zap') + 'Enviar pedido no WhatsApp</button></div></div>';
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
  });
  function envia() {
    var t = nome.trim(), L = ['Oi Sheila! Vim pelo site e montei minha lista' + (t ? ' para bordar o nome *' + t + '*' : '') + ':', ''];
    lista.forEach(function (i) { var p = D[i.id], o = p.ops[i.op]; L.push(i.q + 'x ' + p.nome + (o[0] ? ' (' + o[0] + ')' : '') + ': ' + (o[1] === null ? 'sob consulta' : rs(o[1] * i.q))); });
    L.push('', 'Total das peças: ' + resumo() + (extra() ? ', ' + extra() : '') + ', sem frete');
    if (t) L.push('Linha que gostei: ' + Bordado.LINHAS[linha].nome);
    L.push('', 'Gostaria de ver as opções de temas para esses itens!');
    mede('clique_whatsapp', { origem: 'finalizar_pedido', itens: conta() });
    window.open('https://wa.me/' + ZAP + '?text=' + encodeURIComponent(L.join('\n')), '_blank', 'noopener');
  }

  var ta;
  function avisa(t) { var a = $('.aviso'); a.textContent = t; a.classList.add('on'); clearTimeout(ta); ta = setTimeout(function () { a.classList.remove('on'); }, 1900); }

  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-abrir],[data-mais],[data-lista],[data-print],[data-play],[data-zap]'); if (!t) return;
    var d = t.dataset;
    if (d.abrir) { e.preventDefault(); abre(d.abrir); }
    else if (d.mais) { if (D[d.mais].ops.length > 1) abre(d.mais); else junta(d.mais, 0); }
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

  // ---------- previsão de entrega ----------
  function uteis(n) { var d = new Date(); while (n) { d.setDate(d.getDate() + 1); if (d.getDay() % 6) n--; } return d; }
  var a = uteis(20), b = uteis(30), M = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
  $('[data-prazo]').textContent = 'entre ' + a.getDate() + (a.getMonth() === b.getMonth() ? '' : ' de ' + M[a.getMonth()]) + ' e ' + b.getDate() + ' de ' + M[b.getMonth()];

  salva();
  if (D[location.hash.slice(1)]) abre(location.hash.slice(1));
})();
