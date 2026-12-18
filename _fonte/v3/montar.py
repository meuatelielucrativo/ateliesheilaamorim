# Gera index.html e as 6 páginas de categoria da v3 a partir de um só catálogo.
# Para mudar produto, preço ou texto: edite aqui e rode  python _fonte/v3/montar.py
import json, html, re
V = 'v3c'
ZAP = '5522988241470'
CATS = [('banho', 'Banho', 'Toalha de banho de bebê com capuz bordada', 'Banho com o nome bordado.', 'Toalhas e roupões de bebê com capuz, bordados com nome e tema.'),
        ('soninho', 'Soninho', 'Manta e cueiro de bebê personalizados', 'Soninho quentinho, com a cara da família.', 'Mantas e cueiros de bebê bordados com nome e tema.'),
        ('fraldas', 'Fraldas', 'Fraldas de boca bordadas com nome', 'Fraldas de boca, ombro e passeio.', 'Fraldas de boca, ombro e passeio bordadas, nas linhas básica e luxo.'),
        ('acessorios', 'Naninhas e mimos', 'Naninha e babador bordados com nome', 'Os mimos que completam o enxoval.', 'Naninhas, babadores, toucas, tags e toalhas de batismo com o nome bordado.'),
        ('organizacao', 'Organização', 'Necessaire e trocador de bebê personalizados', 'A mala do bebê, organizada e com nome.', 'Trocador, porta-documentos, necessaire e saquinhos bordados com nome.'),
        ('escolar', 'Escola', 'Kit escolar bordado com nome', 'Volta às aulas sem perder nada.', 'Toalhinhas, estojos e kits escolares bordados com o nome da criança.')]
# id, nome, categoria, fotos, opções [(rótulo, preço)], descrição, medidas, o que inclui
P = [
 ('toalha-fralda', 'Toalha fralda', 'banho', ['toalha-fralda-1', 'toalha-fralda-2', 'toalha-fralda-3'], [('', 150)], 'Capuz tradicional com bordado e costuras embutidos: nada encosta na cabecinha do bebê. Tecido Mabber ou Valetex.', '80 x 80 cm', 'Nome e tema bordados'),
 ('naninha', 'Naninha', 'acessorios', ['naninha-1', 'naninha-2', 'naninha-3', 'naninha-4'], [('', 110)], 'O companheiro de todas as sonecas. Soft ou plush antialérgico, forrado com malha 100% algodão.', 'Paninho de 40 x 40 cm', 'Nome bordado'),
 ('fralda-luxo', 'Fralda linha luxo', 'fraldas', ['fralda-luxo-1', 'fralda-luxo-2'], [('Boca, 35 x 50 cm', 55), ('Ombro, 35 x 80 cm', 75), ('Passeio, 80 x 80 cm', 90)], 'Acabamento em bainha, com barrado de tecido e aviamentos. Macia e de ótima absorção.', '', 'Nome e tema bordados'),
 ('manta', 'Manta pipoquinha', 'soninho', ['manta-1'], [('', 180)], 'Toque aveludado, supermacia, quentinha e antialérgica. Consulte as cores disponíveis.', '90 x 110 cm', 'Nome e tema bordados'),
 ('trocador', 'Trocador portátil', 'organizacao', ['trocador-1'], [('', 120)], 'Forro impermeável e fechamento em velcro. Dobra e vai na bolsa para qualquer passeio.', '50 x 60 cm aberto', 'Nome e tema bordados'),
 ('toalha-ludica', 'Toalha lúdica', 'banho', ['toalha-ludica-1', 'toalha-ludica-2'], [('', 150)], 'O capuz vira bichinho. Costura em overlock com viés de tecido.', '70 x 115 cm', 'Bichinho bordado. O nome é cobrado à parte: consulte o valor'),
 ('fralda-basica', 'Fralda linha básica', 'fraldas', ['fralda-basica-1', 'fralda-basica-2'], [('Boca, 35 x 50 cm', 40), ('Ombro, 35 x 80 cm', 50), ('Passeio, 80 x 80 cm', 60)], 'Acabamento em picueta, o famoso crochê da vovó. Macia e de ótima absorção.', '', 'Nome e tema bordados'),
 ('necessaire', 'Necessaire porta-fralda', 'organizacao', ['necessaire-1', 'necessaire-2'], [('', 95)], 'Para fraldas, pomadas e itens de higiene, sempre à mão.', '', 'Nome e tema bordados'),
 ('cueiro', 'Cueiro de flanela', 'soninho', ['cueiro-1', 'cueiro-2'], [('', 130)], 'Moletom Mabber com avesso aveludado, ideal para o charutinho. Acabamento em picueta ou pompom.', '90 x 90 cm', 'Nome e tema bordados'),
 ('toalhinha', 'Toalhinha escolar', 'escolar', ['toalhinha-1', 'toalhinha-2'], [('', 35)], 'Indispensável na lancheira. Toalha Döhler, com várias cores para escolher.', '', 'Nome bordado'),
 ('babita', 'Babita', 'fraldas', ['babita-1'], [('', 40)], 'Cantos arredondados e viés de tecido. Prendedor de chupeta opcional: consulte o valor.', '35 x 35 cm', 'Nome e tema bordados'),
 ('porta-documentos', 'Porta-documentos', 'organizacao', [], [('', 160)], 'Para a caderneta de vacinação, em material sintético e com bolsos internos. A Sheila envia as fotos dos modelos pelo WhatsApp.', '27 x 21 cm fechado', 'Nome e tema bordados'),
 ('roupao', 'Roupão infantil', 'banho', ['roupao-1'], [('Tamanho 1', 160), ('Tamanho 2', 160), ('Tamanho 4', 160), ('Tamanho 6', 160)], 'Com capuz. Perfeito para a saída do banho ou da natação.', '', 'Bordado incluso'),
 ('babador', 'Babador', 'acessorios', ['babador-1', 'babador-2'], [('', 35)], 'Forro atoalhado. Consulte os modelos disponíveis.', '', 'Nome bordado'),
 ('batismo', 'Toalha de batismo', 'acessorios', ['batismo-1'], [('', 45)], 'Para guardar como lembrança de um dia especial.', '', 'Nome e tema bordados'),
 ('saquinho', 'Saquinho impermeável', 'organizacao', ['saquinho-1'], [('', 95)], 'Tecido com forro impermeável, para mochilas e viagens.', '30 x 40 cm', 'Nome e tema bordados'),
 ('higiene', 'Kit higiene bucal', 'escolar', ['higiene-1'], [('Tradicional, 25 x 20 cm', 70), ('Dentinho, 12,5 x 25 cm', 70)], 'Impermeável e com zíper. O tradicional tem bolso transparente; o dentinho tem formato de dente.', '', 'Nome bordado'),
 ('toalha-simples', 'Toalha de banho simples', 'banho', ['toalha-simples-1'], [('', 90)], 'Sem capuz, prática para o dia a dia. Viés de tecido e cantos arredondados.', '70 x 140 cm', 'Nome e tema bordados'),
 ('touquinha', 'Touquinha RN', 'acessorios', ['touca-1'], [('', 45)], 'Soft antialérgico branco, confortável para recém-nascidos.', 'Tamanho RN', 'Nome bordado'),
 ('organizador', 'Organizador transparente', 'organizacao', ['organizador-1'], [('', 75)], 'Plástico transparente com zíper, para separar as trocas na saída da maternidade.', '30 x 35 cm', 'Nome e tema bordados'),
 ('tag', 'Tag chaveirinho', 'acessorios', ['tag-1', 'tag-2'], [('', 15)], 'Para identificar bolsas, malas e mochilas.', '', 'Nome bordado'),
 ('estojo', 'Estojo escolar', 'escolar', ['estojo-1'], [('', None)], 'Box ou simples, em tecido estruturado e fácil de limpar.', '', 'Nome bordado'),
 ('kit-saquinhos', 'Kit roupa limpa e suja', 'escolar', ['kit-saquinhos-1'], [('', None)], 'Saquinhos impermeáveis para separar a roupa limpa da suja.', '', 'Nome bordado'),
]
VIDEO = {'naninha': 'naninha', 'trocador': 'trocador'}
ILUSTRATIVA = {'touquinha'}
DEPO = [(7, 'Chegou! Tudo tão lindo, feito com tanto cuidado. Amei!'), (5, 'Acabei de receber as toalhas. Adorei! Trabalho impecável como sempre, carinho em cada detalhe!'), (4, 'Linda demais, excelente qualidade!'),
        (6, 'Que perfeição! Amei. Eu, meu papai e minha mamãe agradecemos.'), (2, 'Como sempre, você arrasa!'), (1, 'Print de cliente sobre o kit da Isabel'), (8, 'Mensagens de clientes no Instagram')]
e = html.escape
rs = lambda v: ('R$ %.2f' % v).replace('.', ',')
def preco(o):
    v = [x for _, x in o if x is not None]
    return 'Sob consulta' if not v else ('' if min(v) == max(v) else 'a partir de ') + rs(min(v))
I = {
 'zap': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15L2 22l5.1-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200Zm4.600-6.100c-.3-.1-1.500-.7-1.700-.8s-.4-.1-.6.100-.6.800-.8 1-.3.200-.5.100a6.800 6.800 0 0 1-3.400-3c-.3-.4.3-.4.700-1.300.1-.2 0-.3 0-.4l-.8-1.900c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3c-.2.300-.9.900-.9 2.200s1 2.600 1.100 2.700a9.800 9.800 0 0 0 3.800 3.400c1.400.600 2 .600 2.700.500.400 0 1.500-.600 1.700-1.200s.200-1.100.100-1.200-.2-.200-.500-.300Z"/></svg>',
 'mais': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.400" stroke-linecap="round"/></svg>',
 'lista': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1.200 12H6.200L5 8Zm3.500 0V7a3.500 3.500 0 0 1 7 0v1" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linejoin="round" stroke-linecap="round"/></svg>',
 'busca': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13Zm5-1.500L20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 'x': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/></svg>',
 'play': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.500v13l11-6.500-11-6.500Z" fill="currentColor"/></svg>',
 'agulha': '<svg viewBox="0 0 20 120" aria-hidden="true"><defs><linearGradient id="ag"><stop offset="0" stop-color="#8b92a6"/><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#7c8398"/></linearGradient></defs><path d="M7 0h6v92l-3 28-3-28V0Z" fill="url(#ag)"/><ellipse cx="10" cy="98" rx="1" ry="5" fill="#333b5c"/></svg>'}
def zap(txt, rot, cls='bt', orig='link'):
    from urllib.parse import quote
    return f'<a class="{cls}" href="https://wa.me/{ZAP}?text={quote(txt)}" target="_blank" rel="noopener" data-zap="{orig}">{I["zap"]}{rot}</a>'
LINHAS = [('marinho', 'Azul-marinho', '#1E295C'), ('rosa', 'Rosa', '#D6547C'), ('ouro', 'Dourado', '#BE8622'), ('verde', 'Verde', '#3E7658'), ('cafe', 'Marrom', '#7A4C2E')]
def campo(r):
    s = ''.join(f'<label style="--c:{c}"><input type="radio" name="linha" value="{i}"{" checked" if i == "marinho" else ""}><span>{n}</span></label>' for i, n, c in LINHAS)
    return f'''<form class="campo" data-nome-form>
          <label class="campo-rot" for="nome">Nome do bebê</label>
          <input id="nome" name="nome" type="text" maxlength="16" autocomplete="off" autocapitalize="words" spellcheck="false" enterkeyhint="done" placeholder="Escreva aqui">
          <fieldset class="linhas"><legend>Cor da linha</legend>{s}</fieldset>
        </form>'''
def card(p, r, prioridade):
    pid, nome, cat, fotos, ops, *_ = p
    if pid in VIDEO:
        m = f'<video muted loop playsinline preload="none" poster="{r}img/v3/{VIDEO[pid]}-capa.webp" data-src="{r}img/v3/{VIDEO[pid]}.mp4" aria-label="{e(nome)} em vídeo"></video>'
    elif fotos:
        f = f'{r}img/v3/{fotos[0]}'
        m = f'<img src="{f}-m.webp" srcset="{f}-m.webp 420w, {f}.webp 720w" sizes="(max-width:700px) 46vw, 23vw" width="420" height="560" alt="{e(nome)}" {"" if prioridade else "loading=lazy "}decoding="async">'
    else:
        m = '<span class="retalho"><canvas width="900" height="334" data-bordado aria-hidden="true"></canvas></span>'
    il = '<span class="ilus">Imagem ilustrativa</span>' if pid in ILUSTRATIVA else ''
    return f'''<li class="peca" data-id="{pid}" data-cat="{cat}">
          <a href="#{pid}" class="peca-foto" data-abrir="{pid}" aria-label="Ver {e(nome)}">{m}{il}</a>
          <button type="button" class="peca-mais" data-mais="{pid}" aria-label="Adicionar {e(nome)} à lista">{I["mais"]}</button>
          <h3>{e(nome)}</h3><p class="preco">{preco(ops)}</p>
        </li>'''

def pagina(cat=None):
    r = '../' if cat else ''
    C = next((c for c in CATS if c[0] == cat), None)
    tit = f'{C[2]} | Atelier Sheila Amorim' if C else 'Atelier Sheila Amorim: enxoval de bebê bordado com o nome'
    desc = f'{C[4]} Feito sob encomenda, com envio para todo o Brasil.' if C else 'Escreva o nome do bebê e veja o bordado aparecer. Toalhas, fraldas, naninhas e mantas com o nome, feitas sob encomenda e enviadas para todo o Brasil.'
    url = 'https://ateliersheilaamorim.com.br/' + (f'paginas-produtos/{cat}' if cat else '')
    ini = '/' if cat else '#topo'
    chips = ''.join(f'<button type="button" data-filtro="{c[0]}" aria-pressed="{"true" if c[0] == cat else "false"}">{c[1]}</button>' for c in CATS)
    ordem = sorted(P, key=lambda p: p[2] != cat) if cat else P
    cards = '\n        '.join(card(p, r, i < 4 and bool(cat)) for i, p in enumerate(ordem))
    dados = {p[0]: dict(nome=p[1], cat=p[2], fotos=p[3], ops=p[4], desc=p[5], med=p[6], inc=p[7], video=VIDEO.get(p[0]), ilus=p[0] in ILUSTRATIVA) for p in P}
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "LocalBusiness", "name": "Atelier Sheila Amorim", "description": "Enxoval de bebê personalizado e bordado.", "image": "https://ateliersheilaamorim.com.br/img/sheila.jpg", "url": "https://ateliersheilaamorim.com.br/", "telephone": "+5522988241470", "sameAs": ["https://instagram.com/ateliersheilaamorim"]},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": p[1], "description": p[5], **({"image": f"https://ateliersheilaamorim.com.br/img/v3/{p[3][0]}.webp"} if p[3] else {}), "offers": {"@type": "AggregateOffer", "priceCurrency": "BRL", "lowPrice": min(v for _, v in p[4]), "highPrice": max(v for _, v in p[4]), "offerCount": len(p[4])}}} for i, p in enumerate(q for q in P if q[4][0][1] and (not cat or q[2] == cat))]}]}
    palco = f'<canvas width="1400" height="520" data-bordado="palco" role="img" aria-label="Nome bordado na fralda"></canvas><span class="agulha">{I["agulha"]}</span>'
    if cat:
        topo = f'''<section class="abre" id="topo">
      <div class="abre-txt"><h1>{e(C[3])}</h1><p>{e(C[4])}</p>{campo(r)}</div>
      <div class="retalho retalho-g">{palco}</div>
    </section>'''
    else:
        topo = f'''<section class="hero" id="topo">
      <div class="hero-foto"><img src="{r}img/v3/hero.webp" width="900" height="1200" alt="Fralda branca com barquinhos bordados e barrado de renda, ao lado de margaridas amarelas" fetchpriority="high">
        <div class="palco">{palco}</div></div>
      <div class="hero-txt">
        <h1><span>Escreva o nome.</span> <span>A gente borda.</span></h1>
        <p class="hero-sub">Enxoval feito sob encomenda pela Sheila, com o nome do seu bebê em cada peça.</p>
        {campo(r)}
        <div class="hero-acoes"><a class="bt" href="#catalogo" data-cta>Escolher as peças</a>
        <button type="button" class="bt-txt" data-compartilhar hidden>Mandar para a família</button></div>
        <p class="nota">Simulação sobre uma peça real do ateliê. A letra e a cor você confirma com a Sheila.</p>
      </div>
    </section>'''
    meio = '' if cat else f'''
    <section class="filme" id="filme">
      <div class="filme-in">
        <div class="filme-quadro"><video playsinline preload="none" poster="img/v3/filme.webp" data-filme><source src="img/v3/filme.mp4" type="video/mp4"></video>
          <button type="button" class="filme-play" data-play aria-label="Assistir ao filme com som, 51 segundos">{I["play"]}</button></div>
        <div class="filme-txt"><h2>O nome dele chegou antes.</h2>
          <p>Antes de conhecer o rostinho, você já sabe o nome. Em 51 segundos, veja o kit do Bento, feito no ateliê.</p>
          <button type="button" class="bt bt-claro" data-play>{I["play"]}Assistir com som</button>
          <p class="filme-kit">No filme: <a href="#necessaire" data-abrir="necessaire">necessaire</a> e <a href="#trocador" data-abrir="trocador">trocador</a> da linha Organização.</p></div>
      </div>
    </section>
    <section class="vozes" id="feedbacks"><h2>Quem recebeu, conta.</h2>
      <ul class="prints" tabindex="0" aria-label="Depoimentos de clientes">{"".join(f'<li><button type="button" data-print="img/depoimentos/dep-{n}.webp"><img src="img/depoimentos/dep-{n}.webp" alt="{e(t)}" loading="lazy"></button></li>' for n, t in DEPO)}</ul>
    </section>'''
    atelie = '' if cat else f'''
    <section class="atelie" id="atelier"><img src="img/v3/sheila.webp" width="640" height="640" alt="Sheila Amorim sorrindo ao lado da máquina de bordar, com uma parede de linhas coloridas" loading="lazy">
      <div><h2>Oi, eu sou a Sheila.</h2><p>Neta de costureira, cresci com o som da máquina. Em 2017 descobri o bordado eletrônico, e o que era curiosidade virou amor e profissão.</p><p>Faço cada peça sob encomenda, com atenção a cada detalhe. E quem responde o WhatsApp também sou eu.</p>
      {zap("Oi Sheila! Vim pelo site e quero saber mais sobre o enxoval personalizado.", "Conversar com a Sheila", "bt bt-claro", "atelie")}</div></section>'''
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(tit)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><meta name="theme-color" content="#FFFFFF">
  <meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Atelier Sheila Amorim"><meta property="og:title" content="{e(tit)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="https://ateliersheilaamorim.com.br/img/v3/compartilhar.jpg"><meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{r}img/v3/sa.webp"><link rel="preload" href="{r}fonts/gabarito.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}fonts/lobster.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{r}css/site.css?{V}">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body data-raiz="{r}" data-cat="{cat or ''}">
  <a class="pular" href="#catalogo">Ir para o catálogo</a>
  <header class="barra"><a class="marca" href="{ini}"><img src="{r}img/v3/sa.webp" alt="" width="26" height="35">Atelier Sheila Amorim</a>
    <nav aria-label="Principal"><a href="#catalogo">Catálogo</a><a href="{'/' if cat else ''}#filme">Filme</a><a href="#como-pedir">Como pedir</a><a href="{'/' if cat else ''}#atelier">A Sheila</a></nav>
    <button type="button" class="abre-lista" data-lista>{I["lista"]}<span>Minha lista</span><b data-n hidden>0</b></button></header>
  <main>
    {topo}
    <section class="catalogo" id="catalogo">
      <div class="cat-topo"><h2 data-titulo>O que vamos bordar primeiro?</h2>
        <label class="busca">{I["busca"]}<span class="so-leitor">Buscar peça</span><input type="search" placeholder="Buscar peça" data-busca></label></div>
      <div class="filtros" role="group" aria-label="Filtrar por categoria"><button type="button" data-filtro="" aria-pressed="{"false" if cat else "true"}">Tudo</button>{chips}</div>
      <ul class="pecas">
        {cards}
        <li class="desenho"><h3>E o desenho?</h3><p>Monte a lista e a Sheila envia pelo WhatsApp as fotos dos bordados que combinam com ela.</p></li>
      </ul>
      <p class="vazio" data-vazio hidden>Nenhuma peça com esse nome. <button type="button" class="bt-txt" data-limpar>Ver todas as peças</button></p>
    </section>{meio}
    <section class="pedir" id="como-pedir"><h2>Do nome à sua porta</h2>
      <ol><li><h3>Monte a lista</h3><p>Escolha as peças e envie. Ela chega pronta no WhatsApp da Sheila.</p></li>
        <li><h3>Escolha o desenho</h3><p>A Sheila manda as fotos dos bordados e vocês acertam tema, letra e cores.</p></li>
        <li><h3>Pague o sinal</h3><p>50% para começar, no Pix ou cartão. O restante só no envio.</p></li>
        <li><h3>Receba em casa</h3><p>Correios ou transportadora, para todo o Brasil e exterior. O frete é calculado na conversa.</p></li></ol>
      <p class="prazo"><span>Pagando o sinal hoje, a previsão é ficar pronto</span> <strong data-prazo>de 20 a 30 dias úteis</strong> <small>São 20 a 30 dias úteis de produção, sem contar feriados. Tem data marcada? Avise no pedido.</small></p>
      <div class="duvidas"><details><summary>O bordado do nome está incluído?</summary><p>Sim, no valor de cada peça. A exceção é a toalha lúdica, em que o nome é cobrado à parte.</p></details>
        <details><summary>Posso encomendar para presente?</summary><p>Pode. Avise a Sheila na conversa e informe o endereço de quem vai receber.</p></details>
        <details><summary>Vocês bordam uniformes ou logos de empresa?</summary><p>Não. O ateliê faz somente enxoval e peças infantis personalizadas.</p></details></div>
    </section>{atelie}
  </main>
  <footer class="rodape"><p class="rod-marca">Atelier Sheila Amorim</p><p>Tijuca, Rio de Janeiro</p><p>{zap("Oi Sheila! Vim pelo site e quero saber mais sobre o enxoval personalizado.", "(22) 98824-1470", "rod-link", "rodape")} <a class="rod-link" href="https://instagram.com/ateliersheilaamorim" target="_blank" rel="noopener">@ateliersheilaamorim</a></p></footer>
  <button type="button" class="fita" data-lista hidden><span data-fita-n></span><strong data-fita-total></strong><span class="fita-ver">Ver lista</span></button>
  <dialog class="folha" id="folha" aria-labelledby="f-nome"></dialog>
  <dialog class="folha gaveta" id="gaveta" aria-labelledby="g-tit"></dialog>
  <dialog class="ampliar" id="ampliar" aria-label="Depoimento ampliado"><button type="button" class="fechar" data-fechar aria-label="Fechar">{I["x"]}</button><img alt=""></dialog>
  <div class="aviso" role="status" aria-live="polite"></div>
  <template id="ic">{''.join(f'<i data-i="{k}">{v}</i>' for k, v in I.items() if k in ("zap", "mais", "x"))}</template>
  <script type="application/json" id="dados">{json.dumps(dados, ensure_ascii=False)}</script>
  <script src="{r}js/bordado.js?{V}"></script><script src="{r}js/site.js?{V}"></script>
</body>
</html>
'''
open('index.html', 'w', encoding='utf-8', newline='\n').write(pagina())
for c in CATS: open(f'paginas-produtos/{c[0]}.html', 'w', encoding='utf-8', newline='\n').write(pagina(c[0]))
print(len(P), 'peças;', 1 + len(CATS), 'páginas')
