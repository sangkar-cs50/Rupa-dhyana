# Quick automatic colouring of a line drawing: body colour for the large closed areas,
# garment colour for the lap, gold for small closed shapes, stone for the pedestal,
# a warm halo behind. Usage: autocolour.py in.png out.jpg body_hex garment_hex
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd

def hx(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)

def colour(src, dst, body, garment, consort=None):
    im = Image.open(src).convert('L')
    if im.width < 900:
        im = im.resize((im.width * 3 // 2, im.height * 3 // 2), Image.LANCZOS)
    a = np.array(im).astype(float); H, W = a.shape
    ink = a < 170
    barrier = nd.binary_dilation(ink, iterations=2)
    lab, n = nd.label(~barrier)
    sizes = nd.sum(np.ones_like(lab), lab, range(n + 1))
    objs = nd.find_objects(lab)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    # pedestal: the first row (from the bottom up) where ink stops being wide horizontal mouldings
    rows = ink.mean(1)
    ys, xs = np.nonzero(ink); top, bot = ys.min(), ys.max()
    def run(row):
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0
            if cur > best: best = cur
        return best
    thick = nd.binary_dilation(ink, iterations=1)
    wide = [y for y in range(int(top + (bot - top) * .45), bot) if run(thick[y]) > W * .38]
    ped = min(wide) if wide else int(top + (bot - top) * .75)
    figH = ped - top
    A = H * W
    out = np.zeros((H, W, 3));
    yy, xx = np.mgrid[0:H, 0:W]
    cx = W / 2; cy = top + figH * .35
    d = np.sqrt(((xx - cx) / (W * .55)) ** 2 + ((yy - cy) / (figH * .7)) ** 2)
    halo = np.clip(1 - d, 0, 1)[..., None]
    bg = np.array([255, 250, 240]) * (1 - halo) + np.array([255, 214, 140]) * halo
    out[:] = bg
    B, G, GOLD, STONE = hx(body), hx(garment), hx('#d4a017'), hx('#cdb696')
    for l in range(1, n + 1):
        if l in border or objs[l - 1] is None: continue
        sl = objs[l - 1]; s = sizes[l]
        ymid = (sl[0].start + sl[0].stop) / 2
        if ymid > ped + 4: c = STONE
        elif s < A * .0009: c = GOLD
        elif ymid > top + figH * .78 and s > A * .002: c = G
        elif s > A * .0009: c = B
        else: c = GOLD
        m = lab[sl] == l
        out[sl][m] = c
    # grow colour under the thickened lines, then lay the ink on top
    filled = np.any(np.abs(out - bg) > 1, axis=2)
    for _ in range(3):
        grow = nd.grey_dilation(out, size=(3, 3, 1))
        gm = nd.binary_dilation(filled) & barrier & ~filled
        out[gm] = grow[gm]; filled |= gm
    res = out * np.clip(a / 255 * 1.1, 0, 1)[..., None]
    Image.fromarray(res.astype(np.uint8)).save(dst, quality=80, optimize=True)

if __name__ == '__main__':
    colour(*sys.argv[1:5])
