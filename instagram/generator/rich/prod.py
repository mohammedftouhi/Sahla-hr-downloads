import json,sys,os,subprocess,base64,re,datetime,time,zlib
sys.path.insert(0,'/home/claude/gen2/instagram/generator')
import build as B
from playwright.sync_api import sync_playwright
D=json.load(open('/home/claude/gen2/instagram/generator/content.json'))['days']
OUT='/home/claude/rich/out'; F=30
NV={'ask':6,'photo':4,'choose':3,'screen':3,'big':4,'truth':3,'list':3,'num':3,'talk':3,'qa':2,'day':1,'vs':1,'steps':2,'icon':1,'strike':1,'calc':2,'wa':2,'plus':1,'finger':1,'fri':3,'occ':2,'pic':4,'clock':1}
CITY=['sunset','riyadh_road','kingdom','faisaliah','riyadh_air','riyadh_night'];HOLY=['dome','minaret_blue','mosque_moon','sunset']
GR=re.compile('شهر مبارك|رمضان على خير|شهر مضى|المقبولين|عيد مبارك|من القلب|بلّغنا')
PH=['riyadh_road','cafe','writing','kingdom','calc_desk','riyadh_night','tablet','barista','faisaliah','white_desk','site','notebook','sunset','charts','riyadh_air','clipboard']
MOOD={'soft':['13','01','18'],'info':['19','15'],'hype':['07','08'],'story':['14','13','18'],'feat':['15','19','01']}
MT={'ask':'soft','choose':'soft','talk':'soft','qa':'soft','num':'info','truth':'info','calc':'info','screen':'feat','list':'feat','steps':'feat','plus':'feat','day':'story','photo':'story','strike':'story','vs':'story','big':'hype','icon':'hype','clock':'hype'}
OWN=re.compile('مرة وحدة|ملكك|يبقى لك|النسخة|تملك|رخصة|بدون تجديد|لك للأبد')
class Pick:
    def __init__(s): s.c={};s.ph=0;s.rec=[];s.m={};s.lm=None
    def v(s,t,x):
        n=NV[t];k=s.c.get(t,0);s.c[t]=k+1;v=k%n
        if t=='big' and v==3 and not OWN.search(x.get('h','')): v=(k//4)%3
        return v
    def photo(s,avoid=()):
        for _ in range(40):
            p=PH[s.ph%len(PH)];s.ph+=1
            if p not in s.rec[-7:] and p not in avoid: break
        s.rec.append(p);return p
    def music(s,mood):
        L=MOOD[mood];k=s.m.get(mood,0)
        for _ in range(4):
            m=L[k%len(L)];k+=1
            if m!=s.lm: break
        s.m[mood]=k;s.lm=m;return m
def plan():
    S=Pick();R=Pick();P=[]
    for d in D:
        dt=datetime.date.fromisoformat(d['date']);ram=B.RAM[0]<=d['date']<=B.RAM[1];quiet=ram or bool(d.get('holiday')) or dt.weekday()==4
        day={'date':d['date'],'stories':[],'reel':None}
        for i,(s,suf) in enumerate(zip(d['stories'],('-am','','-pm'))):
            c=B.story_cta(d,s,i);c=None if s['t']=='num' and (s.get('p') or s.get('src')) else c;v=S.v(s['t'],s)
            if s.get('ph'): S.rec.append(s['ph'])
            nm=None if (s['t'] in('fri','occ') or quiet) else S.music(MT.get(s['t'],'soft'))
            day['stories'].append(dict(t=s['t'],v=v,s=s,cta=c,ph=S.photo(),suf=suf,mus=nm))
        bs=[]
        sp=B.reel_spec(d)['b']
        for i,b in enumerate(sp):
            t=b['t'];x=dict(b);ph=R.photo()
            if GR.search(x.get('h','')) or (d.get('holiday') and '-03-09'<=d['date'][4:]<='-03-10'): ph=HOLY[(i+dt.day)%4]
            elif d.get('holiday'): ph=CITY[(i+dt.day)%6]
            if d.get('holiday') and x.get('ph') in PH and x['ph'] not in CITY+['site','cafe']+HOLY: x['ph']=ph
            if t=='say':
                if i==0: t,v=[('big',1),('photo',0),('big',0),('ask',5),('big',2)][R.c.setdefault('hook',0)%5];R.c['hook']+=1
                else:
                    k=R.c.get('say',0);R.c['say']=k+1;t,v=[('big',2),('ask',5),('photo',1),('big',0),('photo',0),('big',1),('photo',2)][k%7]
                    if OWN.search(x.get('h','')) and k%2==0: t,v='big',3
                if t=='photo': x['ph']=ph
            elif t=='end': v=0
            else: v=R.v(t,x)
            n=len(b.get('m') or b.get('r') or (b.get('i') if b['t'] in('list','steps','strike','day','plus') else None) or [])
            words=len(((b.get('h') or '')+' '+(b.get('p') or '')).split())
            du=1.5+n*.95+(.5 if n else 0) if n else max({'say':2.4,'pic':2.6,'screen':3.4,'end':3.0,'vs':3.8}.get(b['t'],2.8),1.1+words*.28)
            bs.append(dict(t=t,v=v,s=x,ph=ph,d=round(du*30)/30))
        T=sum(b['d'] for b in bs);k=26/T if T>26 else 1
        for b in bs:b['d']=round(b['d']*k*30)/30
        tg=d['reel'].get('tag');mood={'pay':'info','eos':'info','offer':'hype','own':'hype'}.get(tg) or ['story','feat','soft','hype'][zlib.crc32(d['date'].encode())%4]
        day['reel']=dict(b=bs,mus=None if quiet else R.music(mood));P.append(day)
    return P
def ff(out,wav,dur,crf,maxr):
    a=['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(F),'-i','-']
    if wav: a+=['-ss',str(wav[1]),'-t',f'{dur:.3f}','-i',f'/home/claude/music/ok32/{wav[0]}.wav','-map','0:v','-map','1:a','-af',f'afade=t=in:d=0.15,afade=t=out:st={dur-1:.2f}:d=1','-c:a','aac','-b:a','128k']
    a+=['-c:v','libx264','-preset','veryfast','-crf',str(crf),'-maxrate',maxr,'-bufsize','4M','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out]
    return subprocess.Popen(a,stdin=subprocess.PIPE)
class Eng:
    def __enter__(s):
        s.p=sync_playwright().start();s.b=s.p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files','--hide-scrollbars','--force-color-profile=srgb'])
        s.g=s.b.new_page(viewport={'width':1080,'height':1920});s.er=[];s.g.on('pageerror',lambda e:s.er.append(str(e)));s.g.goto('file:///home/claude/rich/p.html')
        s.g.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");s.c=s.g.context.new_cdp_session(s.g);return s
    def __exit__(s,*a): s.b.close();s.p.stop()
    def j(s,q=90): return base64.b64decode(s.c.send('Page.captureScreenshot',{'format':'jpeg','quality':q,'optimizeForSpeed':True})['data'])
    def raf(s): s.g.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
    def story(s,x,date,video=True):
        e=s.g.evaluate("([t,v,s,c])=>story(t,v,s,c)",[x['t'],x['v'],x['s'],{'cta':x['cta'],'ph':x['ph']}])
        if s.er: raise RuntimeError(s.er)
        base=f"{OUT}/stories/story-{date}{x['suf']}"
        s.g.evaluate('at(20)');s.raf();still=s.j(93);open(base+'.jpg','wb').write(still)
        if not video: return
        dur=max(8.0,round(e+4.5,1));k=zlib.crc32((date+x['suf']).encode())%3
        f=ff(base+'.tmp.mp4',(x['mus'],[0,0,8][k]) if x['mus'] else None,dur,22,'2600k');n=int(e*F)+2
        for i in range(int(dur*F)):
            if i<n: s.g.evaluate(f'at({i/F+.12})');fr=s.j()
            else: fr=still
            f.stdin.write(fr)
        f.stdin.close();assert f.wait()==0;os.rename(base+'.tmp.mp4',base+'.mp4')
    def reel(s,r,date,video=True):
        i=s.g.evaluate("b=>reel(b)",r['b']);
        if s.er: raise RuntimeError(s.er)
        base=f"{OUT}/reels/reel-{date}"
        s.g.evaluate('rt(1.9)');s.raf();open(base+'-cover.jpg','wb').write(s.j(92))
        if not video:
            t=0
            for q,b in enumerate(r['b']):
                t+=b['d'];s.g.evaluate(f"rt({t-.05})");s.raf();open(f"{base}-s{q}.jpg",'wb').write(s.j(80))
            return
        dur=i['dur'];f=ff(base+'.tmp.mp4',(r['mus'],0) if r['mus'] else None,dur,23,'1500k');last=None
        for k in range(int(round(dur*F))):
            busy=s.g.evaluate(f'rt({k/F})')
            if busy or last is None: last=s.j()
            f.stdin.write(last)
        f.stdin.close();assert f.wait()==0;os.rename(base+'.tmp.mp4',base+'.mp4')
if __name__=='__main__':
    mode,a,b,part=sys.argv[1:5];k,n=map(int,part.split('/'));os.makedirs(OUT+'/stories',exist_ok=True);os.makedirs(OUT+'/reels',exist_ok=True);t0=time.time();lim=float(sys.argv[5]) if len(sys.argv)>5 else 1e9
    P=[d for d in plan() if a<=d['date']<=b][k-1::n]
    with Eng() as E:
        for d in P:
            if 's' in mode:
                for x in d['stories']:
                    if time.time()-t0>lim: print('وقف',d['date']);sys.exit()
                    p=f"{OUT}/stories/story-{d['date']}{x['suf']}"
                    if not os.path.exists(p+('.mp4' if 'V' in mode else '.jpg')): E.story(x,d['date'],'V' in mode)
            if 'r' in mode:
                if time.time()-t0>lim: print('وقف',d['date']);sys.exit()
                p=f"{OUT}/reels/reel-{d['date']}"
                if not os.path.exists(p+('.mp4' if 'V' in mode else '-cover.jpg')): E.reel(d['reel'],d['date'],'V' in mode)
    print('تم',part,round(time.time()-t0))
