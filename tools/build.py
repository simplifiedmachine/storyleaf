import json, re, sys, hashlib, os
sys.path.insert(0, os.path.dirname(__file__))
from parse import stories, CH, key, KAN
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, 'content') + '/'
def H(lang, t): return hashlib.sha1((lang + '|' + t).encode()).hexdigest()[:12]

def gloss(lang):
    d = {}
    for ln in open(C + lang + '_gloss.txt', encoding='utf8'):
        ln = ln.rstrip('\n')
        if ' = ' not in ln: continue
        k, v = ln.split(' = ', 1)
        k = k.strip(); r = ''
        m = re.match(r'^(.*?)\s*\[(.+)\]$', k)
        if m: k, r = m.group(1).strip(), m.group(2).strip()
        mean, note = (v.split(' | ', 1) + [''])[:2]
        d[key(lang, k)] = dict(r=r, m=mean.strip(), n=note.strip())
    return d

# ---------- Korean breakdown ----------
KO_EX = {
 ('는','JX'):'topic marker',('은','JX'):'topic marker',('도','JX'):'also, too',('만','JX'):'only',('부터','JX'):'from',('까지','JX'):'until',('마다','JX'):'each, every',('나','JX'):'as many as (emphasis)',('이나','JX'):'as many as (emphasis)',('서야','JX'):'only then',('야','JX'):'only then',
 ('이','JKS'):'subject marker',('가','JKS'):'subject marker',('을','JKO'):'object marker',('를','JKO'):'object marker',('ㄹ','JKO'):'object marker (contracted)',
 ('에','JKB'):'at, to, in (place/time)',('에서','JKB'):'at, from (place of action)',('에게','JKB'):'to (a person)',('로','JKB'):'to, toward; by',('으로','JKB'):'to, toward; through',('와','JKB'):'with',('과','JKB'):'with',('보다','JKB'):'than',('처럼','JKB'):'like',('한테','JKB'):'to (a person)',
 ('의','JKG'):'possessive (\'s)',('와','JC'):'and',('과','JC'):'and',('라고','JKQ'):'quotation marker',('아','JKV'):'calling (hey…!)',('야','JKV'):'calling (hey…!)',
 ('었','EP'):'past tense',('았','EP'):'past tense',('였','EP'):'past tense',('시','EP'):'honorific',('으시','EP'):'honorific',('셨','EP'):'honorific + past',('겠','EP'):'future / guess',
 ('고','EC'):'and (then)',('지만','EC'):'but',('어서','EC'):'so, because; and then',('아서','EC'):'so, because; and then',('여서','EC'):'so, because',('면','EC'):'if, when',('으면','EC'):'if, when',('면서','EC'):'while',('으면서','EC'):'while',('니까','EC'):'because; when (discovery)',('으니까','EC'):'because; when (discovery)',('는데','EC'):'background: and, but, when',('은데','EC'):'background',('ㄴ데','EC'):'background',('자','EC'):'as soon as',('다가','EC'):'while doing… (then)',('려고','EC'):'in order to',('으려고','EC'):'in order to',('려면','EC'):'if you intend to',('으려면','EC'):'if you intend to',('어야','EC'):'must, only if',('아야','EC'):'must, only if',('게','EC'):'so that; -ly',('기로','EC'):'(decide) to',('며','EC'):'while; and',('으며','EC'):'while; and',('지','EC'):'(used with 않다: not)',('어','EC'):'(connects to the next verb)',('아','EC'):'(connects to the next verb)',('여','EC'):'(connects to the next verb)',('던','ETM'):'past (recalled) modifier',
 ('어요','EF'):'polite ending',('아요','EF'):'polite ending',('여요','EF'):'polite ending',('에요','EF'):'polite "is"',('예요','EF'):'polite "is"',('세요','EF'):'polite honorific / please',('으세요','EF'):'polite honorific / please',('습니다','EF'):'formal polite ending',('ㅂ니다','EF'):'formal polite ending',('다','EF'):'plain statement',('지','EF'):'casual statement',('자','EF'):'let\'s (casual)',('어라','EF'):'command (plain)',('아라','EF'):'command (plain)',('대요','EF'):'they say (hearsay)',('ㄴ대요','EF'):'they say (hearsay)',('는대요','EF'):'he says (reported)',('ㄹ래요','EF'):'shall we? / want to',('을래요','EF'):'shall we? / want to',('거든요','EF'):'because, you see',('ㄹ까','EF'):'I wonder (if)',('을까','EF'):'I wonder (if)',('어','EF'):'casual ending',('아','EF'):'casual ending',('야','EF'):'casual "is"',('이야','EF'):'casual "is"',
 ('ㄴ','ETM'):'modifier (past/adjective)',('은','ETM'):'modifier (past/adjective)',('는','ETM'):'modifier (present)',('ㄹ','ETM'):'modifier (future)',('을','ETM'):'modifier (future)',
 ('기','ETN'):'noun form (-ing)',('음','ETN'):'noun form',('ㅁ','ETN'):'noun form',
 ('이','VCP'):'to be (copula)',('들','XSN'):'plural',('님','XSN'):'honorific (Mr./Ms.)',('씩','XSN'):'each, at a time',('껏','XSA'):'to the full',('게','XSA'):'-ly',
}
TAGN = {'NNG':'noun','NNP':'name','NNB':'counter/bound noun','NR':'number','NP':'pronoun','VV':'verb','VA':'adjective','VX':'helper verb','MM':'determiner','MAG':'adverb','MAJ':'conjunction','IC':'interjection','XR':'root','SN':'number'}
_kiwi = None
KO_FIX = {'계세요':['계시다 · verb (honorific of 있다)','세요 · polite honorific ending'],
 '물어봤어요':['묻다 · verb (irregular: ㄷ→ㄹ)','어 · (connects to the next verb)','보다 · helper verb (try doing)','었 · past tense','어요 · polite ending'],
 '날아갔어요':['날다 · verb (fly)','아 · (connects to the next verb)','가다 · helper verb (away)','았 · past tense','어요 · polite ending'],
 '바빠져서':['바쁘다 · adjective (ㅡ drops)','어지다 · helper (become)','어서 · so, because'],
 '없어진':['없다 · adjective','어지다 · helper (become)','ㄴ · modifier (past)'],
 '가기로':['가다 · verb','기로 · (decide) to'],
 '말씀드렸어요':['말씀 · words (honorific)','드리다 · give (humble)','었 · past tense','어요 · polite ending'],
 '잘랐어요':['자르다 · verb (르 irregular)','았 · past tense','어요 · polite ending']}
def ko_breakdown(sent, G=None):
    global _kiwi
    from kiwipiepy import Kiwi
    _kiwi = _kiwi or Kiwi()
    toks = _kiwi.tokenize(sent)
    out = {}
    for m in re.finditer(r'[가-힣0-9A-Za-z]+', sent):
        s, e = m.start(), m.end()
        ms = [t for t in toks if t.start >= s and t.start < e]
        parts = []
        note = ((G or {}).get(m.group()) or {}).get('n', '')
        lem = re.findall(r'([가-힣]+다)(?![가-힣])', note); used_stem = False
        for t in ms:
            tag = t.tag; irr = tag.endswith('-I'); base = tag.split('-')[0]
            if base in ('SF','SP','SS','SE','SO','SW'): continue
            form = t.form.replace('ᆫ','ㄴ').replace('ᆯ','ㄹ').replace('ᆸ','ㅂ').replace('ᆷ','ㅁ')
            ex = KO_EX.get((form, base))
            if ex: parts.append(f'{form} · {ex}')
            elif base in ('VV','VA','VX'):
                lm = lem.pop(0) if lem and not used_stem else t.form + '다'
                used_stem = True
                parts.append(f'{lm} · {TAGN[base]}' + (' (irregular)' if irr else ''))
            elif base in ('XSV','XSA'):
                parts.append(f'{t.form} · makes a verb' if base=='XSV' else f'{t.form} · makes an adjective')
            elif base.startswith(('E','J')):
                parts.append(f'{form} · ending' if base.startswith('E') else f'{form} · particle')
            else:
                parts.append(f'{t.form} · {TAGN.get(base, base)}')
        j = []
        for x in parts:
            if j and j[-1].startswith('기 ·') and x.startswith('로 ·'): j[-1] = '기로 · (decide) to'
            else: j.append(x)
        out[m.group()] = KO_FIX.get(m.group(), j)
    return out

def build(lang):
    G = gloss(lang); S = stories(lang); missing = []; used = set(); words = {}
    res = []
    for st in S:
        lines = []
        for a, b in st['L']:
            bd = ko_breakdown(a, G) if lang == 'ko' else {}
            toks = []; tts = ''
            for c in CH[lang](a):
                s = c['s']
                if c.get('pun'):
                    toks.append([s]); tts += s; continue
                k = key(lang, s)
                g = G.get(k)
                if not g: missing.append(s)
                used.add(k)
                r = ''
                if lang == 'ja': r = c['r'] if KAN.search(s) else ''
                if lang == 'zh': r = (g or {}).get('r') or c.get('r', '')
                if lang == 'ko' and k in G and 'b' not in G[k]: G[k]['b'] = bd.get(s, [])
                toks.append([s, k] + ([r] if r else []))
                if lang == 'ja':
                    tts += ''.join(mm['r'] if KAN.search(mm['s']) else mm['s'] for mm in c['ms']) if not c['s'] in __import__('parse').JA_RO else c['r']
                else: tts += s
                if k not in words: words[k] = (r if lang == 'ja' and r else s)
            lines.append(dict(w=toks, en=b, a=H(lang, tts), tts=tts))
        res.append(dict(id=st['id'], t=st['t'], en=st['en'], g=st['g'], sc=st['sc'], lines=lines, q=st['Q']))
    D = {}
    for k in sorted(used):
        g = G.get(k)
        if not g: continue
        e = [g['r'], g['m'], g['n']]
        if lang == 'ko': e.append(g.get('b', []))
        wt = words[k]
        D[k] = dict(r=g['r'], m=g['m'], n=g['n'], b=g.get('b', []), a=H(lang, 'w:' + wt), tts=wt)
    return dict(stories=res, dict=D), sorted(set(missing)), sorted(set(G) - used)

if __name__ == '__main__':
    out = {}; jobs = []
    for lang in ['es', 'zh', 'ja', 'ko']:
        data, miss, unused = build(lang)
        print(lang, 'stories', len(data['stories']), 'lines', sum(len(s['lines']) for s in data['stories']), 'dict', len(data['dict']), 'MISSING', miss, 'unused', len(unused))
        for s in data['stories']:
            for l in s['lines']: jobs.append([lang, l['a'], l.pop('tts')])
        for k, e in data['dict'].items(): jobs.append([lang, e['a'], e.pop('tts')])
        out[lang] = data
    os.makedirs(os.path.join(ROOT, 'app'), exist_ok=True)
    open(os.path.join(ROOT, 'app', 'data.js'), 'w').write('window.SL=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
    json.dump(jobs, open(os.path.join(ROOT, 'tools', 'jobs.json'), 'w'), ensure_ascii=False)
    print('jobs', len(jobs), 'data.js', os.path.getsize(os.path.join(ROOT, 'app', 'data.js')))
