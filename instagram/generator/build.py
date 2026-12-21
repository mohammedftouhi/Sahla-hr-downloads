#!/usr/bin/env python3
"""المولّد الكامل: python3 build.py [--from 2027-01-01] [--to 2027-03-31] [--only posts,stories,reels,captions] [--part 1/2] [--force]
يكتب في ../posts ../stories ../reels ../captions . كل المحتوى من content.json"""
import argparse, json, os, io, sys, datetime, zlib
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE); sys.path.insert(0,HERE)
OFFER_END='2027-01-10'
DARK_ONLY={'photo','occ','plus'}
RAM=('2027-02-08','2027-03-08')
TONES={1:dict(side=('fog','navy'),reel='cyan',vid=['navy','fog'],st=['navy','fog','cyan']),
       2:dict(side=('sky','navy'),reel='night',vid=['night','sky'],st=['night','sky','navy']),
       3:dict(side=('cyan','navy'),reel='white',vid=['white','navy'],st=['white','navy','cyan'])}
def meta(d):
    dt=datetime.date.fromisoformat(d['date']); return dict(rest=dt.weekday()==4 or bool(d.get('holiday')),ram=RAM[0]<=d['date']<=RAM[1]),dt
def plan(d):
    """يرتب بوستي اليوم على خانتي اليمين/اليسار: رقعة فاتح/داكن تتبدل يومياً، والصور دائماً في الخانة الداكنة"""
    row,dt=meta(d); T=TONES[dt.month]; light,dark=T['side']; odd=dt.toordinal()%2
    slot=[light,dark] if odd else [dark,light]; ps=list(d['posts'])
    need=[p['slides'][0]['t'] in DARK_ONLY for p in ps]
    if need[0]!=need[1]:
        di=slot.index(dark)
        if not need[di]: ps.reverse(); need.reverse()
    out=[]
    for i,p in enumerate(ps):
        t=slot[i]
        if need[i]: t='plus' if p['slides'][0]['t']=='plus' else dark
        if p['tag']=='plus' and p['slides'][0]['t'] in('hook','big'): t='plus'
        if d.get('holiday') and need[i]: t='night'
        out.append((p,t))
    return out,row,T,dt
def png(b,path):
    import imagequant, warnings; warnings.simplefilter('ignore')
    im=Image.open(io.BytesIO(b)).convert('RGBA')
    for n,dz in((256,.9),(160,.5),(96,.35),(64,.2),(40,0)):
        imagequant.quantize_pil_image(im,dithering_level=dz,max_colors=n).save(path,optimize=True)
        if os.path.getsize(path)<=395_000: break
def jpg(b,path): Image.open(io.BytesIO(b)).convert('RGB').save(path,quality=90,optimize=True,progressive=True)
WARN=[]
def chk(P,name):
    for z,ov in P.zoom():
        if z<.75 or ov: WARN.append((name,z,ov))
def posts(P,d):
    ps,row,T,dt=plan(d)
    for i,(p,t) in enumerate(ps):
        dr=f"{OUT}/posts/{d['date']}-{i+1}"; os.makedirs(dr,exist_ok=True); n=len(p['slides'])
        for x in os.listdir(dr):  # شرائح قديمة زائدة من نسخة سابقة لنفس اليوم
            if x.endswith('.jpg') and int(x[:2])>n: os.remove(f'{dr}/{x}')
        for k,s in enumerate(p['slides']):
            tn='plus' if s['t']=='plus' else t; o=dict(tone=tn,pos=i+1,row=row)
            if n>1:
                if k: o['span']=[None,(k+1)/n] if k<n-1 else [None,None]; o['foot']=f'{k+1} / {n}'
                else: o['foot']=f'{n} شرائح'
                if k==n-1 and s['t']=='big': o['tone']='cyan' if t!='cyan' else 'navy'
            P.draw('post',s,o); chk(P,f"{d['date']}-{i+1}/{k+1}"); jpg(P.shot(1350),f'{dr}/{k+1:02d}.jpg')
PRAY=('اللهم','الدعاء','دعوة','العشر','الله','رمضان كريم','استودعناك','هلال','جمعة','ختامها')
def story_cta(d,s,i):
    if s.get('ph') in('dome','mosque_moon','minaret_blue') or any(w in (s.get('h') or '') for w in PRAY): return None
    if s['t'] in('fri','occ') or d.get('holiday') or d.get('hold'): return None
    if s['t'] in('ask','choose'): return 'reply'
    if i==2 or (i==1 and zlib.crc32(d['date'].encode())%3==0): return 'اسأل عن عروض نهاية العام، حتى 10 يناير' if d['date']<=OFFER_END else 'جرّبه 14 يوم مجاناً\nhr.sahla-sa.com/lifetime'
def stories(P,d):
    row,dt=meta(d); T=TONES[dt.month]; os.makedirs(f'{OUT}/stories',exist_ok=True)
    for i,(s,sl,suf) in enumerate(zip(d['stories'],('am','mid','pm'),('-am','','-pm'))):
        t=T['st'][(i+dt.day)%3]
        if s['t'] in('photo','occ') : t='night' if s['t']=='occ' else 'navy'
        s=dict(s); c=story_cta(d,s,i)
        if c: s['cta']=c
        P.draw('story',s,dict(tone=t,slot=sl,row=row)); chk(P,f"{d['date']}{suf}"); png(P.shot(1920),f"{OUT}/stories/story-{d['date']}{suf}.png")
def reel_spec(d):
    b=list(d['reel']['beats']); c=d['reel']['cta']
    if c!='none' and not d.get('holiday'):
        b.append({'t':'end','h':'اسأل عن\nعروض نهاية العام','p':'حتى 10 يناير'} if d['date']<=OFFER_END and c=='try' else {'t':'end','h':'احفظ الريل\n*لوقت الحاجة*'} if c=='save' else {'t':'end','h':'شاركه مع\n*فريقك*'} if c=='share' else {'t':'end','h':'جرّبه 14 يوم مجاناً','p':'الرابط في البايو'})
    else: b.append({'t':'end','h':'*من فريق*\nسهلة HR'})
    return {'b':b}
def cover_art(d):
    pr=['clock','finger','talk','pic','strike','wa','calc','screen','day','list','steps']
    k=datetime.date.fromisoformat(d['date']).toordinal(); bs=[b for b in d['reel']['beats'] if b['t'] in pr]
    if not bs: return {}
    c=[b for b in bs if b['t'] in('clock','finger')]; b=c[0] if c else bs[k%len(bs)]
    return b
def vid_tones(T,dt):
    v=T['vid'] if dt.day%2 else T['vid'][::-1]
    if T['reel'] in v: v=[T['reel'],next(x for x in v if x!=T['reel'])]  # ما يتكرر لون مشهدين ورا بعض
    return v
def reels(P,d,force,cover_only=False):
    import reels as RL
    row,dt=meta(d); T=TONES[dt.month]; os.makedirs(f'{OUT}/reels',exist_ok=True); out=f"{OUT}/reels/reel-{d['date']}.mp4"
    calm=row['ram'] or bool(d.get('holiday')) or dt.weekday()==4
    v=vid_tones(T,dt)
    if not cover_only and (force or not os.path.exists(out)): RL.render(P,reel_spec(d),dict(tones=v,row=row,first=T['reel']),out,d['date'],calm)
    dur=P.p.evaluate("([s,o])=>G.reelLoad(s,o)",[reel_spec(d),dict(tones=v,row=row,first=T['reel'])])['dur']
    P.draw('cover',{'h':d['reel']['hook'],'art':cover_art(d)},dict(tone='night' if d.get('holiday') else T['reel'],month=2 if d.get('holiday') else dt.month,row=row,dur=f'0:{round(dur):02d}')); chk(P,d['date']+' cover'); jpg(P.shot(1920),out[:-4]+'-cover.jpg')
def main():
    a=argparse.ArgumentParser(); a.add_argument('--from',dest='a',default='2027-01-01'); a.add_argument('--to',dest='b',default='2027-03-31'); a.add_argument('--only',default='posts,stories,reels,captions'); a.add_argument('--part',default='1/1'); a.add_argument('--force',action='store_true'); a=a.parse_args()
    ds=[d for d in json.load(open(HERE+'/content.json'))['days'] if a.a<=d['date']<=a.b]; k,n=map(int,a.part.split('/')); ds=ds[k-1::n]; only=a.only.split(',')
    if 'captions' in only: import captions; captions.write(ds,plan,OUT)
    if set(only)&{'posts','stories','reels','covers'}:
        from engine import Page
        with Page() as P:
            for d in ds:
                if 'posts' in only: posts(P,d)
                if 'stories' in only: stories(P,d)
                if 'reels' in only or 'covers' in only: reels(P,d,a.force,'reels' not in only)
                print(d['date'],flush=True)
    for w in WARN: print('تنبيه مقاس:',w)
if __name__=='__main__': main()
