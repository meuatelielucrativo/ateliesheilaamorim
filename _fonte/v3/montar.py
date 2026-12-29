# Gera index.html e as 6 páginas de categoria da v3 a partir de um só catálogo.
# Para mudar produto, preço ou texto: edite aqui e rode  python _fonte/v3/montar.py
import json, html, re
from urllib.parse import quote
V = 'v8c'
ZAP = '5522988241470'
CATS = [('banho', 'Banho', 'Toalha de bebê com capuz e roupão bordados com nome', 'Banho com o nome bordado.', 'Toalhas com capuz, roupões e toalha de batismo bordados com nome e tema.'),
        ('dia-a-dia', 'Dia a dia', 'Fralda de boca, naninha e manta de bebê bordadas com nome', 'O que o bebê usa todos os dias.', 'Fraldas de boca, babadores, naninhas, mantas, cueiros e touquinha bordados com nome e tema.'),
        ('passeio-e-maternidade', 'Passeio e maternidade', 'Kit passeio, porta-fraldas e trocador de bebê personalizados', 'A mala do bebê, organizada e com nome.', 'Kit passeio com porta-fraldas, trocador e necessaire no mesmo tema, mais porta-documentos e saquinho impermeável, tudo bordado com nome.'),
        ('escolar', 'Escola', 'Kit escolar bordado com nome', 'Volta às aulas sem perder nada.', 'Toalhinhas, kits de higiene, estojos, saquinhos e tags bordados com o nome da criança.')]
# id, nome, categoria, fotos, opções [(rótulo, preço)], descrição, medidas, o que inclui
P = [
 ('toalha-fralda', 'Toalha fralda', 'banho', ['toalha-fralda-4', 'toalha-fralda-2', 'toalha-fralda-5', 'toalha-fralda-1', 'toalha-fralda-3'], [('', 160)], 'Tecido tipo fralda, 100% algodão, com capuz. O bordado e as costuras do capuz são embutidos: nada encosta na cabecinha do bebê.', '80 x 80 cm', 'Tema e nome bordados, ou só o tema'),
 ('naninha', 'Naninha', 'dia-a-dia', ['naninha-1', 'naninha-2', 'naninha-3', 'naninha-4'], [('', 110)], 'O companheiro de todas as sonecas. Soft ou plush antialérgico, forrado com malha 100% algodão.', 'Paninho de 40 x 40 cm', 'Nome bordado'),
 ('fraldas', 'Fralda de boca, ombro e passeio', 'dia-a-dia', ['fralda-luxo-1', 'fralda-luxo-3', 'fralda-luxo-2', 'fralda-basica-3', 'fralda-basica-1', 'fralda-basica-4', 'fralda-basica-2'], [('Linha básica, de boca', 45), ('Linha básica, de ombro', 55), ('Linha básica, de passeio', 70), ('Linha luxo, de boca', 55), ('Linha luxo, de ombro', 75), ('Linha luxo, de passeio', 90)], 'Na linha básica, acabamento em picueta, o famoso crochê da vovó. Na linha luxo, bainha com barrado de tecido e aviamentos. Macias e de ótima absorção.', 'Boca 35 x 50 cm, ombro 35 x 80 cm, passeio 80 x 80 cm', 'Nome e tema bordados'),
 ('kit-passeio', 'Kit passeio', 'passeio-e-maternidade', ['kit-passeio-1', 'kit-passeio-2'], [('Porta-fraldas slim, trocador slim e necessaire básica', 390)], 'As três peças da bolsa do bebê, no mesmo tema e com o mesmo nome bordado: porta-fraldas slim, trocador slim e necessaire básica.', '', 'Nome e tema bordados nas 3 peças'),
 ('manta', 'Manta pipoquinha', 'dia-a-dia', ['manta-1'], [('', 190)], 'Tecido antialérgico de toque aveludado, supermacio e quentinho. Consulte as cores disponíveis.', '100 x 150 cm', 'Nome e tema bordados'),
 ('toalha-simples', 'Toalha de banho simples', 'banho', ['toalha-simples-2', 'toalha-simples-1'], [('', 90)], 'Atoalhado 100% algodão, sem capuz, prática para o dia a dia. Viés de tecido e cantos arredondados.', '70 x 140 cm', 'Nome e tema bordados'),
 ('manta-baby', 'Manta baby', 'dia-a-dia', ['manta-baby-1'], [('', 160)], 'Plush antialérgico, macia e quentinha, do berço ao carrinho.', '90 x 110 cm', 'Nome e tema bordados'),
 ('porta-fraldas', 'Porta-fraldas slim', 'passeio-e-maternidade', ['porta-fraldas-1'], [('', 200)], 'Guarda as fraldas organizadas numa capa fina, que cabe em qualquer bolsa. Fecha com botões de pressão.', '', 'Nome e tema bordados'),
 ('cueiro', 'Cueiro de flanela', 'dia-a-dia', ['cueiro-3', 'cueiro-2'], [('', 130)], 'Flanela macia, ideal para o charutinho, com acabamento em pompom.', '90 x 90 cm', 'Nome e tema bordados'),
 ('trocador', 'Trocador slim', 'passeio-e-maternidade', ['trocador-slim-1'], [('', 130)], 'Abre para trocar o bebê fora de casa e fecha fininho, do tamanho de uma carteira, para ir em qualquer bolsa. Fecha com botão de pressão.', '', 'Nome e tema bordados'),
 ('necessaire', 'Necessaire básica', 'passeio-e-maternidade', ['necessaire-3', 'necessaire-1', 'necessaire-2'], [('', 100)], 'Com zíper, para pomadas, lenços e itens de higiene, sempre à mão. Serve para o bebê e para a mãe.', '', 'Nome e tema bordados'),
 ('toalhinha', 'Toalhinha escolar', 'escolar', ['toalhinha-1', 'toalhinha-2'], [('', 35)], 'Indispensável na lancheira. Toalha Döhler, com várias cores para escolher.', '', 'Nome e tema bordados'),
 ('babador-babita', 'Babador e babita', 'dia-a-dia', ['babador-1', 'babita-1', 'babador-2'], [('Babador', 35), ('Babita, 35 x 35 cm', 40)], 'O babador tem forro atoalhado. A babita tem cantos arredondados e viés de tecido, com prendedor de chupeta opcional: consulte o valor.', '', 'Nome bordado'),
 ('roupao', 'Roupão infantil', 'banho', ['roupao-2', 'roupao-1'], [('Tamanho 1', 170), ('Tamanho 2', 170), ('Tamanho 4', 170)], 'Atoalhado 100% algodão, com capuz. Perfeito para a saída do banho ou da natação.', '', 'Nome e tema bordados'),
 ('toalha-ludica', 'Toalha lúdica', 'banho', ['toalha-ludica-2', 'toalha-ludica-1'], [('', 180)], 'O capuz vira bichinho, e você escolhe qual. O nome é bordado na lateral ou nas costas da toalha. Costura em overlock com viés de tecido.', '70 x 120 cm', 'Capuz de bichinho à escolha, nome e tema bordados'),
 ('kit-saquinhos', 'Saquinho organizador', 'escolar', ['kit-saquinhos-1'], [('Roupa limpa e suja, para escola e creche', 110), ('Troca de roupa da maternidade, numerados', 110)], 'Impermeável, para separar a roupa limpa da suja na mochila da escola ou da creche, ou as trocas da maternidade, numeradas. Quanto mais saquinhos, menor o preço de cada um.', '', 'Nome bordado'),
 ('porta-documentos', 'Porta-documentos', 'passeio-e-maternidade', [], [('', 160)], 'Para a caderneta de vacinação, em material sintético e com bolsos internos. A Sheila envia as fotos dos modelos pelo WhatsApp.', '27 x 21 cm fechado', 'Nome e tema bordados'),
 ('saquinho', 'Saquinho impermeável', 'passeio-e-maternidade', ['saquinho-1'], [('', 95)], 'Tecido com forro impermeável, para mochilas e viagens.', '30 x 40 cm', 'Nome e tema bordados'),
 ('higiene', 'Kit higiene bucal', 'escolar', ['higiene-1'], [('Tradicional, 25 x 20 cm', 70), ('Dentinho, 12,5 x 25 cm', 70)], 'Impermeável e com zíper. O tradicional tem bolso transparente; o dentinho tem formato de dente.', '', 'Nome bordado'),
 ('batismo', 'Toalha de batismo', 'banho', ['batismo-1'], [('', 45)], 'Para guardar como lembrança de um dia especial.', '', 'Nome e tema bordados'),
 ('touquinha', 'Touquinha RN', 'dia-a-dia', ['touca-1'], [('', 45)], 'Soft antialérgico branco, confortável para recém-nascidos.', 'Tamanho RN', 'Nome bordado'),
 ('tag', 'Tag chaveirinho', 'escolar', ['tag-1', 'tag-2'], [('', 15)], 'Para identificar bolsas, malas e mochilas.', '', 'Nome bordado'),
 ('estojo', 'Estojo escolar', 'escolar', ['estojo-2', 'estojo-3', 'estojo-4', 'estojo-5'], [('', 65)], 'Box ou simples, em tecido estruturado e fácil de limpar. O valor final depende do tamanho.', '', 'Nome bordado'),
]
VIDEO = {'naninha': 'naninha'}
# kits: peças que entram no kit (o preço do kit fica em P; o "de" é a soma das peças)
KITS = {'kit-passeio': ['porta-fraldas', 'trocador', 'necessaire']}
ILUSTRATIVA = {'touquinha', 'kit-passeio', 'manta-baby'}
# preço por quantidade: (a partir de quantas unidades, preço de cada uma)
TIERS = {'kit-saquinhos': [(1, 110), (2, 100), (3, 90)]}
APARTIR = {'estojo'}
# fotos e o que inclui, por opção
OPS_FOTOS = {'babador-babita': [['babador-1'], ['babita-1', 'babador-2']]}
OPS_INC = {'babador-babita': ['Tema aplicado. O babador não leva nome', 'Nome bordado']}
# seletor em dois passos: linha (com miniatura do acabamento) e tamanho (com o pano em proporção). Opção = linha * nº de tamanhos + tamanho
EIXOS = {'fraldas': {'ini': 1,
  'linhas': [('Básica', 'Acabamento em picueta, o crochê da vovó', 'fralda-basica-1', '50% 100%'), ('Luxo', 'Barrado de tecido e aviamentos', 'fralda-luxo-1', '50% 100%')],
  'tams': [('De boca', 35, 50, 'Para o colo e as mamadas'), ('De ombro', 35, 80, 'No ombro, na hora de arrotar'), ('De passeio', 80, 80, 'Cobre o carrinho e serve de trocador')],
  'fotos': [['fralda-basica-3', 'fralda-basica-1', 'fralda-basica-4', 'fralda-basica-2'], ['fralda-luxo-1', 'fralda-luxo-3', 'fralda-luxo-2']]}}
# fotos em que o nome da visitante é bordado: centro x, centro y, largura (em % da foto) e inclinação
NOMEIA = {'naninha': ('naninha-1', 47.5, 75, 58, -1.5), 'fraldas': ('fralda-luxo-1', 46, 35, 56, -10), 'porta-fraldas': ('porta-fraldas-1', 69.5, 57, 42, -1), 'trocador': ('trocador-slim-1', 73, 58.5, 40, -1), 'necessaire': ('necessaire-3', 67.5, 55.5, 40, 0), 'kit-passeio': [('kit-passeio-1', 49.5, 20.5, 36, -1), ('kit-passeio-1', 81, 43, 38, 0), ('kit-passeio-1', 73.5, 73.5, 54, 0)], 'manta': ('manta-1', 60, 73, 72, 7), 'cueiro': ('cueiro-3', 49, 64, 70, -2), 'manta-baby': ('manta-baby-1', 37, 62.5, 56, -3), 'estojo': ('estojo-2', 52, 48.5, 52, -6)}
COMBOS = [('presente', 'Para dar de presente', 'O abraço que vai junto para todo lugar e a fraldinha que sai em todas as fotos.', [('naninha', 0), ('fraldas', 3)]),
          ('banho', 'Para o primeiro banho', 'A toalha com capuz dos primeiros meses e a que acompanha o crescimento.', [('toalha-fralda', 0), ('toalha-simples', 0)]),
          ('maternidade', 'Para a saída da maternidade', 'A manta da primeira foto e o kit passeio, com porta-fraldas, trocador e necessaire.', [('manta', 0), ('kit-passeio', 0)])]
# perguntas: (grupo, [(pergunta, resposta)]). A mesma lista alimenta a página e os dados para Google e IAs.
FAQ = [
 ('Antes de pedir', [
  ('O que é o Atelier Sheila Amorim?', 'É um ateliê de enxoval de bebê personalizado na Tijuca, no Rio de Janeiro. A Sheila Amorim borda o nome da criança em toalhas, fraldas, naninhas, mantas, necessaires e peças escolares, sempre sob encomenda, e envia para todo o Brasil e exterior.'),
  ('Quanto custa um enxoval bordado com nome?', 'As peças vão de R$ 15,00 (tag) a R$ 200,00 (porta-fraldas slim). Uma fralda de boca custa a partir de R$ 45,00, a naninha R$ 110,00 e a toalha fralda R$ 160,00. Monte a lista no site e veja o total na hora, sem compromisso.'),
  ('O produto vem igual à foto?', 'As fotos mostram peças reais do ateliê, mas o nome que aparece nelas é uma simulação. Tema, cores e letra mudam conforme o que você escolher. Antes de começar, a Sheila envia a arte final para você aprovar, e nada é bordado sem essa aprovação.'),
  ('O bordado do nome está incluído no preço?', 'Sim. O valor de cada peça já inclui a personalização descrita nela: nome, tema ou os dois.'),
  ('Ainda não escolhi o nome do bebê. Já posso conversar?', 'Pode. Monte a lista, deixe o nome em branco e combine com a Sheila. Nada é bordado antes de você confirmar o nome e o desenho.')]),
 ('O bordado', [
  ('Como escolho o desenho e a letra?', 'Pelo WhatsApp. A Sheila recebe sua lista e envia fotos dos bordados que combinam com as peças. Vocês acertam tema, letra e cores antes de começar.'),
  ('O bordado machuca a pele do bebê?', 'As peças são pensadas para isso. Na toalha fralda, o bordado e as costuras do capuz são embutidos, sem contato com a cabecinha. A naninha é antialérgica e forrada com malha 100% algodão.'),
  ('Quais tecidos são usados?', 'A toalha fralda é de tecido tipo fralda e as toalhas e o roupão são de atoalhado, todos 100% algodão. Os cueiros são de flanela, as mantas de tecido antialérgico e as naninhas de soft ou plush antialérgico.'),
  ('É bordado à mão?', 'É bordado eletrônico: a máquina faz os pontos e a Sheila cuida de cada peça, do tecido ao acabamento.')]),
 ('Prazo, pagamento e entrega', [
  ('Quanto tempo leva para ficar pronto?', 'Cerca de 15 a 20 dias úteis depois do recebimento do sinal. O tempo de entrega dos Correios ou da transportadora é somado a isso. Se você tem uma data, como chá de bebê ou maternidade, avise antes de fechar.'),
  ('Como funciona o pagamento?', 'Você paga 50% de sinal para a produção começar e o restante só no envio. O ateliê aceita Pix e cartão de crédito.'),
  ('Por que existe um sinal?', 'Porque a peça é feita só para você. Com o nome do seu bebê, ela não pode ser vendida para outra pessoa. O sinal reserva o seu lugar na produção.'),
  ('Vocês entregam na minha cidade?', 'Sim. O envio é por Correios ou transportadora para todo o Brasil e também para o exterior. O frete é calculado no WhatsApp, antes de você pagar.'),
  ('Posso mandar direto para quem vai ganhar o presente?', 'Pode. Já saiu do ateliê um presente encomendado por uma cliente no Japão para uma amiga em São Paulo. Informe o endereço de quem vai receber.')])]
FAQ_CAT = {'banho': [('Quanto custa uma toalha de bebê com nome bordado?', 'No Atelier Sheila Amorim, a toalha fralda com capuz custa R$ 160,00, a toalha lúdica R$ 180,00 e a toalha simples R$ 90,00. O roupão infantil custa R$ 170,00, nos tamanhos 1, 2 e 4.'), ('Qual a diferença entre toalha fralda e toalha lúdica?', 'A toalha fralda mede 80 x 80 cm, é de tecido tipo fralda, tem capuz tradicional e pode levar tema e nome ou só o tema. A lúdica mede 70 x 120 cm, o capuz vira um bichinho à sua escolha e o nome é bordado na lateral ou nas costas.'), ('Qual o tamanho da toalha simples?', 'São 70 x 140 cm, em atoalhado 100% algodão, sem capuz, com viés de tecido e cantos arredondados.'), ('O que é a toalha de batismo?', 'Uma toalhinha bordada com o nome para usar na cerimônia e guardar de lembrança. Custa R$ 45,00.')],
 'dia-a-dia': [('Quanto custa uma fralda de boca bordada com nome?', 'Na linha básica, R$ 45,00. Na linha luxo, com barrado e aviamentos, R$ 55,00. As duas medem 35 x 50 cm e já incluem nome e tema.'), ('Qual a diferença entre fralda de boca, de ombro e de passeio?', 'O tamanho. A de boca mede 35 x 50 cm, a de ombro 35 x 80 cm e a de passeio 80 x 80 cm. Na linha básica custam R$ 45,00, R$ 55,00 e R$ 70,00; na luxo, R$ 55,00, R$ 75,00 e R$ 90,00.'), ('O que muda na linha luxo?', 'O acabamento. A básica termina em picueta, o crochê da vovó. A luxo leva bainha, barrado de tecido e aviamentos.'), ('Quanto custa uma naninha com nome bordado?', 'R$ 110,00, com o nome incluído. O paninho mede 40 x 40 cm, em soft ou plush antialérgico, forrado com malha 100% algodão.'), ('Quanto custa uma manta de bebê com nome bordado?', 'A manta pipoquinha custa R$ 190,00 e mede 100 x 150 cm. A manta baby, de plush antialérgico, custa R$ 160,00 e mede 90 x 110 cm. O cueiro de flanela custa R$ 130,00 e mede 90 x 90 cm. Nome e tema já estão incluídos.'), ('Qual a diferença entre manta e cueiro?', 'As mantas são mais quentes, de tecido antialérgico. O cueiro é de flanela, com acabamento em pompom, e serve para enrolar o bebê no charutinho.'), ('Qual a diferença entre babador e babita?', 'O babador tem forro atoalhado e tema aplicado, sem nome, e custa R$ 35,00. A babita mede 35 x 35 cm, tem cantos arredondados, viés de tecido e nome bordado, e custa R$ 40,00.')],
 'passeio-e-maternidade': [('O que levar bordado na bolsa da maternidade?', 'O Kit passeio: porta-fraldas slim, trocador slim e necessaire básica, no mesmo tema e com o mesmo nome. Separadas custam R$ 430,00; no kit saem por R$ 390,00.'), ('Posso comprar as peças do kit separadas?', 'Pode: porta-fraldas slim R$ 200,00, trocador slim R$ 130,00 e necessaire básica R$ 100,00. No kit, as três juntas saem R$ 40,00 mais em conta.')],
 'escolar': [('Quanto custa uma toalhinha escolar com nome?', 'R$ 35,00, com nome e tema, em toalha Döhler com várias cores para escolher. O kit de higiene bucal custa R$ 70,00 e o estojo, a partir de R$ 65,00, conforme o tamanho.'), ('Quanto custa o saquinho organizador?', 'Um sai por R$ 110,00. Levando dois, cada um sai por R$ 100,00; levando três ou mais, R$ 90,00 cada. Serve para separar roupa limpa e suja na escola e na creche ou as trocas da maternidade, numeradas.'), ('A tag chaveirinho serve para quê?', 'Para identificar mochila, lancheira, mala e bolsa com o nome bordado. Custa R$ 15,00.'), ('Quando encomendar para a volta às aulas?', 'A produção leva cerca de 15 a 20 dias úteis depois do sinal, mais o tempo de entrega. Quanto antes você enviar a lista, melhor.')]}
# (print, largura, altura, frase como a cliente escreveu, só com as abreviações por extenso)
DEPO = [(7, 475, 729, 'Chegou! Tudo tão lindo, com tanto cuidado!'), (1, 468, 712, 'Perfeito. Os da Luísa seguem intactos.'), (5, 486, 393, 'Adorei! Trabalho impecável como sempre. Carinho em cada detalhe!'),
        (4, 430, 700, 'Linda demais, excelente qualidade.'), (6, 439, 596, 'Que perfeição. Amei, e Gabriel também.'), (2, 417, 691, 'Como sempre. Você arrasa.'), (8, 475, 587, 'Sou cliente e gosto muito do seu trabalho, impecável.')]
e = html.escape
rs = lambda v: ('R$ %.2f' % v).replace('.', ',')
def preco(o):
    v = [x for _, x in o if x is not None]
    return 'Sob consulta' if not v else ('' if min(v) == max(v) else 'desde ') + rs(min(v))
I = {
 'zap': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15L2 22l5.1-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200Zm4.600-6.100c-.3-.1-1.500-.7-1.700-.8s-.4-.1-.6.100-.6.800-.8 1-.3.200-.5.100a6.800 6.800 0 0 1-3.400-3c-.3-.4.3-.4.700-1.300.1-.2 0-.3 0-.4l-.8-1.900c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3c-.2.300-.9.900-.9 2.200s1 2.600 1.100 2.700a9.800 9.800 0 0 0 3.800 3.400c1.400.600 2 .600 2.700.500.400 0 1.500-.600 1.700-1.200s.200-1.100.100-1.200-.2-.200-.500-.300Z"/></svg>',
 'mais': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.400" stroke-linecap="round"/></svg>',
 'lista': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1.200 12H6.200L5 8Zm3.500 0V7a3.500 3.500 0 0 1 7 0v1" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linejoin="round" stroke-linecap="round"/></svg>',
 'busca': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13Zm5-1.500L20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 'x': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/></svg>',
 'insta': '<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.9"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/></g><circle cx="17" cy="7" r="1.2" fill="currentColor"/></svg>',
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
def nomeavel(pid, r, prioridade=False, classe=''):
    if pid not in NOMEIA: return ''
    ps = NOMEIA[pid] if isinstance(NOMEIA[pid], list) else [NOMEIA[pid]]; f = ps[0][0]; a = f'{r}img/v3/{f}'; nome = next(p[1] for p in P if p[0] == pid)
    return f'<span class="nomeia {classe}" data-nomeia="{pid}"><img src="{a}-m.webp" srcset="{a}-m.webp 420w, {a}.webp 720w" sizes="(max-width:700px) 46vw, 23vw" width="420" height="560" alt="{e(nome)} com nome bordado" {"" if prioridade else "loading=lazy "}decoding="async"><img class="limpa" data-limpa="{a}-limpa.webp" alt="" hidden>{"".join(f'<canvas width="900" height="334" style="left:{x}%;top:{y}%;width:{w}%;transform:translate(-50%,-50%) rotate({g}deg)" aria-hidden="true"></canvas>' for _, x, y, w, g in ps)}</span>'
def faq_html(itens, aberta=False):
    return ''.join(f'<details{" open" if aberta and i == 0 else ""}><summary><h4>{e(q)}</h4></summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(itens))
def card(p, r, prioridade):
    pid, nome, cat, fotos, ops, *_ = p
    nm = nomeavel(pid, r, prioridade)
    if nm and pid not in VIDEO: m = nm
    elif pid in VIDEO:
        m = (nm or '') + f'<video muted loop playsinline preload="none" poster="{r}img/v3/{VIDEO[pid]}-capa.webp" data-src="{r}img/v3/{VIDEO[pid]}.mp4" aria-label="{e(nome)} em vídeo"></video>'
    elif fotos:
        f = f'{r}img/v3/{fotos[0]}'
        m = f'<img src="{f}-m.webp" srcset="{f}-m.webp 420w, {f}.webp 720w" sizes="(max-width:700px) 46vw, 23vw" width="420" height="560" alt="{e(nome)}" {"" if prioridade else "loading=lazy "}decoding="async">'
    else:
        m = '<span class="retalho"><canvas width="900" height="334" data-bordado aria-hidden="true"></canvas></span>'
    il = '<span class="ilus">Imagem ilustrativa</span>' if pid in ILUSTRATIVA else ''
    selo, pc = '', ''
    if pid in KITS:
        de = sum(next(q for q in P if q[0] == k)[4][0][1] for k in KITS[pid]); pr = f'<s>{rs(de)}</s> {rs(ops[0][1])}'; pc = ' kitp'
        selo = f'<span class="selo">Economize {rs(de - ops[0][1])}</span>'
    elif pid in TIERS: pr = f'{rs(TIERS[pid][0][1])}<small class="faixa">{TIERS[pid][-1][0]} ou mais: {rs(TIERS[pid][-1][1])} cada</small>'; pc = ' kitp'
    elif pid in APARTIR: pr = 'A partir de ' + rs(ops[0][1])
    else: pr = preco(ops)
    return f'''<li class="peca" data-id="{pid}" data-cat="{cat}">
          <a href="#{pid}" class="peca-foto" data-abrir="{pid}" aria-label="Ver {e(nome)}">{m}{il}{selo}</a>
          <button type="button" class="peca-mais" data-mais="{pid}" aria-label="Adicionar {e(nome)} à lista">{I["mais"]}</button>
          <h3>{e(nome)}</h3><p class="preco{pc}">{pr}</p>
        </li>'''

def pagina(cat=None):
    r = '../' if cat else ''
    C = next((c for c in CATS if c[0] == cat), None)
    tit = f'{C[2]} | Atelier Sheila Amorim' if C else 'Enxoval de bebê bordado com nome | Atelier Sheila Amorim'
    desc = f'{C[4]} {"A partir de " + rs(min(v for p in P if p[2] == cat for _, v in p[4] if v)) + ", com envio para todo o Brasil."}' if C else 'Escreva o nome do bebê e veja o bordado aparecer. Toalhas, fraldas, naninhas e mantas personalizadas, de R$ 15 a R$ 200, com envio para todo o Brasil.'
    url = 'https://ateliersheilaamorim.com.br/' + (f'paginas-produtos/{cat}' if cat else '')
    ini = '/' if cat else '#topo'
    chips = ''.join(f'<button type="button" data-filtro="{c[0]}" aria-pressed="{"true" if c[0] == cat else "false"}">{c[1]}</button>' for c in CATS)
    ordem = sorted(P, key=lambda p: p[2] != cat) if cat else P
    cards = '\n        '.join(card(p, r, i < 4 and bool(cat)) for i, p in enumerate(ordem))
    dados = {p[0]: dict(nome=p[1], cat=p[2], fotos=p[3], ops=p[4], desc=p[5], med=p[6], inc=p[7], video=VIDEO.get(p[0]), ilus=p[0] in ILUSTRATIVA, itens=KITS.get(p[0]), kit=next((k for k, v in KITS.items() if p[0] in v), None), tiers=TIERS.get(p[0]), apartir=p[0] in APARTIR, opf=OPS_FOTOS.get(p[0]), opi=OPS_INC.get(p[0]), eixos=EIXOS.get(p[0]), nf=NOMEIA[p[0]][0] if p[0] in NOMEIA and not isinstance(NOMEIA[p[0]], list) else None) for p in P}
    S = 'https://ateliersheilaamorim.com.br/'
    perg = FAQ_CAT[cat] if cat else [q for _, g in FAQ for q in g]
    def prod(p):
        pr = [v for _, v in p[4]]; foto = p[3][0] if p[3] else None
        pagina_url = S + 'paginas-produtos/' + p[2] + '#' + p[0]
        base = {"priceCurrency": "BRL", "availability": "https://schema.org/MadeToOrder", "url": pagina_url, "seller": {"@id": S + "#atelier"}}
        of = {"@type": "Offer", "price": pr[0], **base} if min(pr) == max(pr) else {"@type": "AggregateOffer", "lowPrice": min(pr), "highPrice": max(pr), "offerCount": len(pr), **base}
        return {"@type": "Product", "@id": S + '#' + p[0], "name": p[1] + " com nome bordado", "description": p[5] + " Inclui: " + p[7] + ".", "category": next(c[1] for c in CATS if c[0] == p[2]),
                "brand": {"@type": "Brand", "name": "Atelier Sheila Amorim"}, **({"image": f"{S}img/v3/{foto}.webp"} if foto else {}), **({"size": p[6]} if p[6] else {}), "offers": of}
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "LocalBusiness", "@id": S + "#atelier", "name": "Atelier Sheila Amorim", "url": S, "logo": S + "img/v3/sa.webp", "image": S + "img/sheila.jpg", "telephone": "+5522988241470", "priceRange": "R$ 15 a R$ 200",
         "description": "Ateliê de enxoval de bebê personalizado, com o nome bordado em toalhas, fraldas, naninhas, mantas e peças escolares, feito sob encomenda.",
         "address": {"@type": "PostalAddress", "addressLocality": "Rio de Janeiro", "addressRegion": "RJ", "addressCountry": "BR"}, "areaServed": [{"@type": "Country", "name": "Brasil"}], "paymentAccepted": "Pix, cartão de crédito",
         "founder": {"@id": S + "#sheila"}, "sameAs": ["https://instagram.com/ateliersheilaamorim"], "knowsAbout": ["enxoval de bebê personalizado", "bordado eletrônico", "naninha personalizada", "toalha fralda bordada", "fralda de boca bordada", "presente para recém-nascido"],
         "contactPoint": {"@type": "ContactPoint", "contactType": "Atendimento e pedidos", "telephone": "+5522988241470", "url": "https://wa.me/" + ZAP, "availableLanguage": "pt-BR"}},
        {"@type": "Person", "@id": S + "#sheila", "name": "Sheila Amorim", "jobTitle": "Bordadeira", "image": S + "img/sheila.jpg", "worksFor": {"@id": S + "#atelier"}, "description": "Neta de costureira, trabalha com bordado eletrônico desde 2017."},
        {"@type": "WebSite", "@id": S + "#site", "url": S, "name": "Atelier Sheila Amorim", "inLanguage": "pt-BR", "publisher": {"@id": S + "#atelier"}},
        {"@type": "FAQPage", "@id": url + "#perguntas", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in perg]},
        {"@type": "ItemList", "name": C[1] if C else "Catálogo", "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": prod(p)} for i, p in enumerate(q for q in P if q[4][0][1] and (not cat or q[2] == cat))]},
        *([{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": S}, {"@type": "ListItem", "position": 2, "name": C[1], "item": url}]}] if C else
          [{"@type": "VideoObject", "name": "O nome dele chegou antes", "description": "O kit do Bento, com necessaire, trocador e porta-fraldas bordados com o nome no Atelier Sheila Amorim.", "thumbnailUrl": S + "img/v3/filme.webp", "contentUrl": S + "img/v3/filme.mp4", "uploadDate": "2026-10-16T12:00:00-03:00", "duration": "PT51S"}])]}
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
        <p class="hero-sub">Enxoval de bebê personalizado, feito sob encomenda pela Sheila, com o nome em cada peça.</p>
        {campo(r)}
        <div class="hero-acoes"><a class="bt" href="#catalogo" data-cta>Escolher as peças</a>
        <button type="button" class="bt-txt" data-compartilhar hidden>Mandar para a família</button></div>
        <p class="nota">Bordado ilustrativo sobre uma peça real do ateliê. A arte final você aprova com a Sheila antes do pedido.</p>
      </div>
    </section>'''
    def combo(c):
        cid, tit_c, txt, its = c; soma = sum(next(p for p in P if p[0] == i)[4][o][1] for i, o in its)
        fs = ''.join(nomeavel(i, '') or f'<span class="nomeia"><img src="img/v3/{next(p for p in P if p[0] == i)[3][0]}-m.webp" alt="{e(next(p for p in P if p[0] == i)[1])}" loading="lazy"></span>' for i, _ in its)
        nomes = [('fralda de boca linha luxo' if i == 'fraldas' else next(p for p in P if p[0] == i)[1].lower()) for i, _ in its]
        return f'<li class="combo"><div class="combo-fotos n{len(its)}">{fs}</div><h3>{tit_c}</h3><p>{txt}</p><p class="combo-itens">{(", ".join(nomes[:-1]) + " e " + nomes[-1]).capitalize()}</p><button type="button" class="bt" data-combo="{cid}">Adicionar {"as duas" if len(its) == 2 else "as três"} por {rs(soma)}</button></li>'
    meio = '' if cat else f'''
    <section class="combos" id="combinacoes"><h2>Não sabe por onde começar?</h2><ul>{"".join(combo(c) for c in COMBOS)}</ul></section>
    <section class="filme" id="filme">
      <div class="filme-in">
        <div class="filme-quadro"><video playsinline preload="none" poster="img/v3/filme.webp" data-filme><source src="img/v3/filme.mp4" type="video/mp4"></video>
          <button type="button" class="filme-play" data-play aria-label="Assistir ao filme com som, 51 segundos">{I["play"]}</button></div>
        <div class="filme-txt"><h2>O nome dele chegou antes.</h2>
          <p>Antes de conhecer o rostinho, você já sabe o nome. Em 51 segundos, veja o kit do Bento, feito no ateliê.</p>
          <button type="button" class="bt bt-claro" data-play>{I["play"]}Assistir com som</button>
          <p class="filme-kit">No filme: <a href="#necessaire" data-abrir="necessaire">necessaire</a> e <a href="#trocador" data-abrir="trocador">trocador</a>, peças do <a href="#kit-passeio" data-abrir="kit-passeio">Kit passeio</a>.</p></div>
      </div>
    </section>
    <section class="atelie" id="atelier">
      <div class="atelie-foto"><img src="img/v3/sheila.webp" width="640" height="640" alt="Sheila Amorim sorrindo ao lado da máquina de bordar, com uma parede de linhas coloridas" loading="lazy"></div>
      <div class="atelie-txt"><h2>Cresci ouvindo máquina de costura. Hoje a minha borda o nome do seu bebê.</h2>
        <p class="atelie-abre">Sou a Sheila, neta de costureira. O som da máquina e o cheiro de tecido novo fazem parte da minha vida desde pequena.</p>
        <p>Em 2017, morando em São Pedro da Aldeia, descobri o bordado eletrônico. Começou como curiosidade, virou amor e virou profissão.</p>
        <p>Hoje, no meu ateliê na Tijuca, cada peça começa do mesmo jeito: uma conversa e um nome. Você não fala com robô nem com central de atendimento. Fala comigo, que combino cada detalhe e cuido do seu pedido até o envio.</p>
        <p>Daqui já saiu presente encomendado do Japão para uma amiga em São Paulo. O próximo pode levar o nome que você escolheu.</p>
        <div class="assina" data-assina role="img" aria-label="Atelier Sheila Amorim, bordado em linha amarela"><canvas width="520" height="230"></canvas><canvas width="1100" height="260"></canvas></div>
        {zap("Oi Sheila! Vim pelo site, li a sua história e quero encomendar um enxoval.", "Conversar com a Sheila", "bt", "atelie")}</div></section>
    <section class="vozes" id="feedbacks"><h2>Quem recebeu, conta.</h2>
      <div class="varal" data-varal role="group" aria-label="Depoimentos de clientes">
        <svg class="corda" aria-hidden="true"><path/></svg>
        <ul class="prints">{"".join(f'<li data-frase="{e(t)}"><i class="pregador" aria-hidden="true"></i><button type="button" data-print="img/depoimentos/dep-{n}.webp"><img src="img/depoimentos/dep-{n}.webp" width="{w}" height="{h}" alt="Print de cliente: {e(t)}" loading="lazy"></button></li>' for n, w, h, t in DEPO)}</ul>
      </div>
      <div class="frase" hidden><p data-frase-atual></p>
        <div class="varal-pe"><button type="button" data-varal-ir="-1" aria-label="Depoimento anterior"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <button type="button" class="costura" data-varal-pausa aria-label="Pausar os depoimentos"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-pausa" d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><path class="i-toca" d="M8 5l11 7-11 7z" fill="currentColor"/></svg><span><i></i></span></button>
          <button type="button" data-varal-ir="1" aria-label="Próximo depoimento"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div></div>
    </section>
    <section class="quem" id="para-quem-e"><h2>É para você?</h2>
      <div class="quem-in"><div class="quem-sim"><h3>Sim, se você</h3><ul>
          <li><strong>Quer o nome do bebê, e não o de uma coleção.</strong> Cada peça é bordada depois do seu pedido.</li>
          <li><strong>Vai dar um presente e não quer repetir.</strong> Ninguém mais vai chegar ao chá com o mesmo.</li>
          <li><strong>Gosta de falar com quem faz.</strong> Tema, letra e cor são decididos em conversa, com fotos.</li>
          <li><strong>Prefere poucas peças que ficam.</strong> As que você guarda depois que o bebê cresce.</li></ul></div>
        <div class="quem-nao"><h3>Talvez não, se você</h3><ul>
          <li><strong>Precisa para esta semana.</strong> A produção leva cerca de 15 a 20 dias úteis.</li>
          <li><strong>Procura o menor preço da internet.</strong> Peça feita uma a uma não compete com a de fábrica.</li>
          <li><strong>Quer uniforme ou logo de empresa.</strong> O ateliê só faz enxoval e peças infantis.</li></ul>
          <p>Ficou em dúvida? Pergunte. A conversa não custa nada.</p></div></div>
    </section>'''
    if cat:
        faq = f'<section class="faq" id="perguntas"><div class="faq-lado"><h2>Perguntas sobre {e(C[1].lower())}</h2><p>Mais dúvidas sobre pagamento, desenho e entrega? <a href="/#perguntas">Veja todas as perguntas</a>.</p></div><div class="faq-lista"><div>{faq_html(perg, True)}</div></div></section>'
    else:
        faq = f'''<section class="faq" id="perguntas"><div class="faq-lado"><h2>Pode perguntar.</h2><p>Respostas diretas, para você decidir com calma.</p>{zap("Oi Sheila! Vim pelo site e tenho uma dúvida: ", "Fazer outra pergunta", "bt", "faq")}</div>
      <div class="faq-lista">{"".join(f"<div><h3>{g}</h3>{faq_html(q, i == 0)}</div>" for i, (g, q) in enumerate(FAQ))}</div></section>'''
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(tit)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><meta name="theme-color" content="#FFFFFF"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta name="author" content="Sheila Amorim">
  <meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Atelier Sheila Amorim"><meta property="og:title" content="{e(tit)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="https://ateliersheilaamorim.com.br/img/v3/compartilhar.jpg"><meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{r}img/v3/sa.webp"><link rel="preload" href="{r}fonts/gabarito.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}fonts/lobster.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{r}css/site.css?{V}">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body data-raiz="{r}" data-cat="{cat or ''}">
  <a class="pular" href="#catalogo">Ir para o catálogo</a>
  <header class="barra"><a class="marca" href="{ini}"><img src="{r}img/v3/sa.webp" alt="" width="26" height="35">Atelier Sheila Amorim</a>
    <nav aria-label="Principal"><a href="#catalogo">Catálogo</a><a href="{'/' if cat else ''}#filme">Filme</a><a href="#como-pedir">Como pedir</a><a href="{'/' if cat else ''}#atelier">A Sheila</a><a href="#perguntas">Dúvidas</a></nav>
    <button type="button" class="abre-lista" data-lista>{I["lista"]}<span>Minha lista</span><b data-n hidden>0</b></button></header>
  <p class="recesso" data-ate="2027-01-11" hidden>Ateliê em recesso até 10 de janeiro. Envie sua lista: a Sheila responde na volta.</p>
  <main>
    {topo}
    <section class="catalogo" id="catalogo">
      <div class="cat-topo"><h2 data-titulo>O que vamos bordar primeiro?</h2>
        <label class="busca">{I["busca"]}<span class="so-leitor">Buscar peça</span><input type="search" placeholder="Buscar peça" data-busca></label></div>
      <div class="filtros" role="group" aria-label="Filtrar por categoria"><button type="button" data-filtro="" aria-pressed="{"false" if cat else "true"}">Tudo</button>{chips}</div>
      <p class="cat-nota">Fotos e bordados são ilustrativos. Monte a lista e a Sheila envia pelo WhatsApp a arte final, com tema, letra e cores, para você aprovar antes do pedido.</p>
      <p class="vivo" data-vivo hidden></p>
      <ul class="pecas{"" if cat else " curto"}">
        {cards}
      </ul>
      <button type="button" class="bt mais-pecas" data-todas>Ver todas as peças</button>
      <p class="vazio" data-vazio hidden>Nenhuma peça com esse nome. <button type="button" class="bt-txt" data-limpar>Ver todas as peças</button></p>
    </section>{meio}
    <section class="pedir" id="como-pedir"><h2>Do nome à sua porta</h2>
      <ol><li><h3>Monte a lista</h3><p>Escolha as peças e envie. Ela chega pronta no WhatsApp da Sheila.</p></li>
        <li><h3>Escolha o desenho</h3><p>A Sheila manda as fotos dos bordados e vocês acertam tema, letra e cores.</p></li>
        <li><h3>Pague o sinal</h3><p>50% para começar, no Pix ou cartão. O restante só no envio.</p></li>
        <li><h3>Receba em casa</h3><p>Correios ou transportadora, para todo o Brasil e exterior. O frete é calculado na conversa.</p></li></ol>
      <p class="prazo"><strong>Pronto em cerca de 15 a 20 dias úteis</strong> <small>contados do recebimento do sinal. Tem data marcada, como chá de bebê ou maternidade? Avise antes de fechar.</small></p>
    </section>
    {faq}
  </main>
  <footer class="rodape"><div><p class="rod-marca">Atelier Sheila Amorim</p><p>Enxoval de bebê bordado com nome.<br>Tijuca, Rio de Janeiro. Envio para todo o Brasil.</p></div>
    <nav aria-label="Categorias"><ul>{"".join(f'<li><a href="/paginas-produtos/{c[0]}">{c[1]}</a></li>' for c in CATS)}</ul></nav>
    <div class="redes"><a href="https://wa.me/{ZAP}?text={quote("Oi Sheila! Vim pelo site e quero saber mais sobre o enxoval personalizado.")}" target="_blank" rel="noopener" data-zap="rodape" aria-label="Conversar no WhatsApp">{I["zap"]}</a><a href="https://instagram.com/ateliersheilaamorim" target="_blank" rel="noopener" aria-label="Ver o Instagram @ateliersheilaamorim">{I["insta"]}</a></div></footer>
  <button type="button" class="fita" data-lista hidden><span data-fita-n></span><strong data-fita-total></strong><span class="fita-ver">Ver lista</span></button>
  <dialog class="folha" id="folha" aria-labelledby="f-nome"></dialog>
  <dialog class="folha gaveta" id="gaveta" aria-labelledby="g-tit"></dialog>
  <dialog class="ampliar" id="ampliar" aria-label="Depoimento ampliado"><button type="button" class="fechar" data-fechar aria-label="Fechar">{I["x"]}</button><img alt=""></dialog>
  <div class="aviso" role="status" aria-live="polite"></div>
  <template id="ic">{''.join(f'<i data-i="{k}">{v}</i>' for k, v in I.items() if k in ("zap", "mais", "x"))}</template>
  <script type="application/json" id="dados">{json.dumps(dados, ensure_ascii=False)}</script>
  <script type="application/json" id="combos">{json.dumps({c[0]: c[3] for c in COMBOS})}</script>
  <script src="{r}js/bordado.js?{V}"></script><script src="{r}js/site.js?{V}"></script>
</body>
</html>
'''
open('index.html', 'w', encoding='utf-8', newline='\n').write(pagina())
for c in CATS: open(f'paginas-produtos/{c[0]}.html', 'w', encoding='utf-8', newline='\n').write(pagina(c[0]))
S = 'https://ateliersheilaamorim.com.br/'
L = ['# Atelier Sheila Amorim', '', '> Ateliê de enxoval de bebê personalizado na Tijuca, Rio de Janeiro. Sheila Amorim borda o nome da criança em toalhas, fraldas, naninhas, mantas, necessaires e peças escolares, sob encomenda, com envio para todo o Brasil e exterior.', '',
     '- Pedidos e atendimento: WhatsApp +55 22 98824-1470 (https://wa.me/' + ZAP + ')', '- Instagram: https://instagram.com/ateliersheilaamorim', '- Produção: cerca de 15 a 20 dias úteis após o recebimento do sinal', '- Pagamento: 50% de sinal e o restante no envio, por Pix ou cartão de crédito', '- O preço inclui o bordado do nome, exceto na toalha lúdica', '', '## Catálogo e preços', '']
for c in CATS:
    L += [f'### [{c[1]}]({S}paginas-produtos/{c[0]})', '']
    for p in (q for q in P if q[2] == c[0]):
        pr = '; '.join((o + ': ' if o else '') + (rs(v) if v else 'sob consulta') for o, v in p[4])
        L.append(f'- {p[1]}: {pr}.' + (f' {p[6]}.' if p[6] else '') + f' Inclui: {p[7]}.')
    L.append('')
L += ['## Perguntas frequentes', '']
for _, g in FAQ:
    for q, a in g: L += [f'### {q}', '', a, '']
open('llms.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
IAS = ['OAI-SearchBot', 'ChatGPT-User', 'GPTBot', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'Bingbot']
open('robots.txt', 'w', encoding='utf-8', newline='\n').write('# Buscadores e assistentes de IA podem ler e citar o site\n' + ''.join(f'User-agent: {i}\n' for i in IAS) + 'User-agent: *\nAllow: /\n\nSitemap: ' + S + 'sitemap.xml\n')
def sm(u, ps, extra=''):
    im = ''.join(f'<image:image><image:loc>{S}img/v3/{f}.webp</image:loc></image:image>' for p in ps for f in p[3])
    return f'  <url><loc>{S}{u}</loc><lastmod>2026-12-20</lastmod>{im}{extra}</url>\n'
filme = f'<video:video><video:thumbnail_loc>{S}img/v3/filme.webp</video:thumbnail_loc><video:title>O nome dele chegou antes</video:title><video:description>O kit do Bento, bordado com o nome no Atelier Sheila Amorim.</video:description><video:content_loc>{S}img/v3/filme.mp4</video:content_loc><video:duration>51</video:duration></video:video>'
open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n' + sm('', [], filme) + ''.join(sm('paginas-produtos/' + c[0], [p for p in P if p[2] == c[0]]) for c in CATS) + '</urlset>\n')
print(len(P), 'peças;', 1 + len(CATS), 'páginas')
