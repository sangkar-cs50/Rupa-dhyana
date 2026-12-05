# Usage: build_section.py <section> <data module> <drawing prefix> <proportion id or ''> [colour]
import json, sys, shutil
sys.path.insert(0, '/home/claude/gp')
import gen, importlib
from autocolour import colour
from PIL import Image
sec, mod, pfx, prop = sys.argv[1:5]
F = importlib.import_module(mod).F
p = '/home/claude/repo/data/forms.json'
d = json.load(open(p))
cur = {f['no']: f for f in d['forms'] if f['section'] == sec}
for f in F:
    e = cur[f['no']]
    entry = gen.make_entry(f, e, sec, prop or None)
    src = f"/home/claude/gp/{pfx}{f.get('d', f['no']):02d}.png"
    if f.get('d', f['no']) is not None:
        try:
            img = f"images/drawings/{e['id']}.png"; shutil.copy(src, f"/home/claude/repo/{img}")
            w, h = Image.open(f"/home/claude/repo/{img}").size
            entry['images'].update(drawing=img, drawingRatio=[w, h])
            out = f"images/coloured/{e['id']}.jpg"
            gar = (f.get('garments') or (None, '#b22d1e' if f['body'] in ('yellow', 'turmeric', 'gold', 'moltengold', 'pingala') else '#f0c419'))[1]
            colour(f"/home/claude/repo/{img}", f"/home/claude/repo/{out}", gen.BODY[f['body']][1], gar)
            im = Image.open(f"/home/claude/repo/{out}"); im.thumbnail((760, 1200), Image.LANCZOS); im.save(f"/home/claude/repo/{out}", quality=74, optimize=True, progressive=True)
            entry['images']['coloured'] = out
        except FileNotFoundError:
            pass
    if f.get('name'): entry['name'] = dict(e['name'], **f['name'])
    d['forms'][d['forms'].index(e)] = entry
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
print('built', len(F))
