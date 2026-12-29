# Prepara as imagens da v3: fotos do catálogo no mesmo padrão, hero sem o nome e textura de fundo.
# Uso: python _fonte/v3/fotos.py   (a partir da raiz do site)
import os, numpy as np, cv2
from PIL import Image, ImageOps
SRC, OUT = 'img/produtos/', 'img/v3/'
os.makedirs(OUT, exist_ok=True)

def nivela(im):
    """Branco do tecido no mesmo nível em todas as fotos, sem mexer na cor."""
    a = np.asarray(im).astype(np.float32)
    p = np.percentile(a.mean(2), 97)
    g = np.clip(244 / max(p, 1), 1.0, 1.22)
    return Image.fromarray(np.clip(a * g, 0, 255).astype(np.uint8))

# nome de saída: (arquivo, recorte em fração da foto: x0, y0, x1, y1)
F = {
 'toalha-fralda-1': ('TOALHA-FRALDA-01.jpeg', (0, .08, 1, .83)), 'toalha-fralda-2': ('TOALHA-FRALDA-06.jpeg', (0, .05, 1, .80)),
 'toalha-fralda-3': ('TOALHA-FRALDA-03.jpeg', (0, .10, 1, .85)),
 'toalha-ludica-1': ('TOALHA-CAPUZ-LUDICA-02.jpeg', (.15, 0, .83, 1)), 'toalha-ludica-2': ('TOALHA-CAPUZ-LUDICA-03.jpeg', (.14, .335, .86, .668)),
 'toalha-simples-1': ('TOALHA-SIMPLES-01.jpeg', (.20, .14, 1, .74)),
 'cueiro-1': ('CUEIRO-01.jpeg', (.08, 0, .55, 1)), 'cueiro-2': ('CUEIRO-03.jpeg', (.02, 0, .52, 1)),
 'manta-1': ('MANTA-COBERTOR-02.jpeg', (0, .04, 1, .79)),
 'fralda-basica-1': ('FRALDA-PICUETA-01.jpeg', (0, .12, 1, .87)), 'fralda-basica-2': ('FRALDA-PICUETA-02.jpeg', (.28, 0, .70, 1)),
 'fralda-luxo-1': ('FRALDA-LUXO-01.jpeg', (0, .06, 1, .81)), 'fralda-luxo-2': ('FRALDA-LUXO-02.jpeg', (0, .05, 1, .80)),
 'babita-1': ('BABITA-01.jpeg', (0, .17, 1, .92)),
 'naninha-1': ('NANINHA-04.jpeg', (0, .03, 1, .78)), 'naninha-2': ('NANINHA-01.jpeg', (0, .10, 1, .85)),
 'naninha-3': ('NANINHA-05.jpeg', (0, .05, 1, .80)), 'naninha-4': ('NANINHA-03.jpeg', (0, .12, 1, .87)),
 'touca-1': ('TOUCA-RN.jpeg', (.12, .16, .92, .62)),
 'babador-1': ('BABADOR-01.jpeg', (0, .12, 1, .87)), 'babador-2': ('BABADOR-02.jpeg', (0, .10, 1, .85)),
 'tag-1': ('CHAVEIRO-01.JPEG', (.10, 0, .64, 1)), 'tag-2': ('CHAVEIRO-05.jpeg', (.17, .22, .74, 1)),
 'batismo-1': ('TOALHA-BATISMO-02.jpeg', (0, 0, 1, 1)),
 'necessaire-1': ('NECESSAIRE-BABY-BASIC-01.JPEG', (0, .08, 1, .83)), 'necessaire-2': ('NECESSAIRE-BABY-BASIC-02.JPEG', (0, 0, 1, 1)),
 'saquinho-1': ('ORGANIZADOR-01.JPEG', (.18, 0, .74, 1)), 'organizador-1': ('ORGANIZADOR-031.JPEG', (.22, 0, .73, 1)),
 'toalhinha-1': ('TOALHINHA-ESCOLAR-01.jpeg', (.08, 0, .50, 1)), 'toalhinha-2': ('TOALHINHA-ESCOLAR-02.jpeg', (0, .12, 1, .87)),
 'estojo-1': ('ESTOJO-01.jpeg', (.2, 0, .76, 1)), 'kit-saquinhos-1': ('ORGANIZADOR-07.JPEG', (.02, 0, .45, 1)),
 'higiene-1': ('HIGIENE-02.jpeg', (0, .18, 1, .93)),
 # V7: kit passeio (fotos de 29/12/2026)
 'porta-fraldas-1': ('PORTA-FRALDAS-SLIM-01.png', (0, .16, 1, .775)), 'trocador-slim-1': ('TROCADOR-SLIM-01.png', (0, .10, 1, .715)),
 'necessaire-3': ('NECESSAIRE-BASICA-01.png', (0, .15, 1, .765)),
 # V8 (29/12/2026)
 'cueiro-3': ('CUEIRO-DANIEL-01.png', (0, .25, 1, .865)), 'manta-baby-1': ('MANTA-BABY-01.jpg', (.09, 0, .91, 1)),
 'fralda-luxo-3': ('FRALDA-LUXO-03.jpg', (0, .02, 1, .98)), 'fralda-basica-3': ('FRALDA-PICUETA-03.jpg', (.031, 0, .969, 1)),
 'fralda-basica-4': ('FRALDA-PICUETA-04.jpg', (.03, 0, .97, 1)), 'kit-passeio-1': ('KIT-PASSEIO-01.png', (.14, 0, .89, 1)),
}
reais = {f.lower(): f for f in os.listdir(SRC)}
def salva(im, nome):
    im = nivela(ImageOps.fit(im, (720, 960), Image.LANCZOS))
    im.save(f'{OUT}{nome}.webp', quality=80, method=6)
    im.resize((420, 560), Image.LANCZOS).save(f'{OUT}{nome}-m.webp', quality=76, method=6)
for nome, (arq, (a, b, c, d)) in F.items():
    im = ImageOps.exif_transpose(Image.open(SRC + reais[arq.lower()])).convert('RGB'); w, h = im.size
    salva(im.crop((int(a*w), int(b*h), int(c*w), int(d*h))), nome)

# kit azul: a foto vem de um story; tira o adesivo do canto antes de recortar
_k = cv2.imread(SRC + 'KIT-PASSEIO-02.png'); _h, _w = _k.shape[:2]; _m = np.zeros((_h, _w), np.uint8)
_m[int(.165 * _h):int(.225 * _h), int(.83 * _w):int(.90 * _w)] = 255
_k = cv2.inpaint(_k, _m, 9, cv2.INPAINT_TELEA)
salva(Image.fromarray(cv2.cvtColor(_k, cv2.COLOR_BGR2RGB)).crop((int(.14 * _w), int(.145 * _h), int(.865 * _w), int(.80 * _h))), 'kit-passeio-2')

def quadro(video, seg, nome, rec=(0, .1, 1, .85)):
    v = cv2.VideoCapture(SRC + video); v.set(cv2.CAP_PROP_POS_MSEC, seg * 1000); ok, f = v.read()
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); w, h = im.size
    salva(im.crop((int(rec[0]*w), int(rec[1]*h), int(rec[2]*w), int(rec[3]*h))), nome)
quadro('ROUPAO-CAPUZ-VIDEO-01.mp4', 0, 'roupao-1', (0, .06, 1, .81))
quadro('TROCADOR-VIDEO-01.mp4', 26, 'trocador-1', (0, 0, 1, .75))

# ---------- hero: a fralda do Luca sem o nome ----------
im = cv2.imread(SRC + 'FRALDA-LUXO-02.jpeg')
x0, y0, x1, y1 = 300, 450, 555, 572
roi = im[y0:y1, x0:x1].astype(np.int32)
esc = (roi.sum(2) < 560).astype(np.uint8) * 255
# a bandeirinha vermelha do barco fica
b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
esc[(r - b > 45)] = 0
esc[110:, 115:150] = 0
m = np.zeros(im.shape[:2], np.uint8); m[y0:y1, x0:x1] = cv2.dilate(esc, np.ones((9, 9), np.uint8))
m[562:, 415:450] = 0
limpo = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
# devolve a trama do tecido na área refeita
alta = im.astype(np.float32) - cv2.GaussianBlur(im, (0, 0), 4).astype(np.float32)
tr = np.roll(alta, (110, 0), (0, 1)); mm = cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32)[..., None] / 255
limpo = np.clip(limpo.astype(np.float32) + tr * mm, 0, 255).astype(np.uint8)
hero = Image.fromarray(cv2.cvtColor(limpo, cv2.COLOR_BGR2RGB)).crop((0, 60, 900, 1260))
hero = nivela(hero); hero.save(OUT + 'hero.webp', quality=86, method=6); hero.save(OUT + 'hero.jpg', quality=86)

# ---------- manta felpuda do fundo como textura contínua ----------
t = np.asarray(Image.open(SRC + 'FRALDA-LUXO-02.jpeg').convert('RGB'))[1180:1590, 60:860].astype(np.float32)
t = t - cv2.GaussianBlur(t, (0, 0), 40) + t.mean((0, 1))
h, w = t.shape[:2]; f = 80
def emenda(a, eixo):
    a = np.moveaxis(a, eixo, 0); k = np.linspace(0, 1, f)[:, None, None]
    c = a[:-f].copy(); c[:f] = a[:f] * k + a[-f:] * (1 - k); return np.moveaxis(c, 0, eixo)
t = emenda(emenda(t, 0), 1)
ref = np.asarray(hero).astype(np.float32)[-60:].mean((0, 1)); ref = np.array([226, 225, 221], np.float32); t = (t - t.mean((0, 1))) * .8 + ref
Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)).save(OUT + 'manta.webp', quality=72, method=6)
print('cor do fundo', '#%02X%02X%02X' % tuple(int(v) for v in ref))
