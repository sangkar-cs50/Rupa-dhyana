import json, re, shutil, sys, unicodedata
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gp')
import importlib.util
spec = importlib.util.spec_from_file_location('g', '/home/claude/gen_forms.py')
src = open('/home/claude/gen_forms.py').read().split('# section id')[0]   # just the transliterator
ns = {}; exec(src, ns); te_word = ns['te']
from ganapati_data import F, OBJ, BODY

def te(line):
    line = line.replace("||", "॥").replace("|", "।")
    out = []
    for part in re.split(r"(\s+|।|॥)", line):
        if not part or part.isspace() or part in "।॥": out.append(part); continue
        p = part.replace("'", "\u0001")
        t = te_word(p.replace("\u0001", ""))
        if "\u0001" in p:   # avagraha: written where the apostrophe stood (always word-initial here)
            t = "ఽ" + t
        out.append(t)
    t = re.sub(r"్ (?=[^\s।॥])", "్", "".join(out))
    M = {'అ': '', 'ఆ': 'ా', 'ఇ': 'ి', 'ఈ': 'ీ', 'ఉ': 'ు', 'ఊ': 'ూ', 'ఋ': 'ృ', 'ఏ': 'ే', 'ఐ': 'ై', 'ఓ': 'ో', 'ఔ': 'ౌ'}
    return re.sub(r"్([అఆఇఈఉఊఋఏఐఓఔ])", lambda m: M[m.group(1)], t)

def deva(t):
    return "".join(chr(ord(c) - 0x300) if 0x0C00 <= ord(c) <= 0x0C7F else c for c in t)

V = ['ai', 'au', 'ā', 'ī', 'ū', 'ṛ', 'ṝ', 'ḷ', 'a', 'i', 'u', 'e', 'o']
C2 = ['kh', 'gh', 'ch', 'jh', 'ṭh', 'ḍh', 'th', 'dh', 'ph', 'bh']
def syll(word):
    w = unicodedata.normalize('NFC', word.lower()); toks, i = [], 0
    while i < len(w):
        for v in V:
            if w.startswith(v, i): toks.append(('V', v)); i += len(v); break
        else:
            for c in C2:
                if w.startswith(c, i): toks.append(('C', c)); i += 2; break
            else:
                ch = w[i]; toks.append(('M' if ch in 'ṃḥ' else 'C', ch)); i += 1
    sy, cur, pend = [], '', []
    for k, t in toks:
        if k == 'C': pend.append(t)
        elif k == 'M': cur += ''.join(pend) + t; pend = []
        else:
            if sy or cur:
                if len(pend) >= 2: cur += pend[0]; pend = pend[1:]
                sy.append(cur); cur = ''
            cur = ''.join(pend) + t; pend = []
    cur += ''.join(pend); sy.append(cur)
    return '·'.join(s for s in sy if s)

def roman(s):
    s = unicodedata.normalize('NFC', s)
    for a, b in [('ā', 'aa'), ('ī', 'ee'), ('ū', 'oo'), ('ṛ', 'ri'), ('ṝ', 'ree'), ('ś', 'sh'), ('ṣ', 'sh'), ('ṃ', 'm'), ('ṁ', 'm'),
                 ('ḥ', 'h'), ('ṅ', 'n'), ('ñ', 'n'), ('ṇ', 'n'), ('ṭ', 't'), ('ḍ', 'd'), ('c', 'ch'), ('chh', 'chh'), ("'", '')]:
        s = s.replace(a, b)
    return re.sub(r'[|-]+', ' ', s).strip()

NUM = {4: 'Four', 6: 'Six', 8: 'Eight', 10: 'Ten', 12: 'Twelve', 16: 'Sixteen'}
POST = {'seated': 'Seated on a stepped square pedestal (pīṭha), one leg folded and the other resting down.',
        'lotus': 'Seated on a lotus throne, one leg folded and the other resting down.',
        'standing': 'Standing upright on a lotus base, weight slightly on one leg.',
        'dancing': 'Dancing on one bent leg on a lotus base, the other leg lifted, body swaying.',
        'yoga': 'Seated in yoga posture, the knees held by a yoga band (yoga-paṭṭa).',
        'tribhanga': 'Standing gracefully in the threefold bend (tribhaṅga) on a lotus base.'}

def hands(f):
    out = []
    side = {'R': "Right", 'L': "Left"}
    ORD = ['1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th']
    pos = lambda n, k: ['lower', 'upper'][k] if n == 2 else (['lower', 'middle', 'upper'][k] if n == 3 else f'{ORD[k]} from bottom')
    if f.get('goddess'):
        for s in 'RL':
            o = OBJ[f[s][0]]; out.append([f"{side[s]} hand", o[0], o[1] or BODY[f['body']][1], o[2]])
        return out
    for s in 'RL':
        lst = f[s]; n = len(lst)
        for k, key in enumerate(lst):
            o = OBJ[key]
            out.append([f"{side[s]}, {pos(n, k)}", o[0], o[1] or BODY[f['body']][1], o[2]])
    if f.get('T'):
        o = OBJ[f['T']]; out.append(['Trunk', o[0], o[1], o[2]])
    return out

MASS = ('ears', 'sesame', 'reed', 'rice', 'sugarcane')
def art(n):
    n = n.replace('own tusk', 'his tusk')
    if n.startswith(('his ', 'embraces', 'raised', 'hangs')): return n
    if 'mudrā' in n: return 'the ' + {'abhaya mudrā': 'fear-not gesture', 'varada mudrā': 'boon-giving gesture'}.get(n, n)
    if n.startswith(MASS): return n
    return ('an ' if n[0] in 'aeiou' else 'a ') + n
def listing(keys):
    names = [art(OBJ[k][0].split(' (')[0].lower()) for k in keys]
    return ', '.join(names[:-1]) + (' and ' + names[-1] if len(names) > 1 else names[0])

def steps(f):
    who = 'her' if f.get('goddess') else 'him'
    p = f['posture']; faces = f.get('faces', 1); n = f['arms']
    st = [["Mark the frame", "Draw a vertical centre line and a box for the whole figure. " + ("A standing figure is about 2½ units wide and 7 tall." if p in ('standing', 'dancing', 'tribhanga') else "A seated figure is about 4 units wide and 6 tall.") + " Keep the body symmetrical about the line, except for the hands" + (" and the dancing legs." if p == 'dancing' else ".")]]
    base = {'lotus': "a lotus throne: a flat seed-pod top with two rows of petals below, on a stepped base",
            'standing': "a round lotus base on a low stepped plinth", 'dancing': "a round lotus base on a low stepped plinth",
            'tribhanga': "a round lotus base", 'yoga': "a stepped square pedestal", 'seated': "a stepped square pedestal of three or four tiers"}[p]
    v = f.get('vehicle')
    st.append(["Block the base", f"Use the {'bottom of the box' if p in ('standing', 'dancing', 'tribhanga') else 'bottom third'} for {base}." + (" Leave room in front for the mouse." if v == 'mouse' else "") + (" Draw the lion beneath, walking to one side, with Gaṇeśa seated on its back." if v == 'lion' else "")])
    if f.get('goddess'):
        st.append(["Rough in the figure", "Sketch a slender body: oval head, narrow waist and broad hips, with the hips pushed to one side, the chest to the other and the head tilted, to make the threefold bend."])
        st.append(["Face and crown", "Draw one face with two large almond eyes and a calm smile, and a tall crown " + ("set with nine gems." if f['no'] == 34 else "edged with pearls.")])
    else:
        body = {'standing': "Draw a big round belly with the chest above it, and two sturdy legs standing straight.",
                'dancing': "Draw a big round belly tilted to one side, the standing leg bent at the knee and the other leg lifted and turned out.",
                'yoga': "Draw a big round belly with the chest above it, both legs crossed in front with the knees raised, and the yoga band looped round the knees and back.",
                }.get(p, "Draw a large round belly resting on the seat with a smaller oval chest above it. Add the folded leg across the seat and the other leg resting down the front.")
        st.append(["Rough in the body", body])
        head = "Place a rounded elephant head on the chest, about as wide as the chest, with broad fan-shaped ears."
        if faces == 2: head = "Draw two elephant heads side by side, turned slightly outwards, sharing one crown line."
        if faces == 3: head = "Draw three elephant heads: one facing front and one turned to each side."
        if faces == 4: head = "Draw four elephant heads: three visible from the front and the fourth implied behind."
        if faces == 5: head = "Draw five elephant heads: four in a row facing the four directions and the fifth above them."
        if f.get('faceNote'): head = "Draw " + f['faceNote'] + ", with a full mane framing it."
        trunk = f"The trunk curls down over the belly" + (f", holding {art(OBJ[f['T']][0].split(' (')[0].lower())} in its tip." if f.get('T') else ".")
        st.append(["Head and trunk", head + " " + trunk])
    if n == 2:
        r, l = f['R'][0], f['L'][0]
        say = lambda k, side: f"the {side} hand hangs down gracefully" if k == 'down' else f"the {side} hand holds {art(OBJ[k][0].split(' (')[0].lower())}"
        st.append(["Arms", f"Draw two arms: {say(r, 'right')}, and {say(l, 'left')}."])
    else:
        st.append([f"{NUM[n]} arms", f"Fan the {n} arms evenly from the shoulders, the lowest near the knees and the highest above the shoulders. "
                   f"Counting from the bottom up on his right (your left): {listing(f['R'])}. On his left: {listing(f['L'])}."])
    if f.get('consort'):
        st.append(["The goddess", f"Add {f['consort']}. Draw her about two-thirds of his height, turned slightly towards him."])
    st.append(["Crown and ornaments", "Draw a tall, tapering crown in stacked rings" + (" with a crescent moon" if 'candra' in ' '.join(f['verse']) or 'indu' in ' '.join(f['verse']) or 'śaśi' in ' '.join(f['verse']) else "") + ", then the necklaces, armlets, bracelets, waist belt" + (" and anklets" if f.get('goddess') else ", anklets and the sacred thread across the chest") + "."])
    st.append(["Ink and colour", f"Ink the final lines, erase the guides and colour {who} using the guide below."])
    return st

def details(f):
    d = [["Posture", POST[f['posture']]]]
    if f.get('goddess'):
        d.append(["Arms", "Two arms."])
    else:
        d.append(["Arms and faces", f"{f['arms']} arms, " + {1: 'one elephant face', 2: 'two elephant faces', 3: 'three elephant faces', 4: 'four elephant faces', 5: 'five elephant faces'}[f.get('faces', 1)] + ('' if not f.get('faceNote') else f" ({f['faceNote']})") + "."])
    if f.get('vehicle'): d.append(["Vāhana", {'mouse': 'A mouse (mūṣika).', 'lion': 'A lion (siṃha).'}[f['vehicle']]])
    if f.get('consort'): d.append(["Companion", f['consort'][0].upper() + f['consort'][1:] + "."])
    d.append(["Colour", f"The book gives the body colour as {BODY[f['body']][0].lower()}" + (" (a traditional choice; the book does not name it)" if f.get('bodySource') == 'custom' else "") + "."])
    if f.get('note'): d.append(["Note", f['note']])
    return d

def palette(f):
    b = BODY[f['body']]
    p = [["Body (skin)", b[1], b[2][0].upper() + b[2][1:], f.get('bodySource', 'book')]]
    g = f.get('garments')
    p.append([g[0] if g else "Garments", g[1] if g else ('#f0c419' if f['body'] not in ('yellow', 'turmeric', 'gold', 'moltengold', 'pingala') else '#b22d1e'), "Silk, with a woven border", 'book' if g else 'custom'])
    p.append(["Crown & jewellery", "#d4a017", "Gold, with red or green gem dots", "custom"])
    if f.get('consortColour'): p.append([f['consortColour'][0], f['consortColour'][1], "As the verse describes her", "book"])
    seen = set()
    for k in [f.get('T')] + f['R'] + f['L']:
        if not k or OBJ[k][1] is None or k in seen: continue
        seen.add(k); o = OBJ[k]
        p.append([o[0].split(' (')[0], o[1], o[2], 'custom'])
        if len(p) >= 9: break
    return p

data = json.load(open('/home/claude/repo/data/forms.json'))
gan = [x for x in data['forms'] if x['section'] == 'ganapati']
by_no = {x['no']: x for x in gan}
for f in F:
    e = by_no[f['no']]
    fid = e['id']
    lines = f['verse']
    tel = [te(l) for l in lines]
    entry = {
        'id': fid, 'no': f['no'], 'section': 'ganapati', 'status': 'complete',
        'name': e['name'], 'tagline': f['tag'], 'bookPage': f['page'],
        'verse': {'te': tel, 'de': [deva(t) for t in tel], 'la': lines},
        'speech': [{'te': re.sub(r'[।॥]', '', t).strip(), 'hi': re.sub(r'[।॥]', '', deva(t)).strip(), 'en': roman(l.replace('|', ''))} for t, l in zip(tel, lines)],
        'meaning': f['meaning'],
        'words': [[deva(te(w)), syll(w), m, te(w), deva(te(w)), roman(w)] for w, m in (x.split('=') for x in f['words'].split(';'))],
        'handsNote': ("The book describes her hands as follows." if f.get('goddess') else "The book counts the hands from the bottom up, starting on the god's own right side. In the picture, his right side is on your left.") + (" " + f['extra'] if f.get('extra') else ""),
        'hands': hands(f), 'steps': steps(f), 'details': details(f),
        'colourNote': f"The book gives the body colour as {BODY[f['body']][0].lower()}" + (" is not named in the book; red is the traditional choice" if f.get('bodySource') == 'custom' else "") + ". Fill the large areas first, then the objects in the hands, and finish with the gold ornaments.",
        'palette': palette(f),
    }
    if f.get('goddess'): entry['goddessForm'] = True
    if f.get('bodySource') == 'custom':
        entry['colourNote'] = "The book does not name a body colour for this form; red is the traditional choice. Fill the large areas first, then the objects in the hands, and finish with the gold ornaments."
    vid = f.get('video')
    entry['video'] = {'youtube': vid[0], 'title': vid[1], 'start': 0, 'end': 0} if vid else {'youtube': '1hR8uC7DzDM', 'title': 'All 32 Gaṇapati dhyāna mantras', 'start': 0, 'end': 0, 'shared': True}
    if f['d']:
        img = f"images/drawings/{fid}.png"
        if f['no'] == 35:
            img = f"images/drawings/{by_no[34]['id']}.png"
        else:
            shutil.copy(f"/home/claude/gp/d{f['d']:02d}.png", f"/home/claude/repo/{img}")
        from PIL import Image
        w, h = Image.open(f"/home/claude/repo/{img}").size
        entry['images'] = {'drawing': img, 'drawingRatio': [w, h], 'proportion': None if f.get('goddess') else 'ganapati-panca-tala'}
    else:
        entry['images'] = {'drawing': None, 'proportion': 'ganapati-panca-tala'}
    data['forms'][data['forms'].index(e)] = entry
json.dump(data, open('/home/claude/repo/data/forms.json', 'w'), ensure_ascii=False, indent=1)
# show a sample
s = next(x for x in data['forms'] if x['no'] == 17 and x['section'] == 'ganapati')
print(json.dumps({k: s[k] for k in ('verse', 'words')}, ensure_ascii=False, indent=0)[:2500])
print(json.dumps(s['steps'], ensure_ascii=False)[:1500])
