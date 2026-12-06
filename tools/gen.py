import json, re, shutil, sys, unicodedata
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gp')
import importlib.util
spec = importlib.util.spec_from_file_location('g', '/home/claude/gen_forms.py')
src = open('/home/claude/gen_forms.py').read().split('# section id')[0]   # just the transliterator
ns = {}; exec(src, ns); te_word = ns['te']
from ganapati_data import OBJ, BODY
OBJ.update({
 'vajra': ('Thunderbolt (vajra)', '#d4a017', 'Gold'),
 'shield': ('Shield (kheṭaka)', '#8c6d46', 'Leather brown'),
 'cock': ('Rooster (kukkuṭa)', '#c0392b', 'Red and gold'),
 'cockbanner': ('Rooster banner (kukkuṭa-dhvaja)', '#c0392b', 'Red pennant'),
 'bell': ('Bell (ghaṇṭā)', '#d4a017', 'Bronze'),
 'chisel': ('Chisel (ṭaṅka)', '#9aa3a8', 'Steel'),
 'pestle': ('Pestle (musala)', '#8a5a2b', 'Wood'),
 'hip': ('Rests on the hip (kaṭi-hasta)', None, 'Hand on the waist'),
 'spear': ('Spear (śakti / vel)', '#9aa3a8', 'Steel leaf-shaped blade'),
})
OBJ.update({'broom': ('Broom (mārjanī)', '#c8a46a', 'Straw'), 'stylus': ('Stylus (lekhanī)', '#8a5a2b', 'Wood and iron')})
OBJ.update({'drum': ('Kettle-drum (bherī)', '#8a5a2b', 'Wood and hide'), 'bhindi': ('Javelin (bhiṇḍipāla)', '#9aa3a8', 'Iron'), 'sheath': ('Sword-sheath (kośa)', '#6b4226', 'Leather'), 'pattisa': ('Spear-axe (paṭṭiśa)', '#9aa3a8', 'Steel'), 'myna': ('Myna bird (śārikā)', '#3a3a3a', 'Black with a yellow beak')})
OBJ.update({'mirror': ('Mirror (ādarśa)', '#c0c7cc', 'Polished silver'), 'oar': ('Jewelled oar (aritra)', '#d4a017', 'Gold'), 'tongue': ("An enemy's tongue (jihvā)", '#c0392b', 'Red'), 'ladle': ('Ladle (darvī)', '#d4a017', 'Gold'), 'deer': ('Deer (hariṇa)', '#b98a55', 'Fawn'), 'vessel': ('Vessel (kalaśa)', '#b87333', 'Copper')})
OBJ.update({
 'flowerarrows': ('Five flower arrows (puṣpa-bāṇa)', '#e86a8f', 'Pink-tipped'), 'plough': ('Plough (hala)', '#8a5a2b', 'Wood and iron'),
 'head': ('Severed head (śiras)', '#8c6d5a', 'Dark'), 'bhushundi': ('Bhuśuṇḍī (sling-weapon)', '#7d6b5d', 'Iron'), 'parigha': ('Iron club (parigha)', '#6d6d6d', 'Iron'),
 'sruk': ('Sacrificial ladle (sruk)', '#a0522d', 'Wood'), 'sruva': ('Small ladle (sruva)', '#a0522d', 'Wood'), 'deerskin': ('Black-buck skin (kṛṣṇājina)', '#6b5a4a', 'Speckled brown'),
 'fire': ('Fire (agni)', '#f07c1b', 'Flame orange'), 'damaru': ('Drum (ḍamaru)', '#8a5a2b', 'Wood and hide'), 'skull': ('Skull-cup (kapāla)', '#e8e0cf', 'Bone white'),
 'mudra': ('A hand gesture (mudrā)', None, 'Fingers in a mudrā'), 'cintamani': ('Wish-fulfilling gem (cintāmaṇi)', '#3fa7d6', 'Glowing blue'), 'kajjala': ('Siddhāñjana (magic collyrium)', '#2b2b33', 'Black in a small pot'),
 'tomara': ('Javelin (tomara)', '#9aa3a8', 'Steel'), 'flowerball': ('Flower ball (puṣpa-kanduka)', '#e86a8f', 'Pink'), 'firearrow': ('Fire arrow', '#f07c1b', 'Flaming'),
 'firesword': ('Fire sword', '#f07c1b', 'Flaming'), 'firebow': ('Fire bow', '#f07c1b', 'Flaming'), 'firedisc': ('Fire-disc shield', '#f07c1b', 'Flaming'),
 'drinkvessel': ('Drinking vessel (pāna-pātra)', '#c8a46a', 'Gold cup'), 'honeyvessel': ('Vessel of honey (madhu-pātra)', '#c8a46a', 'Gold cup'), 'redlily': ('Red water-lily (kalhāra)', '#d94a5a', 'Red'),
 'goldhorn': ('Golden horn (hema-śṛṅga)', '#d4a017', 'Gold'), 'moon': ('The moon (hima-kiraṇa)', '#f4f1e6', 'Silver white'), 'chowrie': ('Fly-whisk (cāmara)', '#f3efe3', 'White'),
 'knife': ('Knife (kartrikā)', '#9aa3a8', 'Steel'), 'darbha': ('Darbha grass', '#a3b18a', 'Pale green'), 'weapons': ('Her weapons (āyudha)', '#9aa3a8', 'As the verse says'),
 'jnana': ('Jñāna mudrā (gesture of knowledge)', None, 'Thumb and forefinger joined'), 'wealth': ('Wealth (dhana)', '#d4a017', 'Gold coins'),
})
BODY.update({'patala': ('Pāṭala (rose-pink)', '#e07a6a', 'rose-pink'), 'black': ('Kṛṣṇa (black)', '#2b2b33', 'black'), 'multi': ('Citra (many-coloured)', '#b48ac0', 'many-coloured'),'coral': ('Pravāla (coral red)', '#d9483b', 'coral red'), 'lotusred': ('Padma (red-lotus pink)', '#e0604a', 'red like a red lotus')})
BODY.update({'smoke': ('Dhūmra (smoke-grey)', '#8d8f91', 'smoky grey'), 'babhru': ('Babhru (tawny)', '#b5733c', 'tawny brown')})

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

NUM = {2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 8: 'Eight', 10: 'Ten', 12: 'Twelve', 14: 'Fourteen', 16: 'Sixteen', 18: 'Eighteen', 20: 'Twenty'}
POST = {'seated': 'Seated on a stepped square pedestal (pīṭha), one leg folded and the other resting down.',
        'lotus': 'Seated on a lotus throne, one leg folded and the other resting down.',
        'standing': 'Standing upright on a lotus base, weight slightly on one leg.',
        'dancing': 'Dancing on one bent leg on a lotus base, the other leg lifted, body swaying.',
        'yoga': 'Seated in yoga posture, the knees held by a yoga band (yoga-paṭṭa).',
        'tribhanga': 'Standing gracefully in the threefold bend (tribhaṅga) on a lotus base.',
        'peacock': 'Seated on his peacock, its tail fanned out behind.',
        'elephant': 'Seated on a pedestal, with his elephant standing beside it.',
        'vehicle': 'Seated on her vehicle, one leg folded and one hanging.',
        'fierce': 'Seated on her mount in a fierce, upright pose.',
        'group': 'Standing at the centre of a group: the wedding of Vallī, with Brahmā and Viṣṇu attending.'}

def hands(f):
    out = []
    side = {'R': "Right", 'L': "Left"}
    ORD = ['1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th', '10th']
    pos = lambda n, k: 'hand' if n == 1 else ['lower', 'upper'][k] if n == 2 else (['lower', 'middle', 'upper'][k] if n == 3 else f'{ORD[k]} from bottom')
    if f.get('goddess'):
        for s in 'RL':
            o = OBJ[f[s][0]]; out.append([f"{side[s]} hand", o[0], o[1] or BODY[f['body']][1], o[2]])
        return out
    for s in 'RL':
        lst = f[s]; n = len(lst)
        for k, key in enumerate(lst):
            o = OBJ[key]
            out.append([f"{side[s]} {pos(n, k)}" if n == 1 else f"{side[s]}, {pos(n, k)}", o[0], o[1] or BODY[f['body']][1], o[2]])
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
    who = 'her' if f.get('goddess') or f.get('kind') == 'devi' else 'him'
    p = f['posture']; faces = f.get('faces', 1); n = f['arms']
    st = [["Mark the frame", "Draw a vertical centre line and a box for the whole figure. " + ("A standing figure is about 2½ units wide and 7 tall." if p in ('standing', 'dancing', 'tribhanga') else "A seated figure is about 4 units wide and 6 tall.") + " Keep the body symmetrical about the line, except for the hands" + (" and the dancing legs." if p == 'dancing' else ".")]]
    base = {'lotus': "a lotus throne: a flat seed-pod top with two rows of petals below, on a stepped base",
            'standing': "a round lotus base on a low stepped plinth", 'dancing': "a round lotus base on a low stepped plinth",
            'tribhanga': "a round lotus base", 'yoga': "a stepped square pedestal", 'seated': "a stepped square pedestal of three or four tiers",
            'peacock': "a low, wide base for the peacock", 'vehicle': "a low, wide base for her vehicle", 'fierce': "a low, wide base for the corpse she sits on", 'elephant': "a stepped pedestal, wide enough for the elephant beside it", 'group': "one long, low plinth for the whole group"}[p]
    v = f.get('vehicle')
    st.append(["Block the base", f"Use the {'bottom of the box' if p in ('standing', 'dancing', 'tribhanga') else 'bottom third'} for {base}." + (" Leave room in front for the mouse." if v == 'mouse' else "") + (" Draw the lion beneath, walking to one side, with Gaṇeśa seated on its back." if v == 'lion' else "")])
    if f.get('kind') in ('male', 'devi'):
        body = {'seated': "Sketch a youthful, slender body seated upright: broad shoulders, narrow waist, one leg folded on the seat and the other resting down.",
                'peacock': "Draw the peacock first, side-on with its fanned tail as a large arc behind; then seat the god upright on its back, one leg folded and one hanging.",
                'elephant': "Sketch a youthful body seated upright on the pedestal, and the elephant standing beside the base, facing outwards.",
                'group': "Lay out the three standing figures first: the god at the centre, the bride beside him and the attendant gods on either side, all on one base line."}.get(p, "Sketch a youthful, slender body standing straight: broad shoulders, narrow waist and long legs, weight evenly on both feet.")
        if f.get('kind') == 'devi':
            body = {'standing': "Sketch a graceful standing figure: narrow waist, full hips and a gentle sway.",
                    'vehicle': f"Draw her vehicle, {f.get('vehicleText', '')}, first, then seat her upright on it, one leg folded and one hanging.",
                    'fierce': "Sketch a lean, fierce figure seated on her mount, limbs angular and strong."}.get(p, "Sketch a graceful seated figure on a lotus: narrow waist and full hips, one leg folded on the seat and the other resting down.")
        st.append(["Rough in the body", body])
        fc = faces
        eyes = 'three eyes' if f.get('trinetra') else 'two almond eyes'
        head = {1: f"Draw one oval face with {eyes} and a gentle smile." if not f.get('faceNote') else f"Draw {f['faceNote']}.", 6: f"Draw six faces: three in front (centre and two turned sideways) and the other three implied behind, each with {eyes}."}.get(fc, f"Draw {fc} faces, the front one full and the others turned to the sides, each with {eyes}.")
        st.append(["Face and crown", head + " Top it with a tall conical crown (karaṇḍa-mukuṭa) and long earrings."])
    elif f.get('goddess'):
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
    if n == 2 and f.get('kind') == 'male':
        st.append(["Two arms", f"Draw two arms: in the right, {art(OBJ[f['R'][0]][0].split(' (')[0].lower())}; in the left, {art(OBJ[f['L'][0]][0].split(' (')[0].lower())}."])
    elif n == 2:
        r, l = f['R'][0], f['L'][0]
        say = lambda k, side: f"the {side} hand hangs down gracefully" if k == 'down' else f"the {side} hand holds {art(OBJ[k][0].split(' (')[0].lower())}"
        st.append(["Arms", f"Draw two arms: {say(r, 'right')}, and {say(l, 'left')}."])
    else:
        st.append([f"{NUM[n]} arms", f"Fan the {n} arms evenly from the shoulders, the lowest near the knees and the highest above the shoulders. "
                   f"Counting from the bottom up on {'her' if f.get('kind') == 'devi' else 'his'} right (your left): {listing(f['R'])}. On {'her' if f.get('kind') == 'devi' else 'his'} left: {listing(f['L'])}."])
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
        d.append(["Arms and faces", f"{f['arms']} arms, {f.get('faces', 1)} face{'s' if f.get('faces', 1) > 1 else ''}" + (", three eyes in each" if f.get('trinetra') else (f", {2 * f.get('faces', 1)} eyes" if f.get('faces', 1) > 1 else "")) + "."] if f.get('kind') in ('male', 'devi') else ["Arms and faces", f"{f['arms']} arms, " + {1: 'one elephant face', 2: 'two elephant faces', 3: 'three elephant faces', 4: 'four elephant faces', 5: 'five elephant faces'}[f.get('faces', 1)] + ('' if not f.get('faceNote') else f" ({f['faceNote']})") + "."])
    if f.get('vehicle'): d.append(["Vāhana", {'mouse': 'A mouse (mūṣika).', 'lion': 'A lion (siṃha).', 'peacock': 'A peacock (mayūra).', 'elephant': 'An elephant (gaja).'}.get(f['vehicle'], f['vehicle'][0].upper() + f['vehicle'][1:] + '.')])
    if f.get('consort'): d.append(["Companion", f['consort'][0].upper() + f['consort'][1:] + "."])
    d.append(["Colour", (f"The book does not name a body colour; {BODY[f['body']][0].lower()} is the traditional choice." if f.get('bodySource') == 'custom' else f"The book gives the body colour as {BODY[f['body']][0].lower()}.")])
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



def make_entry(f, e, section, proportion=None, default_video=None, img_prefix=None):
    """Build a complete form entry from a spec f, keeping id/name from the existing entry e."""
    fid = e['id']; lines = f['verse']; tel = [te(l) for l in lines]
    entry = {
        'id': fid, 'no': e['no'], 'section': section, 'status': 'complete',
        'name': e['name'], 'tagline': f['tag'], 'bookPage': f['page'],
        'verse': {'te': tel, 'de': [deva(t) for t in tel], 'la': lines},
        'speech': [{'te': re.sub(r'[।॥]', '', t).strip(), 'hi': re.sub(r'[।॥]', '', deva(t)).strip(), 'en': roman(l.replace('|', ''))} for t, l in zip(tel, lines)],
        'meaning': f['meaning'],
        'words': [[deva(te(w)), syll(w), m, te(w), deva(te(w)), roman(w)] for w, m in (x.split('=') for x in f['words'].split(';'))],
        'handsNote': ("The book describes her hands as follows." if f.get('goddess') else "The book counts the hands from the bottom up, starting on the goddess's own right side. In the picture, her right side is on your left." if f.get('kind') == 'devi' else "The book counts the hands from the bottom up, starting on the god's own right side. In the picture, his right side is on your left.") + (" " + f['extra'] if f.get('extra') else ""),
        'hands': hands(f), 'steps': steps(f), 'details': details(f), 'palette': palette(f),
    }
    if f.get('goddess') or f.get('kind') == 'devi': entry['goddessForm'] = True
    if f.get('excerpt'): entry['verseNote'] = f['excerpt']
    if f.get('note'): entry['details'].append(['Note', f['note']]) if not any(x[0] == 'Note' for x in entry['details']) else None
    if f.get('bodySource') == 'custom':
        entry['colourNote'] = f"The book does not name a body colour for this form; {BODY[f['body']][0].lower()} is the traditional choice. Fill the large areas first, then the objects in the hands, and finish with the gold ornaments."
    else:
        entry['colourNote'] = f"The book gives the body colour as {BODY[f['body']][0].lower()}. Fill the large areas first, then the objects in the hands, and finish with the gold ornaments."
    v = f.get('video')
    if v: entry['video'] = {'youtube': v[0], 'title': v[1], 'start': v[2] if len(v) > 2 else 0, 'end': v[3] if len(v) > 3 else 0}
    elif default_video: entry['video'] = dict(default_video)
    else: entry['video'] = None
    entry['images'] = {'drawing': None, 'proportion': proportion}
    return entry
