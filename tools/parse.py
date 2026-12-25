import re,json,sys,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def stories(lang):
    out=[];cur=None
    for ln in open(os.path.join(ROOT,'content',f'{lang}.txt'),encoding='utf8'):
        ln=ln.rstrip('\n')
        if ln.startswith('@ '):
            p=[x.strip() for x in ln[2:].split('|')];cur=dict(id=p[0],t=p[1],en=p[2],g=p[3],sc=p[4],L=[],Q=[]);out.append(cur)
        elif ln.startswith('? '):
            p=[x.strip() for x in ln[2:].split('|')];cur['Q'].append([p[0],p[1:-1],int(p[-1])])
        elif '||' in ln:
            a,b=ln.split('||');cur['L'].append([a.strip(),b.strip()])
    return out
PUN=set('。、，,.!！?？¿¡「」『』“”"\'—…:：;；()（）·・- 　')
# --- Japanese chunking ---
import fugashi
_tg=None
def hira(s):return ''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s)
KAN=re.compile(r'[\u4e00-\u9fff々〇]')
def ja_chunks(text,RO={}):
    global _tg
    _tg=_tg or fugashi.Tagger()
    ws=list(_tg(text));ch=[];pref=None
    for w in ws:
        f=w.feature;s=w.surface;p1=f.pos1;p2=f.pos2 or ''
        kana=hira(f.kana or s) if KAN.search(s) else s
        m=dict(s=s,r=kana,p1=p1,p2=p2,p3=f.pos3 or '',lem=f.lemma or s)
        if all(c in PUN for c in s): ch.append(dict(s=s,r=s,pun=1,ms=[m]));continue
        prev=ch[-1] if ch and not ch[-1].get('pun') else None
        att=False
        if prev and pref is None:
            pl=prev['ms'][-1]
            if p1=='助動詞':att=pl['p1'] in('動詞','形容詞','助動詞') or (pl['p1']=='助詞' and pl['s'] in('て','で','ば')) or (s in('れる','られる','せる','させる'))
            elif p1=='接尾辞':att=s!='家'
            elif pl['p2']=='数詞' and (p2=='数詞' or '助数詞' in (f.pos3 or '') or p1=='接尾辞'):att=True
            elif p1=='助詞' and p2=='接続助詞' and s in('て','で','ば','ちゃ'):att=pl['p1'] in('動詞','形容詞','助動詞')
            elif p1 in('動詞','形容詞') and p2=='非自立可能' and pl['s'] in('て','で','く') and pl['p1']!='名詞':att=True
            elif p1=='名詞' and pl['p1']=='名詞' and re.fullmatch(r'[\u4e00-\u9fff々]+',s) and re.fullmatch(r'[\u4e00-\u9fff々]+',prev['s']) and p2!='数詞' and pl['p2']!='数詞' and s not in('前','後','間','中','日','時','人','方') and prev['s']+s not in('毎朝水',) and not prev['s'].startswith('毎'):att=True
        if pref is not None:
            pref['ms'].append(m);pref['s']+=s;pref['r']+=kana;pref=None;continue
        if att: prev['ms'].append(m);prev['s']+=s;prev['r']+=kana
        else:
            c=dict(s=s,r=kana,ms=[m]);ch.append(c)
            if p1=='接頭辞':pref=c
    for c in ch:
        if c['s'] in RO:c['r']=RO[c['s']]
        elif c['s'] in JA_RO:c['r']=JA_RO[c['s']]
    return ch
JA_RO={'竜宮城':'りゅうぐうじょう','玉手箱':'たまてばこ','お母さん':'おかあさん','茂作':'もさく','私':'わたし','明日':'あした','〇〇':'まるまる','箱':'はこ','一行':'いちぎょう','二杯':'にはい','白髪':'しらが','一匹':'いっぴき','一冊':'いっさつ','開いていて':'あいていて','家':'いえ','一度':'いちど','三十年':'さんじゅうねん','三十年間':'さんじゅうねんかん','一週間後':'いっしゅうかんご','二週間':'にしゅうかん','三年':'さんねん','三年ほど':'さんねんほど','五十年間':'ごじゅうねんかん','一か月後':'いっかげつご','一週間':'いっしゅうかん','数日後':'すうじつご','三百年':'さんびゃくねん','午前二時':'ごぜんにじ','二時半':'にじはん','十人':'じゅうにん','一杯':'いっぱい'}
# --- Chinese ---
import jieba,logging
jieba.setLogLevel(logging.WARNING)
from pypinyin import pinyin,Style
ZH_WORDS=['米米','老王','小月','大卫','小绿','王先生','天安门','烤鸭','北京烤鸭','水饺','一点儿','早点儿','电影院','小学生','老奶奶','小朋友','不客气','没关系','对不起','打电话','怎么样','第二天','下个星期','上个星期','好吃','好看','回家','坐上','看见','出来','回来','别人','喜欢','漂亮','睡觉','鹦鹉','天津','火车','公园','唱歌','跳舞','一起','生日','美国人','有一天','一个人','说成','写得']
for w in ZH_WORDS:jieba.add_word(w,freq=200000)
for w in ['他会','它会','我教','电话响','谢谢你们','本书','很小','很大','太多','太辣','不远','不累','先去','坐在','我家','今天上午','这是','三点','八点','九点','十次','三个','两个','一个人','几岁','八岁','不会','不好','不是','在家','有一天','多水','我八岁','多话','人住']:jieba.del_word(w)
for w in ['今天','上午','电话','一本','响','很多','一个人','八岁']:jieba.add_word(w,freq=300000)
def zh_chunks(text,PO={}):
    out=[]
    for w in jieba.cut(text):
        if all(c in PUN for c in w):out.append(dict(s=w,pun=1));continue
        py=PO.get(w) or ' '.join(x[0] for x in pinyin(w,style=Style.TONE))
        out.append(dict(s=w,r=py))
    return out
# --- Korean ---
def ko_chunks(text):
    out=[]
    for m in re.finditer(r'[가-힣0-9A-Za-z]+|[^가-힣0-9A-Za-z]+',text):
        s=m.group();out.append(dict(s=s) if re.match(r'[가-힣0-9A-Za-z]',s) else dict(s=s,pun=1))
    return out
def es_chunks(text):
    out=[]
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+|[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+",text):
        s=m.group();out.append(dict(s=s) if re.match(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]',s) else dict(s=s,pun=1))
    return out
CH={'ja':ja_chunks,'zh':zh_chunks,'ko':ko_chunks,'es':es_chunks}
def key(lang,s):return s.lower() if lang=='es' else s
if __name__=='__main__':
    lang=sys.argv[1];seen={}
    for st in stories(lang):
        for a,b in st['L']+[[st['t'],'']]:
            for c in CH[lang](a):
                if c.get('pun'):continue
                k=key(lang,c['s'])
                if k not in seen:seen[k]=c.get('r','')
    print(len(seen),file=sys.stderr)
    for k,r in seen.items():print(k+('\t'+r if r and r!=k else ''))
