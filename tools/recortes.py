"""Gera os recortes dos cards a partir das imagens do site.

Uso: swift tools/segment.swift MASCARAS mascote.png hero-familia.png
     python3 tools/recortes.py ../DFES/site/src/assets MASCARAS assets
(a pasta MASCARAS precisa existir; venv com numpy e opencv-python-headless)
"""
import sys
from pathlib import Path

import cv2
import numpy as np

photos, masks, out = map(Path, sys.argv[1:4])

# card: (arquivo, ganho de brilho)
CUTS = {
    "mascote": ("mascote.png", 1.0),
    "consorcios": ("hero-familia.png", 1.22),
}

for name, (photo, gain) in CUTS.items():
    img = cv2.imread(str(photos / photo))
    mask = cv2.imread(str(masks / f"{Path(photo).stem}-mask1.png"), cv2.IMREAD_GRAYSCALE)
    h, w = img.shape[:2]
    mask = cv2.resize(mask, (w, h))
    mask = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    img = cv2.convertScaleAbs(img, alpha=gain)
    # tira o pedaço do triângulo de fundo que a máscara leva junto com o mascote
    if name == "mascote":
        keep = np.zeros_like(mask)
        poly = [(0, 0), (455, 0), (455, 300), (465, 385), (530, 385), (540, 460), (600, 590),
                (590, 660), (540, 690), (470, 690), (420, 720), (400, 790), (500, 800), (500, 906), (0, 906)]
        cv2.fillPoly(keep, [np.array(poly)], 255)
        mask = cv2.bitwise_and(mask, keep)
    rgba = np.dstack([img, mask])
    ys, xs = np.where(mask > 20)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    # a família da hero é de corpo inteiro: no card fica da cintura para cima
    if name == "consorcios":
        rgba = rgba[: int(rgba.shape[0] * 0.64)]
    ch, cw = rgba.shape[:2]
    target = min(420, ch)
    rgba = cv2.resize(rgba, (round(cw * target / ch), target), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(out / f"{name}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 80])
    print(name, rgba.shape[1], rgba.shape[0])
