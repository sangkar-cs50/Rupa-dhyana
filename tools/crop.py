import subprocess, numpy as np
from PIL import Image
from scipy import ndimage as nd
import sys, json
pages = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {2:59,3:60,4:61,5:62,6:63,7:64,8:65,9:66,10:67,11:68,12:69,15:70,16:71,17:72,18:73,19:74,20:75,21:76,22:77,23:78,24:79,25:80,26:81,27:82,28:83,29:84,30:85,31:86,32:87,33:88,34:89}
PDF='/mnt/user-data/uploads/4ba0f654-Rupa_Dhyana_Ratnavali.pdf'
PFX = sys.argv[2] if len(sys.argv) > 2 else 'd'
for no, pg in pages.items():
    no = int(no)
    subprocess.run(['pdftoppm','-r','200','-f',str(pg),'-l',str(pg),'-png','-gray',PDF,f'/tmp/r'],check=True)
    im = Image.open(f'/tmp/r-{pg:03d}.png').convert('L'); a = np.array(im); H, W = a.shape
    # caption: tesseract boxes in bottom 40%
    y0 = int(H*.6); Image.fromarray(a[y0:]).save('/tmp/b.png')
    tsv = subprocess.run(['tesseract','/tmp/b.png','-','tsv'],capture_output=True,text=True).stdout.splitlines()[1:]
    cap = H
    for line in tsv:
        f = line.split('\t')
        if len(f) == 12 and f[11].strip() and (f[11].strip().lower().startswith('no') or 'ganap' in f[11].lower() or f[11].strip().startswith('Sri')):
            try:
                if float(f[10]) > 40: cap = min(cap, y0 + int(f[7]))
            except: pass
    ink = a < 150
    ink[:int(H*.075)] = False; ink[cap-8:] = False
    lab, n = nd.label(nd.binary_dilation(ink, iterations=6))
    objs = nd.find_objects(lab); sizes = nd.sum(ink, lab, range(1, n+1))
    big = int(np.argmax(sizes)); bs = objs[big]
    T, B, L, R = bs[0].start, bs[0].stop, bs[1].start, bs[1].stop
    mx, my = int(W*.03), int(H*.02)
    keep = []
    for i, o in enumerate(objs):
        if sizes[i] < 60: continue
        cy = (o[0].start+o[0].stop)/2; cx = (o[1].start+o[1].stop)/2
        hgt = o[0].stop-o[0].start; wid = o[1].stop-o[1].start
        if hgt > H*.3 and wid < 12: continue      # scan-edge line
        if T-my <= cy <= B+my and L-mx <= cx <= R+mx: keep.append(i+1)
    m = np.isin(lab, keep)
    ys, xs = np.nonzero(m)
    t, b, l, r = ys.min(), ys.max(), xs.min(), xs.max()
    p = 14
    crop = im.crop((max(0,l-p), max(0,t-p), min(W,r+p), min(H,b+p)))
    crop = crop.point(lambda v: 255 if v > 200 else v)
    crop.thumbnail((760, 1200))
    crop.save(f'/home/claude/gp/{PFX}{no:02d}.png', optimize=True)
    print(no, pg, crop.size, 'cap', cap, H)
