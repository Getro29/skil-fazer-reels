"""Endireita um produto plano (carta, capa, caixa, cardapio) fotografado na mao e calcula a posicao 3D dele na foto.
python recortar.py FOTO PASTA "x,y x,y x,y x,y" LARGURA_MM ALTURA_MM
Cantos em pixels da foto: superior esquerdo, superior direito, inferior direito, inferior esquerdo (onde as retas se
encontrariam, se o canto for redondo). A foto vira 1080x1920 (corte central). Gera reta.png, foto1.jpg, foto0.jpg
(foto sem o produto, para ficar desfocada atras) e pose.js (window.POSE: f, R, t para a camera de cena.js)."""
import json, sys
from pathlib import Path
import cv2, numpy as np
foto, pasta, cantos, lw, lh = sys.argv[1], Path(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
pasta.mkdir(parents=True, exist_ok=True)
im = cv2.imread(foto); C = np.float32([[float(v) for v in p.split(",")] for p in cantos.split()]); assert C.shape == (4, 2)
W, H = 1260, round(1260 * lh / lw)
r = cv2.warpPerspective(im, cv2.getPerspectiveTransform(C, np.float32([[0, 0], [W, 0], [W, H], [0, H]])), (W, H), flags=cv2.INTER_LANCZOS4)
cv2.imwrite(str(pasta / "reta.png"), r)
e = max(1080 / im.shape[1], 1920 / im.shape[0]); g = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC)
dx, dy = (g.shape[1] - 1080) // 2, (g.shape[0] - 1920) // 2; g = g[dy:dy + 1920, dx:dx + 1080]; p = C * e - [dx, dy]
cv2.imwrite(str(pasta / "foto1.jpg"), g, [1, 95])
c = p.mean(0); hm = np.zeros((1920, 1080), np.uint8); cv2.fillPoly(hm, [(c + (p - c) * 1.07).astype(int)], 255)
i = cv2.inpaint(cv2.resize(g, (270, 480)), cv2.resize(hm, (270, 480)), 5, cv2.INPAINT_TELEA)
i = cv2.resize(cv2.GaussianBlur(i, (0, 0), 5), (1080, 1920), interpolation=cv2.INTER_CUBIC); s = cv2.GaussianBlur(hm / 255.0, (0, 0), 5)[..., None]
cv2.imwrite(str(pasta / "foto0.jpg"), (g * (1 - s) + i * s).astype(np.uint8), [1, 93])
O = np.float32([[-lw / 2, -lh / 2, 0], [lw / 2, -lh / 2, 0], [lw / 2, lh / 2, 0], [-lw / 2, lh / 2, 0]]); m = None
for F in range(1100, 5000, 50):
    K = np.float32([[F, 0, 540], [0, F, 960], [0, 0, 1]]); _, rv, tv = cv2.solvePnP(O, p.astype(np.float32), K, None)
    er = float(np.abs(cv2.projectPoints(O, rv, tv, K, None)[0][:, 0] - p).max())
    if m is None or er < m[0]: m = (er, F, rv, tv)
er, F, rv, tv = m; D = np.diag([1, -1, -1])
(pasta / "pose.js").write_text("window.POSE=" + json.dumps(dict(f=F, R=(D @ cv2.Rodrigues(rv)[0] @ D).tolist(), t=(D @ tv).ravel().tolist())))
print(f"erro de encaixe {er:.2f}px (acima de 2, confira os cantos e as medidas); produto com {np.linalg.norm(C[1] - C[0]):.0f}px de largura na foto")
