# Builds data/forms.json: every form listed in the book's contents, grouped into sections.
# Names are typed in IAST; Telugu is generated from them. Bāla Gaṇapati keeps its full entry.
import json, re, unicodedata

V = {'a': ('అ', ''), 'ā': ('ఆ', 'ా'), 'i': ('ఇ', 'ి'), 'ī': ('ఈ', 'ీ'), 'u': ('ఉ', 'ు'), 'ū': ('ఊ', 'ూ'),
     'ṛ': ('ఋ', 'ృ'), 'ṝ': ('ౠ', 'ౄ'), 'ḷ': ('ఌ', 'ౢ'), 'ḹ': ('ౡ', 'ౣ'), 'e': ('ఏ', 'ే'), 'ai': ('ఐ', 'ై'),
     'o': ('ఓ', 'ో'), 'au': ('ఔ', 'ౌ')}
C = {'kh': 'ఖ', 'gh': 'ఘ', 'ch': 'ఛ', 'jh': 'ఝ', 'ṭh': 'ఠ', 'ḍh': 'ఢ', 'th': 'థ', 'dh': 'ధ', 'ph': 'ఫ', 'bh': 'భ',
     'k': 'క', 'g': 'గ', 'ṅ': 'ఙ', 'c': 'చ', 'j': 'జ', 'ñ': 'ఞ', 'ṭ': 'ట', 'ḍ': 'డ', 'ṇ': 'ణ', 't': 'త', 'd': 'ద',
     'n': 'న', 'p': 'ప', 'b': 'బ', 'm': 'మ', 'y': 'య', 'r': 'ర', 'l': 'ల', 'v': 'వ', 'ś': 'శ', 'ṣ': 'ష', 's': 'స',
     'h': 'హ', 'ḻ': 'ళ'}
GROUP = {'ṅ': 'kg', 'ñ': 'cj', 'ṇ': 'ṭḍ', 'n': 'td', 'm': 'pb'}
VK = sorted(V, key=len, reverse=True); CK = sorted(C, key=len, reverse=True)

def te(word):
    s = unicodedata.normalize('NFC', word.lower()).replace('ṁ', 'ṃ')
    out, i, prev_cons = [], 0, False
    def match(keys):
        for k in keys:
            if s.startswith(k, i): return k
    while i < len(s):
        ch = s[i]
        if ch in ' -':
            if prev_cons: out.append('్')
            prev_cons = False; out.append(' ' if ch == ' ' else ''); i += 1; continue
        if ch in 'ṃ':
            if prev_cons: out.append('్'); prev_cons = False
            out.append('ం'); i += 1; continue
        if ch == 'ḥ':
            out.append('ః'); i += 1; continue
        v = match(VK)
        if v and not (v == 'ḷ' and False):
            if prev_cons: out.append(V[v][1])
            else: out.append(V[v][0])
            prev_cons = False; i += len(v); continue
        c = match(CK)
        if c:
            nxt = s[i + len(c):i + len(c) + 1]
            if c in GROUP and nxt and nxt in GROUP[c] and False:
                pass
            if prev_cons: out.append('్')
            # nasal before a consonant of its own group -> anusvara
            if c in GROUP:
                rest = s[i + len(c):]
                if rest and rest[0] in GROUP[c] or (c == 'ṅ' and rest[:1] in 'kg') :
                    out.append('ం'); prev_cons = False; i += len(c); continue
            out.append(C[c]); prev_cons = True; i += len(c); continue
        if ch == "'": i += 1; continue
        out.append(ch); i += 1
    if prev_cons: out.append('్')
    return ''.join(out)

def slug(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# section id, IAST name, Telugu name override (None = generate), English, list of (IAST, book page, flags)
S = []
def sec(id, name, en, items, te_name=None):
    S.append(dict(id=id, name=name, te=te_name or te(name), en=en, items=items))

g = 'Gaṇapati'
sec('ganapati', 'Gaṇapati', 'Forms of Gaṇeśa', [
 ('Bāla Gaṇapati', 2), ('Taruṇa Gaṇapati', 2), ('Bhakta Gaṇapati', 2), ('Vīra Gaṇapati', 3), ('Śakti Gaṇapati', 3),
 ('Dvija Gaṇapati', 4), ('Siddhi Gaṇapati', 4), ('Ucchiṣṭa Gaṇapati', 5), ('Vighna Gaṇapati', 5), ('Kṣipra Gaṇapati', 6),
 ('Heramba Gaṇapati', 6), ('Lakṣmī Gaṇapati', 6), ('Mahā Gaṇapati', 7), ('Vijaya Gaṇapati', 8), ('Nṛtta Gaṇapati', 8),
 ('Ūrdhva Gaṇapati', 9), ('Ekākṣara Gaṇapati', 9), ('Vara Gaṇapati', 10), ('Tryakṣara Gaṇapati', 10),
 ('Kṣipraprasāda Gaṇapati', 11), ('Haridrā Gaṇapati', 11), ('Ekadanta Gaṇapati', 12), ('Sṛṣṭi Gaṇapati', 12),
 ('Uddaṇḍa Gaṇapati', 13), ('Ṛṇavimocaka Gaṇapati', 13), ('Ḍhuṇḍhi Gaṇapati', 14), ('Dvimukha Gaṇapati', 14),
 ('Trimukha Gaṇapati', 15), ('Siṃha Gaṇapati', 15), ('Yoga Gaṇapati', 16), ('Durgā Gaṇapati', 16),
 ('Saṅkaṭahara Gaṇapati', 17), ('Vallabha Gaṇapati', 17), ('Siddhi Devī', 18), ('Buddhi Devī', 18)])

sec('kumara', 'Kumārasvāmī', 'Forms of Skanda, Subrahmaṇya', [
 ('Jñānaśaktidhara Svāmī', 21), ('Skanda Svāmī', 21), ('Senāpati', 22), ('Subrahmaṇya Svāmī', 22),
 ('Gajavāhana Svāmī', 23), ('Śaravaṇabhava Svāmī', 24), ('Kārttikeya Svāmī', 24), ('Kumāra Svāmī', 25),
 ('Ṣaṇmukha Svāmī', 25), ('Tāraka Svāmī', 26, 'check'), ('Senānī Svāmī', 27), ('Brahmaśāstā', 27),
 ('Vallīkalyāṇasundara Svāmī', 28), ('Bāla Svāmī', 29), ('Bāla Svāmī, another form', 29), ('Krauñcabhetta Svāmī', 29),
 ('Śikhivāhana Svāmī', 30)], 'కుమారస్వామి')

sec('shakti', 'Śakti', 'Forms of the Goddess', [
 ('Rājarājeśvarī', 31), ('Mahākālī', 34), ('Mahālakṣmī', 34), ('Mahāsarasvatī', 35), ('Aṇimādi Siddhi Devatāḥ', 36),
 ('Aṣṭa Mātṛkāḥ with Mahālakṣmī', 36), ('Sarvasaṅkṣobhiṇyādi Daśamudrā Devyaḥ', 37), ('Gupta Yoginī', 38),
 ('Guptatara Yoginī', 39), ('Sampradāya Yoginī', 39), ('Kulottīrṇa Yoginī', 41), ('Nigarbha Yoginī', 42),
 ('Rahasya Yoginī', 42), ('Atirahasya Yoginī', 43), ('Nityā Devatāḥ', 44), ('Kāmeśī', 44), ('Bhagamālā', 45),
 ('Nityaklinnā', 45), ('Bheruṇḍā', 46), ('Vahnivāsinī', 47), ('Vajreśvarī', 47), ('Śivadūtī', 48), ('Tvaritā', 49),
 ('Kulasundarī', 49), ('Nityā', 50), ('Nīlapatākā', 51), ('Vijayā', 51), ('Sarvamaṅgalā', 52), ('Jvālāmālinī', 52),
 ('Citrā', 53), ('Tripurasundarī', 53), ('Ṣaḍaṅga Devī', 54), ('Yoginī Devī', 54), ('Aṣṭādaśabhujā Bhadrakālī', 54),
 ('Mūlādhāra Pīṭhastha Sākinī', 55), ('Svādhiṣṭhāna Pīṭhastha Kākinī', 56), ('Maṇipūraka Pīṭhastha Lākinī', 57),
 ('Anāhata Pīṭhastha Rākinī', 57), ('Viśuddha Pīṭhastha Ḍākinī', 58), ('Ājñā Pīṭhastha Hākinī', 59),
 ('Jālandhara Pīṭhastha Yākinī', 59, 'check'), ('Brāhmī', 60), ('Māheśvarī', 60), ('Kaumārī', 61), ('Vaiṣṇavī', 61),
 ('Vārāhī', 62), ('Aindrī', 62), ('Cāmuṇḍā', 63), ('Caṇḍikā', 63), ('Śailaputrī Durgā', 64),
 ('Brahmacāriṇī Durgā', 64), ('Candraghaṇṭā Durgā', 64), ('Skanda Durgā', 64), ('Kūṣmāṇḍa Durgā', 65),
 ('Kātyāyanī Durgā', 65), ('Kālarātri Durgā', 65), ('Mahāgaurī Durgā', 65), ('Siddhidāyinī', 66),
 ('The Nine Durgās', 66), ('Ṣoḍaśabhujā Durgā', 67), ('Rudrāṃśa Durgā', 68), ('Aṣṭabhujā Kālī', 68),
 ('Navadurgā', 69), ('Pratyaṅgirā', 69), ('Śūlinī', 70), ('Dhūmāvatī', 70), ('Vaśyamukhī', 71, 'check'),
 ('Ugratārā', 71), ('Kurukullā', 72), ('Vāruṇī', 72), ('Aparājitā', 73), ('Kṣipravidhvaṃsinī', 74, 'check'),
 ('Svapnāveśinī', 75), ('Daṇḍanātha Vārāhī', 75), ('Svapna Vārāhī', 76), ('Śuddha Vārāhī', 77),
 ('Laghuśyāmalā', 77), ('Rājamātaṅgī', 78), ('Bālā', 78), ('Bhuvaneśvarī', 79), ('Mṛtasañjīvanī', 79),
 ('Bagalā Devī', 80), ('Prāṇaśakti Devatā', 80), ('Śuddhavidyā Devī', 81), ('Vidyā Devī', 81), ('Kāmeśvarī', 82),
 ('Vanaśaṅkarī Devī', 82), ('Śākambharī Devī', 83, 'check'), ('Surā Devī', 84), ('Catuḥṣaṣṭi Kalā Devī', 85),
 ('Sarvaratneśvarī', 85, 'check'), ('Dvādaśārṇa Devī', 86, 'check'), ('Tiraskariṇī Devī', 87),
 ('Aśvārūḍhā Devī', 87), ('Indrākṣī Devī', 88), ('Tulajā Bhavānī', 88, 'check'), ('Candra Parameśvarī', 89, 'check'),
 ('Tulasī Devī', 89), ('Gāyatrī', 90), ('Sāvitrī', 91), ('Sarasvatī', 92), ('Dvibhuja Annapūrṇā', 93),
 ('Caturbhuja Annapūrṇā', 93), ('Agnidurgā', 94), ('Śītalā Devī', 94), ('Lopāmudrā Devatā', 95),
 ('Dvibhuja Lakṣmī', 95), ('Gajalakṣmī', 96), ('Mahālakṣmī, another form', 97), ('Śrīdevī', 97), ('Vīralakṣmī', 98),
 ('Dvibhuja Vīralakṣmī', 98), ('Aṣṭabhuja Vīralakṣmī', 98), ('Prasanna Lakṣmī', 99),
 ('Viṣṇuparivāra Śaktayaḥ', 99), ('Saubhāgya Bhuvaneśvarī', 100), ('Māyā Bhuvaneśvarī', 101),
 ('Vajraprastāriṇī', 101), ('Trikaṇṭakī Devī', 102), ('Mohinī Nityā Devī', 103), ('Jayadurgā', 103),
 ('Vindhyavāsinī Durgā', 104), ('Ripumāriṇī Durgā', 105), ('Tripurabhairavī', 105),
 ('Sampat Tripurasundarī', 106, 'check'), ('Bālā Tripurasundarī', 106), ('Nityā Devī', 107), ('Tvaritā Devī', 107),
 ('Kālarātri', 108), ('Vāgīśvarī', 108), ('Deva Vāgīśvarī', 109), ('Saubhāgya Vāgīśvarī', 110),
 ('Padmanābha Lakṣmī', 110, 'check'), ('Catuḥṣaṣṭi Yoginī', 111), ('Śarīrastha Ṣaṭcakra Devatāḥ', 115)], 'శక్తి')

letters = [('a', 'అ'), ('ā', 'ఆ'), ('i', 'ఇ'), ('ī', 'ఈ'), ('u', 'ఉ'), ('ū', 'ఊ'), ('ṛ', 'ఋ'), ('ṝ', 'ౠ'), ('ḷ', 'ఌ'),
 ('ḹ', 'ౡ'), ('e', 'ఏ'), ('ai', 'ఐ'), ('o', 'ఓ'), ('au', 'ఔ'), ('aṃ', 'అం'), ('aḥ', 'అః'), ('ka', 'క'), ('kha', 'ఖ'),
 ('ga', 'గ'), ('gha', 'ఘ'), ('ṅa', 'ఙ'), ('ca', 'చ'), ('cha', 'ఛ'), ('ja', 'జ'), ('jha', 'ఝ'), ('ña', 'ఞ'),
 ('ṭa', 'ట'), ('ṭha', 'ఠ'), ('ḍa', 'డ'), ('ḍha', 'ఢ'), ('ṇa', 'ణ'), ('ta', 'త'), ('tha', 'థ'), ('da', 'ద'),
 ('dha', 'ధ'), ('na', 'న'), ('pa', 'ప'), ('pha', 'ఫ'), ('ba', 'బ'), ('bha', 'భ'), ('ma', 'మ'), ('ya', 'య'),
 ('ra', 'ర'), ('la', 'ల'), ('va', 'వ'), ('śa', 'శ'), ('ṣa', 'ష'), ('sa', 'స'), ('ha', 'హ'), ('ḷa', 'ళ'), ('kṣa', 'క్ష')]
lp = [117, 117, 118, 118, 118, 119, 119, 120, 120, 120, 121, 121, 122, 122, 123, 123, 124, 124, 125, 125, 125, 125, 126,
      126, 127, 127, 127, 128, 128, 128, 129, 129, 130, 130, 131, 131, 131, 132, 132, 132, 133, 133, 134, 134, 134, 135,
      135, 135, 136, 136, 136]
S.append(dict(id='akshara', name='Akṣara Devatāḥ', te='వర్ణ ధ్యానములు', en='A goddess for each letter',
              items=[(f'{l[0].capitalize() if l[0][0].isascii() else l[0]}-kāra', p, ('te', l[1] + 'కార')) for l, p in zip(letters, lp)]))

sec('shiva', 'Śiva', 'Forms of Śiva, with the eight Bhairavas', [
 ('Maheśvara', 137), ('Gaurī', 138), ('Mahākailāsa Mūrti', 139), ('Thirty-two-armed Aghora Mūrti', 141),
 ('Ten-armed Aghora Mūrti', 142), ('Mahākāla with Mahākālī', 143), ('Amṛta Mṛtyuñjaya', 144), ('Nīlakaṇṭha', 145),
 ('Rudra Mūrti', 145), ('Five-faced Umā-Maheśvara', 146), ('Paśupati', 146), ('Sadyojātādi Pañca Mūrtayaḥ', 147),
 ('Vāmadeva Mūrti', 148), ('Aghora Mūrti', 148), ('Tatpuruṣa Mūrti', 149), ('Īśāna Mūrti', 149),
 ('Ānanda Tāṇḍava', 150), ('Sandhyā Tāṇḍava', 151), ('Umā Tāṇḍava', 152), ('Gaurī Tāṇḍava', 153),
 ('Kālikā Tāṇḍava', 154), ('Tripura Tāṇḍava', 155), ('Saṃhāra Tāṇḍava', 156), ('The Eight Mūrtis', 157),
 ('Śambhu', 159), ('Pinākī', 159), ('Girīśa', 159), ('Sthāṇu', 159), ('Bharga', 160), ('Sadāśiva', 160, 'check'),
 ('Śiva', 160), ('Hara', 161), ('Śarva', 161), ('Kapālī', 161), ('Bhava', 161), ('Candraśekhara', 163),
 ('Gaurī, another form', 163), ('Umāmaheśvara', 164), ('Vṛṣabhārūḍha', 164), ('Nāṭya Mūrti', 165),
 ('Bhikṣāṭana Mūrti', 166), ('Kāmadahana Mūrti', 167), ('Kālahara Mūrti', 168), ('Mārkaṇḍeya', 169),
 ('Mṛtyu', 169), ('Tripurāri Mūrti', 169), ('Jalandharahara Mūrti', 170), ('Brahmaśiraśchedaka Mūrti', 171),
 ('Gajāsurasaṃhāra Mūrti', 172), ('Vīrabhadra Mūrti', 173), ('Harihara', 174), ('Ardhanārīśvara Mūrti', 175),
 ('Kirātārjuna', 176), ('Kaṅkāla Mūrti', 177), ('Caṇḍeśānugraha Mūrti', 179), ('Viṣāpaharaṇa Mūrti', 180),
 ('Cakradāna Mūrti', 181), ('Vighneśvaraprasanna Mūrti', 182), ('Somāskanda Mūrti', 183), ('Ekapāda Mūrti', 185),
 ('Sukhāsana Mūrti', 187), ('Dakṣiṇā Mūrti', 188), ('Liṅgodbhava Mūrti', 189), ('Śarabha Mūrti', 190),
 ('Vīrabhadra', 191), ('Rakṣikā Mūrti', 192, 'check'), ('Śāstā', 193), ('Nandikeśvara', 194),
 ('Asitāṅga Bhairava', 195), ('Ruru Bhairava', 195), ('Caṇḍa Bhairava', 196), ('Krodha Bhairava', 197),
 ('Unmatta Bhairava', 197), ('Kapāla Bhairava', 198), ('Bhīṣaṇa Bhairava', 198), ('Saṃhāra Bhairava', 199),
 ('Svarṇākarṣaṇa Bhairava', 199), ('Vaṭuka Bhairava', 200)], 'శివ')

sec('vishnu', 'Viṣṇu', 'Forms of Viṣṇu, the avatāras and the reclining images', [
 ('Viṣṇu', 203), ('Lakṣmī', 204), ('Bhūdevī', 204), ('Nīlādevī', 205), ('Vaikuṇṭha Nārāyaṇa', 205),
 ('Śiṃśumāra Mūrti', 206), ('Hayagrīva', 207), ('Hayagrīva, another form', 207), ('Bhūvarāha Mūrti', 208),
 ('Dharaṇīvarāha Mūrti', 208), ('Haṃsa Mūrti', 210), ('Dadhivāmana Mūrti', 210, 'check'),
 ('Aśvattha Nārāyaṇa', 211), ('Lakṣmī Nṛsiṃha', 211), ('Keśava', 212), ('Nārāyaṇa', 212), ('Mādhava', 213),
 ('Govinda', 213), ('Viṣṇu Mūrti', 213), ('Madhusūdana', 214), ('Trivikrama', 214), ('Vāmana', 214),
 ('Śrīdhara', 215), ('Hṛṣīkeśa', 215), ('Padmanābha', 215), ('Dāmodara', 216), ('Saṅkarṣaṇa', 216),
 ('Vāsudeva', 216), ('Pradyumna', 217), ('Aniruddha', 217), ('Puruṣottama', 217), ('Adhokṣaja', 217),
 ('Nārasiṃha', 218), ('Acyuta', 218), ('Janārdana', 218), ('Upendra', 218), ('Śrīhari', 219), ('Kṛṣṇa', 219),
 ('Saṅkarṣaṇa, vyūha form', 221), ('Vāsudeva, vyūha form', 222), ('Pradyumna, vyūha form', 222),
 ('Aniruddha, vyūha form', 222), ('Matsya', 223), ('Kūrma', 223), ('Nṛsiṃha', 223), ('Vāmana avatāra', 224),
 ('Paraśurāma', 224), ('Rāma', 225), ('Buddha', 225), ('Kalki', 225), ('Kṛṣṇa avatāra', 226),
 ('Lakṣmī Nārāyaṇa', 228), ('Sūrya Nārāyaṇa', 228), ('Eight-faced Gaṇḍabheruṇḍa Nṛsiṃha', 229),
 ('Five-faced Nārasiṃha', 229), ('Rāma, another form', 230, 'check'), ('Ananta Mūrti', 231),
 ('Gopālakṛṣṇa', 232), ('Madanagopāla', 232), ('Sudarśana', 233), ('Sudarśana Cakra', 234), ('Viṣvaksena', 235),
 ('Pañcamukha Āñjaneya', 235), ('Yoga Śayana', 239), ('Sṛṣṭi Śayana', 240), ('Bhoga Śayana', 241),
 ('Saṃhāra Śayana', 243), ('Yogāsana Mūrti', 251), ('Bhogāsana Mūrti', 252), ('Sṛṣṭyāsana Mūrti', 253),
 ('Saṃhārāsana Mūrti', 254), ('Yoga Sthānaka Mūrti', 263), ('Bhoga Sthānaka Mūrti', 264),
 ('Sṛṣṭi Sthānaka Mūrti', 265), ('Saṃhāra Sthānaka Mūrti', 265)], 'విష్ణు')

sec('devi', 'Lakṣmī and other Devīs', 'Aṣṭa Lakṣmī, the three Śaktis and other deities', [
 ('Ādilakṣmī', 271), ('Santānalakṣmī', 271), ('Gajalakṣmī', 272), ('Dhanalakṣmī', 272), ('Dhānyalakṣmī', 273),
 ('Vijayalakṣmī', 273), ('Aiśvaryalakṣmī', 274), ('Vīralakṣmī', 274), ('Kāmākṣī Devī', 275), ('Yoga Śakti', 276),
 ('Bhoga Śakti', 276), ('Āsana Bhoga Śakti', 276), ('Sthānaka Bhoga Śakti', 277), ('Vīra Śakti', 278),
 ('Gaurī', 278), ('Vallī', 279), ('Devasenā', 280), ('Mahāsmṛti', 280, 'check'), ('Śītalā Devī', 281),
 ('Pūrṇā Devī', 281), ('Puṣkalā Devī', 282), ('Viṣṇudurgā Devī', 282), ('Tripurasundarī Devī', 283),
 ('Gaṅgā', 283), ('Yamunā Devī', 284), ('Draupadī Devī', 284), ('Kalyāṇasundara Mūrti', 284), ('Revanta', 286),
 ('Śivakānta', 287, 'check'), ('Adhikaṇṭheśvara', 287, 'check'), ('Pattyammā', 288, 'check')],
    'లక్ష్మీ, దేవతలు')

sec('navagraha', 'Navagraha', 'The nine planets', [
 ('Sūrya', 288), ('Candra', 289), ('Aṅgāraka', 289), ('Budha', 289), ('Bṛhaspati', 290), ('Śukra', 290),
 ('Śanaiścara', 291), ('Rāhu', 291), ('Ketu', 292)], 'నవగ్రహ')

old = json.load(open('/home/claude/repo/data/forms.json'))
bala = next(f for f in old['forms'] if f['id'] == 'bala-ganapati')
oldsoon = {f['id']: f for f in old['forms']}

forms, seen = [], set()
for s in S:
    for n, it in enumerate(s['items'], 1):
        iast, page = it[0], it[1]
        flags = it[2:] if len(it) > 2 else ()
        tname = None
        for fl in flags:
            if isinstance(fl, tuple) and fl[0] == 'te': tname = fl[1]
        base = slug(iast)
        fid = base if s['id'] in ('ganapati',) else f"{s['id']}-{base}"
        k = 2
        while fid in seen: fid = f"{base}-{k}"; k += 1
        seen.add(fid)
        if fid == 'bala-ganapati':
            e = dict(bala); e['section'] = 'ganapati'; e['no'] = n; forms.append(e); continue
        name_for_te = re.sub(r',.*$', '', iast)
        name_for_te = re.sub(r'^(Thirty-two-armed|Ten-armed|Five-faced|Eight-faced|The Eight|The Nine) ', '', name_for_te)
        e = {'id': fid, 'no': n, 'section': s['id'], 'status': 'soon',
             'name': {'iast': iast, 'te': tname or te(name_for_te)}, 'bookPage': page}
        if fid in oldsoon and oldsoon[fid].get('name', {}).get('en'):
            e['name']['en'] = oldsoon[fid]['name']['en']
            e['name']['te'] = oldsoon[fid]['name']['te']
        if 'check' in flags: e['checkName'] = True
        forms.append(e)

sections = []
for s in S:
    d = {'id': s['id'], 'name': s['name'], 'te': s['te'], 'en': s['en']}
    if s['id'] == 'ganapati': d['video'] = {'youtube': '1hR8uC7DzDM', 'title': 'All 32 Gaṇapati dhyāna mantras'}
    sections.append(d)

out = {'book': old['book'], 'sections': sections, 'forms': forms, 'proportions': old['proportions']}
json.dump(out, open('/home/claude/repo/data/forms.json', 'w'), ensure_ascii=False, indent=1)
for s in S: print(s['id'], len(s['items']), s['te'])
for t in ['Bāla Gaṇapati', 'Saṅkaṭahara Gaṇapati', 'Ṣaṇmukha Svāmī', 'Kṣipravidhvaṃsinī', 'Catuḥṣaṣṭi Kalā Devī', 'Aṣṭabhuja Vīralakṣmī', 'Jñānaśaktidhara Svāmī', 'Śanaiścara', 'Gaṇḍabheruṇḍa', 'Liṅgodbhava Mūrti', 'Ānanda Tāṇḍava', 'Pañcamukha Āñjaneya', 'Mṛtasañjīvanī', 'Kṛṣṇa']:
    print(t, te(t))
print(len(forms))
