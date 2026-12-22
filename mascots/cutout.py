"""cutout.py IN.png OUT.png -- make a render's white background transparent.

The background is the near-white region CONNECTED TO THE IMAGE EDGE, so the zebra's white
stripes (enclosed by black outlines) stay opaque. Then: crop to the figure with a margin,
and soften the edge by one pixel. Refuses (exit 2) when the result is implausible: the
edge-connected region must be most of the image (a render on a coloured background would
otherwise come out as a rectangle) and the figure must be a real fraction of it."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(np.int16)
lo = a.min(axis=2)
hi = a.max(axis=2)
whiteish = (lo >= 228) & ((hi - lo) <= 18)          # bright and nearly grey
lab, n = ndimage.label(whiteish)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
frac_bg = bg.mean()
if frac_bg < 0.35:
    print(f"cutout: REFUSING {src}: only {frac_bg:.0%} of the image is edge-connected white -- not a white-background render")
    sys.exit(2)
fig = ~bg
# drop specks: figure components far smaller than the largest one
fl, fn = ndimage.label(fig)
if fn > 1:
    sizes = ndimage.sum(fig, fl, range(1, fn + 1))
    keep = np.zeros(fn + 1, bool)
    keep[1:] = sizes >= max(sizes.max() * 0.002, 40)
    fig = keep[fl]
if fig.mean() < 0.03:
    print(f"cutout: REFUSING {src}: the figure is {fig.mean():.1%} of the image")
    sys.exit(2)
alpha = Image.fromarray((fig * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
rgba = im.convert("RGBA")
rgba.putalpha(alpha)
ys, xs = np.where(fig)
m = 12
box = (max(xs.min() - m, 0), max(ys.min() - m, 0), min(xs.max() + m + 1, im.width), min(ys.max() + m + 1, im.height))
rgba.crop(box).save(dst)
print(f"cutout: {src} -> {dst}  background {frac_bg:.0%}, figure box {box[2]-box[0]}x{box[3]-box[1]}")
