# Tira o nome bordado de algumas fotos para o site bordar o nome da visitante no lugar.
# Uso: python _fonte/v3/limpar_nomes.py   (depois de fotos.py). Saída: img/v3/<foto>-limpa.webp
import numpy as np, cv2
from PIL import Image
D = 'img/v3/'
# foto: (caixa do nome, limiar, retalho limpo do mesmo tecido, modo), medidas numa foto de 480 x 640
ABERTO = {'tag-1', 'tag-2', 'toalha-ludica-2', 'toalhinha-2'}
P = {
 'toalha-fralda-3': ((76, 160, 428, 390), 15, (110, 392, 450, 470), 'dif'),
 'naninha-1': ((118, 446, 338, 520), 16, None, 'dif'),
 'fralda-luxo-1': ((150, 208, 294, 273), 26, (100, 150, 290, 205), 'dif'),
 'manta-1': ((112, 412, 450, 545), 0, None, 'rosa'),
 'cueiro-1': ((62, 208, 290, 330), 9, (60, 150, 250, 205), 'dif'),
 'toalha-simples-1': ((3, 227, 428, 516), 11, (43, 520, 423, 582), 'dif'),
 'porta-fraldas-1': ([(0.52, 0.48, 0.876, 0.648)], 18, (0.55, 0.385, 0.85, 0.47), 'dif'),
 'trocador-slim-1': ([(0.55, 0.49, 0.935, 0.668)], 18, (0.6, 0.4, 0.9, 0.485), 'dif'),
 'necessaire-3': ([(0.495, 0.47, 0.865, 0.635)], 18, (0.55, 0.365, 0.85, 0.46), 'dif'),
 'cueiro-3': ([(0.12, 0.56, 0.86, 0.76)], 12, None, 'dif'),
 'manta-baby-1': ([(0, 0.49, 0.45, 0.78), (0.45, 0.53, 0.68, 0.78)], 0, (0.66, 0.62, 0.88, 0.74), 'verde'),
 'estojo-2': ([(0.25, 0.39, 0.8, 0.585)], 12, None, 'dif'),
 'kit-passeio-1': ([(0.36, 0.16, 0.605, 0.255), (0.655, 0.375, 1.0, 0.47), (0.528, 0.66, 0.96, 0.8)], 20, (0.64, 0.55, 0.92, 0.625), 'dif'),
}
for nome, (cx, lim, ret, modo) in P.items():
    im = cv2.cvtColor(np.asarray(Image.open(D + nome + '.webp').convert('RGB')), cv2.COLOR_RGB2BGR)
    cxs = [tuple(int(v * (720 if i % 2 == 0 else 960)) for i, v in enumerate(c)) for c in cx] if isinstance(cx, list) else [tuple(int(v * 1.5) for v in cx)]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    if modo == 'rosa':                                  # linha pink forte sobre manta clara
        h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((h[..., 0] > 155) | (h[..., 0] < 4)) & (h[..., 1] > 88)
    elif modo == 'verde':                               # linha verde forte sobre plush menta
        h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = (h[..., 0] > 38) & (h[..., 0] < 82) & (h[..., 1] > 110)
    else:                                               # o que foge da cor média do tecido em volta
        fundo = cv2.medianBlur(im, 151); fl = cv2.cvtColor(fundo, cv2.COLOR_BGR2LAB).astype(np.float32)
        m = np.sqrt(((cv2.GaussianBlur(lab, (0, 0), 1.2) - fl) ** 2).sum(2)) > lim
    k = np.zeros(im.shape[:2], np.uint8)
    for x0, y0, x1, y1 in cxs: k[y0:y1, x0:x1] = m[y0:y1, x0:x1].astype(np.uint8) * 255
    if nome == 'cueiro-1' and 'cueiro-1' not in ABERTO:                              # não encosta na fita rosa
        yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; k[yy > 486 - .15 * (xx - 70)] = 0
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    if isinstance(cx, list):                            # não passa da caixa: protege a borda da peça
        lim_k = np.zeros_like(k)
        for x0, y0, x1, y1 in cxs: lim_k[max(0, y0 - 5):y1 + 5, max(0, x0 - 5):x1 + 5] = 255
        k &= lim_k
    p = cv2.inpaint(im, k, 6, cv2.INPAINT_TELEA).astype(np.float32)
    dentro = cv2.GaussianBlur(k, (0, 0), 2.2).astype(np.float32)[..., None] / 255
    if nome in ('toalha-fralda-3', 'toalha-simples-1'): p = np.where(k[..., None] > 0, cv2.medianBlur(p.astype(np.uint8), 81), p).astype(np.float32)
    if ret:                                             # devolve a trama do próprio tecido
        a, b, c, d = [int(v * (720 if i % 2 == 0 else 960)) for i, v in enumerate(ret)] if max(ret) <= 1 else [int(v * 1.5) for v in ret]; t = im[b:d, a:c].astype(np.float32); t -= cv2.GaussianBlur(t, (0, 0), 7)
        t = np.concatenate([t, t[::-1]], 0); t = np.concatenate([t, t[:, ::-1]], 1)
        n = (im.shape[0] // t.shape[0] + 2, im.shape[1] // t.shape[1] + 2, 1)
        t = np.tile(t, n)[:im.shape[0], :im.shape[1]]; suave = cv2.GaussianBlur(p, (0, 0), 7)
    else:
        rng = np.random.default_rng(4); t = cv2.GaussianBlur(rng.normal(0, 5, im.shape[:2] + (1,)).astype(np.float32), (0, 0), .8)[..., None]; suave = cv2.GaussianBlur(p, (0, 0), 2)
    f = np.clip(im * (1 - dentro) + (suave + t) * dentro, 0, 255).astype(np.uint8)
    Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).save(D + nome + '-limpa.webp', quality=80, method=6)
print(len(P), 'fotos limpas')
