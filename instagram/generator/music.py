"""موسيقى أصلية مولّدة بالكود (numpy فقط). لا ملفات خارجية ولا حقوق لطرف ثالث."""
import numpy as np, wave, zlib
SR=44100
hz=lambda m:440*2**((m-69)/12)
STY=[ # bpm, تتابع كوردات (midi), نمط النقر
 (92,[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,66]],[0,2,3,1,2,3,1,2]),
 (100,[[62,65,69,72],[58,62,65,69],[53,57,60,65],[60,64,67,70]],[0,1,2,3,2,1,2,3]),
 (86,[[59,62,66,69],[55,59,62,66],[62,66,69,73],[57,61,64,69]],[0,3,2,3,1,3,2,1]),
 (106,[[60,63,67,70],[56,60,63,67],[63,67,70,74],[58,62,65,68]],[0,2,1,2,3,2,1,2]),
 (96,[[64,67,71,74],[60,64,67,71],[55,59,62,67],[62,66,69,72]],[3,2,1,0,1,2,3,2]),
 (90,[[55,58,62,65],[51,55,58,62],[58,62,65,69],[53,57,60,63]],[0,2,3,2,1,2,3,1])]
def bed(dur,seed,calm=False,cuts=(),ev=()):
    h=zlib.crc32(str(seed).encode()); r=np.random.default_rng(h); bpm,prog,pat=STY[h%len(STY)]
    if calm: bpm*=.72
    tr=int(r.integers(-2,3)); n=int(SR*dur); L=np.zeros(n+SR*3); R=np.zeros(n+SR*3); b=60/bpm; bar=4*b
    def add(sig,at,g,pan=.5):
        s=int(at*SR)
        if s>=n: return
        e=min(len(L),s+len(sig)); L[s:e]+=sig[:e-s]*g*(1-pan)*2; R[s:e]+=sig[:e-s]*g*pan*2
    for i in range(int(dur/bar)+1):
        ln=int((bar+.9)*SR); t=np.arange(ln)/SR; env=np.minimum(1,t/.5)*np.minimum(1,(ln/SR-t)/.9)
        ch=[m+tr for m in prog[i%4]]
        for j,m in enumerate(ch):
            f=hz(m); add((np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*1.003*t)+.12*np.sin(4*np.pi*f*t))*env,i*bar,.035,.3+.13*j)
        f=hz(ch[0]-24); tb=np.arange(int(b*1.8*SR))/SR
        for q in ([0,2] if calm else [0,1.5,2,3.5]): add(np.tanh(1.6*np.sin(2*np.pi*f*tb))*np.exp(-tb*2.6)*np.minimum(1,tb/.01),i*bar+q*b,.10)
    st=b/2; tp=np.arange(int(1.4*SR))/SR
    for k in range(int(dur/st)):
        if calm and k%2: continue
        if not calm and r.random()<.14: continue
        ch=prog[int(k*st/bar)%4]; f=hz(ch[pat[k%8]]+tr+12)
        add((np.sin(2*np.pi*f*tp)*np.exp(-tp*5)+.4*np.sin(2*np.pi*2*f*tp)*np.exp(-tp*9)+.12*np.sin(2*np.pi*5.4*f*tp)*np.exp(-tp*22))*np.minimum(1,tp/.004),k*st,.075,.3+.4*(k%2))
    if not calm:
        tk=np.arange(int(.32*SR))/SR; kick=np.sin(2*np.pi*(46*tk+9*(1-np.exp(-tk*26))))*np.exp(-tk*11)
        ns=r.standard_normal(int(.06*SR)); ns=np.diff(ns,prepend=0); sh=ns*np.exp(-np.arange(len(ns))/SR*70)
        cl=r.standard_normal(int(.16*SR)); cl=np.convolve(cl,np.ones(5)/5,'same')*np.exp(-np.arange(len(cl))/SR*26)
        for k in range(int(dur/b)):
            if k*b<bar*.5: continue
            if k%2==0: add(kick,k*b,.20)
            else: add(cl,k*b,.05,.55)
            add(sh,k*b+b/2,.022,.65); add(sh,k*b,.012,.4)
    for c in cuts[1:]: # انتقال ناعم
        m=int(.38*SR); x=np.convolve(r.standard_normal(m),np.ones(9)/9,'same')*np.sin(np.pi*np.arange(m)/m)**2; add(x,max(0,c-.16),.09)
    for c in ev: # نغمة قبول البصمة، خفيفة
        t=np.arange(int(.13*SR))/SR; add(np.sin(2*np.pi*(1320+tr*40)*t)*np.exp(-t*30)*np.minimum(1,t/.003),c,.05,.5)
    for d,g in((.11,.26),(.173,.2),(.27,.14)):
        D=int(d*SR); L[D:]+=L[:-D]*g; R[D:]+=R[:-D]*g
    L,R=L[:n],R[:n]; t=np.arange(n)/SR; fd=np.minimum(1,t/.04)*np.minimum(1,(dur-t)/.9); k=.62/max(abs(L).max(),abs(R).max())
    return (np.stack([L*fd*k,R*fd*k],1)*32767).astype('<i2')
def save(path,*a,**k):
    d=bed(*a,**k); w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
