"""docs/path/land.webp, the land under The Path of Jesus, shaded from docs/scene/land.webp. Run from the repo: python3 tools/scenery/path.py"""
import math
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "tools")
import the_path as t

im = np.asarray(Image.open("docs/scene/land.webp").convert("RGB")).astype(float)
h, w = im.shape[:2]
X = lambda lon: (lon + 180) / 360 * 1024
Y = lambda lat: (1 - t.mercator(lat) / math.pi) / 2 * 1024
x0, x1, y0, y1 = int(X(34)), int(X(36.6)) + 1, int(Y(33.9)), int(Y(30.9)) + 1  # the tiles terrain.py joined
box = [round(v) for v in ((X(t.W) - x0) / (x1 - x0) * w, (Y(t.N) - y0) / (y1 - y0) * h, (X(t.E) - x0) / (x1 - x0) * w, (Y(t.S) - y0) / (y1 - y0) * h)]
n, high = im[..., :2] / 127.5 - 1, im[..., 2]
light = np.clip(-.55 * n[..., 0] - .55 * n[..., 1] + .63 * np.sqrt(np.clip(1 - (n ** 2).sum(-1), 0, 1)), 0, 1)
tone = (np.clip((light - .15) / .85, 0, 1) * (.45 + .55 * np.clip((high - 60) / 195, 0, 1)))[..., None]
c = np.array([22, 30, 42.]) * (1 - tone) + np.array([178, 150, 112.]) * tone
c[high < 30] = 10, 20, 34
out = Image.fromarray(c.clip(0, 255).astype("uint8")).crop(box).resize((t.WIDE * 2, t.HIGH * 2), Image.LANCZOS)
edge = lambda k: np.clip(np.minimum(np.arange(k), np.arange(k)[::-1]) / 190, 0, 1)
fade = edge(out.height)[:, None] * edge(out.width)[None]
out.putalpha(Image.fromarray((fade * fade * (3 - 2 * fade) * 255).astype("uint8")))
out.save("docs/path/land.webp", quality=80, method=6)
