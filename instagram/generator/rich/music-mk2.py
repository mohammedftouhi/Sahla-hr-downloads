import numpy as np, pretty_midi as pm, subprocess, sys, scipy.signal as sg, scipy.io.wavfile as wf, os
SR=44100; SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; DUR=24
class T:
    def __init__(s,bpm,seed=1): s.b=60/bpm; s.st={}; s.ks=[]; s.fx=[]; s.r=np.random.default_rng(seed); s.sw=0
    def n(s,stem,prog,p,beat,ln,v=90,drum=False):
        L=s.st.setdefault(stem,(prog,drum,[]))[2]
        sixteenth=round(beat*4); sw=s.sw*s.b/4 if sixteenth%2 else 0
        t=beat*s.b+sw+float(s.r.normal(0,.004)); t=max(0,t)
        if t<DUR: L.append(pm.Note(int(np.clip(v+s.r.integers(-7,8),1,127)),int(p),t,t+max(.05,ln*s.b)))
    def d(s,pat,bar,k,v=100,stem='drums',kit=0):
        for i,c in enumerate(pat):
            if c!='.': s.n(stem+'_k' if stem=='drums' and k in(35,36,41,43) else stem,kit,k,bar*4+i*4/len(pat),.2,v*(1 if c=='X' else .62 if c=='x' else .4),True)
    def oud(s,p,beat,ln=1,v=.8): s.ks.append((p,beat*s.b+float(s.r.normal(0,.005)),ln*s.b,v))
    def render(s,mix,name,rev=.18,drive=1.0,side=None):
        n=int(SR*(DUR+1)); out=np.zeros((n,2)); send=np.zeros((n,2))
        for st,(prog,drum,notes) in s.st.items():
            m=pm.PrettyMIDI(); i=pm.Instrument(prog,drum); i.notes=notes; m.instruments=[i]; m.write('/tmp/x.mid')
            subprocess.run(['fluidsynth','-ni','-q','-g','.6','-R','0','-C','0','-r',str(SR),'-F','/tmp/x.wav',SF,'/tmp/x.mid'],check=True,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
            a=wf.read('/tmp/x.wav')[1].astype(float)/32768; a=a[:n]; a=np.pad(a,((0,n-len(a)),(0,0)))
            q=list(mix.get(st.replace('_k',''),(1,))); q=q+[1,0,1,None,None][len(q):]; g,pan,rv,lo,hi=q; g=g*(.85 if st=='drums_k' else .6 if st=='drums' else 1); rv=rv*(.3 if st=='drums_k' else 1)
            if lo: a=sg.sosfilt(sg.butter(2,lo,'hp',fs=SR,output='sos'),a,0)
            if hi: a=sg.sosfilt(sg.butter(2,hi,'lp',fs=SR,output='sos'),a,0)
            hpd=sg.sosfilt(sg.butter(2,45,'hp',fs=SR,output='sos'),a,0); ac=np.abs(hpd).max(1); e=np.sqrt((hpd[ac>ac.max()*.03]**2).mean()+1e-12); pk=ac.max()+1e-9; a=np.tanh(hpd*min(g*.17/e, g*.8/pk)); a[:,0]*=min(1,1-pan); a[:,1]*=min(1,1+pan)
            if side and st in side:
                e=np.ones(n)
                for b in np.arange(0,DUR/s.b): 
                    k=int(b*s.b*SR); L=int(.28*SR); e[k:k+L]=np.minimum(e[k:k+L],(.25+.75*np.linspace(0,1,L)**1.4)[:len(e[k:k+L])])
                a*=e[:,None]
            out+=a; send+=a*rv
        if s.ks:
            a=np.zeros(n+SR*3)
            for p,t,ln,v in s.ks:
                for det,g in((1,1),(1.0035,.75)):
                    f=440*2**((p-69)/12)*det; N=int(SR/f); L=int(SR*1.6); x=s.r.uniform(-1,1,N); x=np.convolve(x,np.ones(5)/5,'same'); pk=max(1,int(N*.13)); x=x-np.roll(x,pk)
                    b=np.zeros(L); b[:N]=x; y=sg.lfilter([1],np.r_[1,np.zeros(N-1),-.4985*.997*1.0,-.4985*.997],b); y*=np.exp(-np.arange(L)/SR*2.2); k=max(0,int((t+(det-1)*2)*SR))
                    if k<n: e=min(len(a),k+L); a[k:e]+=y[:e-k]*v*g/(abs(y).max()+1e-9)
            a=a[:n]; bod=sum(sg.sosfilt(sg.butter(1,[c*.8,c*1.25],'bp',fs=SR,output='sos'),a)*w for c,w in((110,.8),(210,.8),(420,.5))); a=a*.75+bod; a/=abs(a).max(); g=mix.get('oud',(1,))[0]*.5; o=np.stack([a*.95,a],1)*g; out+=o; send+=o*1.4
        for f in s.fx: f(out,send,s)
        L=int(SR*1.5); ir=s.r.standard_normal((L,2))*np.exp(-np.arange(L)/SR*4.2)[:,None]; ir=sg.sosfilt(sg.butter(2,[250,6500],'bp',fs=SR,output='sos'),ir,0); ir/=np.sqrt((ir**2).sum(0))
        w=np.stack([sg.fftconvolve(send[:,c],ir[:,c])[:n] for c in(0,1)],1); out+=w*rev*2
        out=sg.sosfilt(sg.butter(2,38,'hp',fs=SR,output='sos'),out,0); out/=np.percentile(abs(out),99.7)+1e-9; out=np.tanh(out*drive*.75); m=int(DUR*SR); out=out[:m]; t=np.arange(m)/SR; out*=np.minimum(1,(DUR-t)/1.3)[:,None]*np.minimum(1,t/.06)[:,None]
        wf.write('/tmp/o.wav',SR,(out/abs(out).max()*.89*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/o.wav','-af','equalizer=f=90:t=q:w=.8:g=-2,equalizer=f=300:t=q:w=1:g=-2,treble=g=1:f=5000,lowpass=f=9500:p=1,acompressor=threshold=-20dB:ratio=1.8:attack=25:release=260,loudnorm=I=-17:TP=-1.2:LRA=9','-ar','44100','-b:a','192k',f't/{name}.mp3'],check=True); print(name,flush=True)
def bars(t): return int(np.ceil(DUR/(4*t.b)))
def daf(t,pat,bar,v=1.0):
    # دف: دُم / تك بالتوليد
    def f(out,send,s):
        for i,c in enumerate(pat):
            if c=='.': continue
            k=int((bar*4+i*4/len(pat))*s.b*SR+s.r.normal(0,120)); k=max(0,k); L=int(.45*SR); tt=np.arange(L)/SR
            if c=='D': y=np.sin(2*np.pi*(72*tt+3*(1-np.exp(-tt*30))))*np.exp(-tt*9)+.25*s.r.standard_normal(L)*np.exp(-tt*60)
            else: y=sg.sosfilt(sg.butter(2,[900,5200],'bp',fs=SR,output='sos'),s.r.standard_normal(L))*np.exp(-tt*(38 if c=='t' else 26))*(.7 if c=='t' else 1.2)
            e=min(len(out),k+L)
            if e>k: z=y[:e-k,None]*.36*v*np.array([1,.92 if c=='D' else 1.1]); out[k:e]+=z; send[k:e]+=z*.5
    t.fx.append(f)
def ch(t,stem,prog,notes,beat,ln,v): [t.n(stem,prog,p,beat,ln,v) for p in notes]
only=sys.argv[1:]
def go(n): return not only or n[:2] in only
P=lambda s:[int(x) for x in s.split()]

def soft(t,b,kick='x.......x.......',snare='....x.......x...',hat='..-...-...-...-.',kit=0,sk=37):
    t.d(kick,b,36,84,kit=kit); t.d(snare,b,sk,58,kit=kit); t.d(hat,b,42,60,kit=kit)
def mel(t,stem,prog,notes,off,v): [t.n(stem,prog,p,off+x,l,v) for p,x,l in notes]
R=range
if go('11'):
    t=T(76,11);t.sw=.3;C=[P('53 57 60 64 67'),P('52 55 59 62 67'),P('50 53 57 60 64'),P('55 59 62 65 69')]
    M=[[(76,0,1.5),(74,1.5,.5),(72,2,1.5)],[(71,0,1),(74,1,.5),(79,1.5,2)],[(77,0,1.5),(76,1.5,.5),(72,2,2)],[(74,.5,1),(71,1.5,2)]]
    for b in R(bars(t)):
        c=C[b%4];[t.n('pno',0,p,b*4+i*.04,3.4,54) for i,p in enumerate(c)];[t.n('pno',0,p,b*4+2.5,1.3,40) for p in c[2:]];mel(t,'top',0,M[b%4],b*4,62)
        t.n('bass',32,c[0]-12,b*4,1.7,74);t.n('bass',32,c[0]-12,b*4+2.5,1.2,62);ch(t,'pad',89,c[1:4],b*4,4.2,48)
        if b>0:soft(t,b,'x.....-.x.......',kit=40)
    t.render({'pno':(.7,-.1,1,90,2600),'top':(.55,.1,1.6,None,3200),'bass':(.55,0,.1,None,600),'pad':(.3,0,1.3,200,2200),'drums':(.32,0,.5,None,5000)},'11-بيانو-ليلي',.24)
if go('12'):
    t=T(68,12);C=[P('45 57 60 64 71'),P('41 53 57 60 67'),P('48 55 60 64 71'),P('43 55 59 62 69')];M=[[(76,0,2),(72,2,1),(74,3,1)],[(72,0,3),(69,3,1)],[(67,0,1),(72,1,1),(76,2,2)],[(74,0,4)]]
    for b in R(bars(t)):
        c=C[b%4];ch(t,'str',48,[c[0],c[1],c[3]],b*4,4.6,58);ch(t,'pad',91,c[1:],b*4,4.5,50)
        for i,k in enumerate((1,2,3,4,3,2,3,2)):t.n('pno',0,c[k]+12,b*4+i*.5,1.2,54 if i%4==0 else 42)
        if b>=1:mel(t,'vln',49,M[b%4],b*4,54)
        t.n('low',43,c[0]-12,b*4,4,56)
        if b>=3:t.n('drums',48,41,b*4,1,58,True)
    t.render({'str':(.55,0,1.3,None,3000),'pad':(.35,0,1.2,150,2600),'pno':(.6,.1,1.5,None,3600),'vln':(.36,-.15,1.7,None,3200),'low':(.4,0,.6,None,500),'drums':(.25,0,1,None,900)},'12-أفق-هادي',.32)
if go('13'):
    t=T(82,13);t.sw=.3;C=[P('52 59 62 67 71'),P('45 57 60 64 67'),P('50 57 60 66 69'),P('55 59 62 66 69')]
    for b in R(bars(t)):
        c=C[b%4]
        for i,k in enumerate((0,2,3,4,2,3,4,3)):t.n('gtr',24,c[k],b*4+i*.5,1.1,66 if i%4==0 else 50)
        ch(t,'ep',4,c[1:4],b*4,3,46);t.n('bass',32,c[0]-12,b*4,1.6,74);t.n('bass',32,c[0]-5,b*4+2.5,1.1,60)
        if b%2==1:mel(t,'top',11,[(79,0,1),(76,1,.5),(74,1.5,2)],b*4,46)
        if b>0:soft(t,b,'x.....x...x.....',kit=40)
    t.render({'gtr':(.8,-.15,1,80,3800),'ep':(.4,.15,1,None,2200),'bass':(.55,0,.1,None,600),'top':(.24,.2,1.8,None,3000),'drums':(.32,0,.4,None,5500)},'13-جيتار-دافي',.2)
if go('14'):
    t=T(132,14);C=[P('57 60 64 69'),P('53 57 60 65'),P('48 55 60 64'),P('55 59 62 67')]
    for b in R(bars(t)):
        c=C[(b//2)%4]
        if b%2==0:
            ch(t,'pad',89,c,b*4,8.4,54);t.n('808',38,c[0]-24,b*4,3,86);t.n('808',38,c[0]-24,b*4+5,1.6,72)
        for i,k in enumerate((3,2,1,2) if b%2==0 else (2,3,2,1)):t.n('bel',4,c[k]+12,b*4+i,1.6,58 if i==0 else 46)
        if b>=2:t.d('x.........-.....',b,36,78,kit=25);t.d('........x.......',b,37,60,kit=25);t.d('x.-.x.-.x.-.x.--',b,42,46,kit=25)
        if b>=8 and b%2==0:mel(t,'top',88,[(76,0,3),(72,3,2),(74,5,3)],b*4,44)
    t.render({'pad':(.5,0,1.1,150,2400),'808':(.62,0,.05,None,300),'bel':(.55,.1,1.7,None,2600),'drums':(.3,0,.3,None,6000),'top':(.25,-.1,1.6,None,2400)},'14-تراب-هادي',.24)
if go('15'):
    t=T(100,15);C=[P('57 60 64 67'),P('53 57 60 64'),P('60 64 67 71'),P('55 59 62 67')]
    for b in R(bars(t)):
        c=C[b%4];ch(t,'pad',89,c,b*4,4.3,54)
        for i in R(8):t.n('plk',11,c[(0,2,1,3,2,1,3,2)[i]]+12,b*4+i*.5,.8,56 if i%4==0 else 44)
        for x in(0,1.5,2.5):t.n('bass',39,c[0]-24,b*4+x,.9,72)
        t.d('x...x...x...x...',b,36,76,kit=25)
        if b>1:t.d('..-...-...-...-.',b,42,54,kit=25)
    t.render({'pad':(.55,0,1,180,2800),'plk':(.5,.15,1.7,None,3400),'bass':(.5,0,.05,None,500),'drums':(.34,0,.15,None,6000)},'15-إلكتروني-ناعم',.22,side=['pad'])
if go('16'):
    t=T(72,16);C=[P('48 55 60 64 67'),P('45 52 57 60 64'),P('41 53 57 60 65'),P('43 50 55 59 62')]
    for b in R(bars(t)):
        c=C[b%4]
        for i,k in enumerate((0,2,3,4,3,2,3,2)):t.n('gtr',24,c[k],b*4+i*.5,1.6,64 if i==0 else 50)
        mel(t,'top',24,[[(76,0,1),(79,1,1),(76,2,2)],[(72,0,1.5),(74,1.5,.5),(76,2,2)],[(77,0,1),(76,1,1),(72,2,2)],[(74,0,3.5)]][b%4],b*4,58)
        ch(t,'str',48,c[2:],b*4,4.4,40) if b>1 else 0
    t.render({'gtr':(.8,-.2,1,70,3600),'top':(.6,.2,1.4,None,4200),'str':(.28,0,1.5,None,2400)},'16-جيتار-كلاسيك-هادي',.25)
if go('17'):
    t=T(80,17);C=[P('50 57 62 66 69'),P('47 54 59 62 66'),P('43 55 59 62 67'),P('45 52 57 61 64')]
    for b in R(bars(t)):
        c=C[b%4]
        for i,k in enumerate((0,1,2,3,4,3,2,1)):t.n('hrp',46,c[k]+(12 if i>1 else 0),b*4+i*.5,1.8,62 if i==0 else 48)
        ch(t,'str',48,c[1:4],b*4,4.4,48);t.n('low',42,c[0]-12 if c[0]>45 else c[0],b*4,4,52)
        if b>1:mel(t,'fl',73,[[(78,0,2),(76,2,2)],[(74,0,3),(73,3,1)],[(74,0,2),(71,2,2)],[(73,0,4)]][b%4],b*4,46)
    t.render({'hrp':(.75,.1,1.4,None,4200),'str':(.45,0,1.3,None,2800),'low':(.35,0,.6,None,600),'fl':(.26,-.1,1.9,None,3000)},'17-هارب-وكمان',.28)
if go('18'):
    t=T(88,18);t.sw=.4;C=[P('50 60 64 65 69'),P('43 59 64 65 69'),P('48 59 62 64 67'),P('45 55 61 64 67')]
    for b in R(bars(t)):
        c=C[b%4];ch(t,'ep',4,c[1:],b*4,1.6,56);ch(t,'ep',4,c[1:],b*4+2.5,1.2,44)
        for x,p in enumerate((c[0]-12,c[0]-5,c[0],c[0]-3)):t.n('bass',32,p,b*4+x,.9,70 if x==0 else 58)
        if b%2==0 and b:mel(t,'top',4,[(76,.5,.5),(77,1,.5),(81,1.5,1.5),(79,3,1)],b*4,54)
        t.d('x.......-.......',b,36,60,kit=40);t.d('....-.......-...',b,38,60,kit=40);t.d('x...x.-.x...x.-.',b,51,42,kit=40)
    t.render({'ep':(.75,-.1,1,120,3000),'bass':(.6,0,.15,None,800),'top':(.45,.15,1.5,None,3400),'drums':(.3,0,.6,None,5000)},'18-جاز-مقهى',.18)
if go('19'):
    t=T(92,19);C=[P('48 60 64 67 74'),P('45 57 60 67 72'),P('53 57 60 65 72'),P('43 55 59 62 69')]
    for b in R(bars(t)):
        c=C[b%4];ch(t,'pad',95 if 0 else 89,c[1:],b*4,4.4,54)
        for i in R(8):t.n('pls',48+3 if 0 else 45,c[1 if i%2==0 else 3],b*4+i*.5,.3,50 if i%4==0 else 40)
        t.n('pno',0,c[4],b*4,2.5,58);t.n('pno',0,c[3]+12,b*4+1.5,2,46);t.n('pno',0,c[2]+12,b*4+3,1.2,44)
        t.n('bass',39,c[0]-12,b*4,3.6,62)
        if b>1:t.d('x.......x.......',b,36,70,kit=25);t.d('-.-.-.-.-.-.-.-.',b,70,44)
    t.render({'pad':(.55,0,1.1,150,2600),'pls':(.42,-.15,1,None,2800),'pno':(.6,.1,1.6,None,3800),'bass':(.42,0,.1,None,450),'drums':(.26,0,.3,None,5000)},'19-أعمال-هادية',.24)
if go('20'):
    t=T(74,20);C=[P('50 57 62 65'),P('46 53 58 62'),P('43 55 58 62'),P('45 52 57 61')]
    M=[[(69,0,1.5),(70,1.5,.5),(69,2,1),(67,3,1)],[(65,0,1.5),(67,1.5,.5),(65,2,2)],[(62,0,1),(65,1,1),(67,2,1),(70,3,1)],[(69,0,1),(67,1,.5),(64,1.5,.5),(61,2,2)]]
    for b in R(bars(t)):
        c=C[b%4];ch(t,'pad',89,c,b*4,4.4,54);[t.n('gtr',24,c[k],b*4+i,1.8,54) for i,k in enumerate((0,2,3,1))]
        mel(t,'ney' if b%8>=4 else 'lead',(75 if b%8>=4 else 24),M[b%4],b*4,56);t.n('low',42,c[0]-12 if c[0]>47 else c[0],b*4,4,50)
        t.d('x.....-...x.....',b,41,54,stem='fr')
    t.render({'pad':(.5,0,1.1,150,2400),'gtr':(.55,-.2,1,None,3200),'lead':(.62,.1,1.3,None,3600),'ney':(.36,.1,1.9,None,2600),'low':(.35,0,.6,None,500),'fr':(.28,0,.8,None,700)},'20-شرقي-هادي',.28)
