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
        out=sg.sosfilt(sg.butter(2,38,'hp',fs=SR,output='sos'),out,0); out/=np.percentile(abs(out),99.7)+1e-9; out=np.tanh(out*drive*1.1); m=int(DUR*SR); out=out[:m]; t=np.arange(m)/SR; out*=np.minimum(1,(DUR-t)/1.3)[:,None]*np.minimum(1,t/.01)[:,None]
        wf.write('/tmp/o.wav',SR,(out/abs(out).max()*.89*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/o.wav','-af','equalizer=f=90:t=q:w=.8:g=-2,equalizer=f=300:t=q:w=1:g=-2,treble=g=6:f=4500,acompressor=threshold=-16dB:ratio=2.5:attack=12:release=160,loudnorm=I=-15:TP=-1.2:LRA=9','-ar','44100','-b:a','192k',f't/{name}.mp3'],check=True); print(name,flush=True)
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
if go('01'):
    t=T(84,1); t.sw=.35
    C=[P('57 60 64 67 71'),P('50 60 65 69 72'),P('55 59 65 69 72'),P('48 59 64 67 71')]; mel=[76,74,72,None,71,72,74,67]
    for b in range(bars(t)):
        c=C[b%4]; ch(t,'ep',4,c[1:],b*4,2.3,74); ch(t,'ep',4,c[1:],b*4+2.5,1.2,58); t.n('bass',33,c[0]-12,b*4,1.6,96); t.n('bass',33,c[0]-12,b*4+2.5,1,84); t.n('bass',33,c[0]-5,b*4+3.5,.4,70)
        t.d('X.....x.X.......',b,36); t.d('....X.......X..x',b,38,86,kit=40); t.d('x.x.x.xxx.x.x.x.',b,42,58)
        for i,m in enumerate(mel):
            if m and (b%2==0 or i>4): t.n('vib',11,m+(0 if b%4<2 else -2 if i%3==0 else 0),b*4+i*.5,.6,64)
    t.render({'ep':(.75,-.1,1,None,3800),'bass':(.7,0,.1,None,900),'drums':(.95,0,.4,None,7500),'vib':(.33,.25,1.6)},'01-هادي-ومريح',.2)
if go('02'):
    t=T(116,2); C=[P('60 64 67 71'),P('55 59 62 67'),P('57 60 64 67'),P('53 57 60 64')]; pt=[0,2,3,1,2,3,0,3]
    for b in range(bars(t)):
        c=C[b%4]
        for i in range(8): t.n('mar',12,c[pt[i]]+12,b*4+i*.5,.4,92 if i%4==0 else 74)
        for i in range(16):
            if i%3==0: t.n('plk',87,c[(i//3)%4]+24,b*4+i*.25,.2,60)
        ch(t,'pad',89,c,b*4,4,60)
        if b>1:
            for x in(0,.75,1.5,2,2.75,3.5): t.n('bass',38,c[0]-24,b*4+x,.4,92)
            t.d('X...X...X...X...',b,36,104,kit=25); t.d('....X.......X...',b,39,84,kit=25); t.d('..x...x...x...xx',b,42,66,kit=25)
        else: t.d('....x.......x...',b,37,70,kit=25)
    t.render({'mar':(.62,-.15,1),'plk':(.2,.3,1.6),'pad':(.3,0,1,250,4500),'bass':(.6,0,.05,None,1400),'drums':(.95,0,.15)},'02-تقني-نظيف',.16,side=['pad','bass'])
if go('03'):
    t=T(102,3); m=[(62,0,.5),(63,.5,.5),(66,1,.5),(67,1.5,1),(69,2.5,.5),(67,3,.5),(66,3.5,.5),(67,4,.75),(66,4.75,.25),(63,5,.5),(62,5.5,1.5),(60,7,.5),(62,7.5,.5)]; m2=[(74,0,.5),(72,.5,.25),(70,.75,.25),(69,1,.5),(70,1.5,.5),(69,2,.5),(67,2.5,.5),(66,3,1),(67,4,.5),(69,4.5,.5),(66,5,.5),(63,5.5,.5),(62,6,1.5)]
    for b in range(0,bars(t),2):
        for p,x,l in (m if (b//2)%2==0 else m2):
            t.oud(p,b*4+x,l,.9)
            if l>=1: [t.oud(p,b*4+x+k*.25,.25,.5) for k in(1,2,3) if k*.25<l]
            if b>=4: t.n('str',48,p+12,b*4+x,l*1.05,62)
    for b in range(bars(t)):
        r=[38,38,43,39][b%4]; 
        for x in(0,1.5,2,3.25): t.n('bass',38,r,b*4+x,.5,98)
        daf(t,'D..kD.t.D..k..tk',b); t.d('..x...x...x...x.',b,54,60); 
        if b>=2: t.d('X.......X.......',b,36,104,kit=25); t.d('....X.......X...',b,39,92,kit=25); t.d('......X.......X.',b,39,60,kit=25)
        ch(t,'pad',89,[r+12,r+19,r+24],b*4,4,58)
    t.render({'oud':(1.05,),'str':(.3,.2,1.4,300),'bass':(.62,0,.05,None,1300),'drums':(.62,0,.25),'pad':(.22,0,1,200)},'03-خليجي-عصري',.17)
if go('04'):
    t=T(76,4); m=[(57,0,1.5),(60,1.5,.5),(62,2,1),(64,3,1),(65,4,.75),(64,4.75,.25),(62,5,1),(60,6,2),(64,8,1.5),(65,9.5,.5),(67,10,1),(65,11,.5),(64,11.5,.5),(62,12,1),(60,13,.5),(59,13.5,.5),(57,14,2)]
    for o in range(0,40,16):
        for p,x,l in m: t.oud(p,o+x,l,.85); t.oud(p-12,o+x,l,.35) if l>=1 else 0
    C=[P('45 57 60 64'),P('41 53 60 65'),P('48 55 60 64'),P('43 55 59 62')]
    for b in range(bars(t)):
        c=C[b%4]; ch(t,'pad',89,c,b*4,4.2,70); ch(t,'str',48,[x+12 for x in c[1:]],b*4,4.1,46); t.n('cel',42,c[0],b*4,3.8,70)
        if b>0: daf(t,'D.....t...D...k.',b,.62)
    t.render({'oud':(1.15,),'pad':(.42,0,1.2),'str':(.26,0,1.5),'cel':(.42,-.1,1)},'04-عود-هادي-وفخم',.3)
if go('05'):
    t=T(110,5)
    for b in range(bars(t)):
        daf(t,['D..kD.tkD..k.ktk','D.kkD.t.D.k.D.kk'][b%2],b,1.1)
        t.d('....X.......X...',b,39,104); t.d('X.xxx.xxX.xxx.xx',b,70,50); t.d('....x.......x..x',b,37,70)
        if b%4==3: daf(t,'........kkkkkkkk',b,.8)
        if b>=2: t.d('X.....X...X.....',b,41,110,stem='tom'); t.d('..x...x...x...x.',b,54,70)
        if b>=4: t.d('......X.......X.',b,39,80,stem='c2'); t.d('X..X..X.X..X..X.',b,63,74,stem='c2'); t.d('..X..X...X.X..X.',b,62,66,stem='c2')
    t.render({'drums':(.8,0,.6),'tom':(.7,-.1,.4,None,700),'c2':(.5,.3,.5)},'05-دف-وتصفيق-بدون-لحن',.16)
if go('06'):
    t=T(120,6); C=[P('57 60 64 67 71'),P('53 57 60 64 67'),P('50 57 60 65 69'),P('52 59 62 67 71')]
    for b in range(bars(t)):
        c=C[b%4]
        for x in(.5,1.75,2.5): ch(t,'ep',5,c[1:],b*4+x,.35,82)
        for x,k in((0,0),(.75,0),(1.5,12),(2.25,0),(3,7),(3.5,12)): t.n('bass',39,c[0]-24+k,b*4+x,.4,98)
        ch(t,'pad',89,c,b*4,4,52); t.d('X...X...X...X...',b,36,112,kit=25); t.d('..X...X...X...X.',b,46,64,kit=25); t.d('x.x.x.x.x.x.x.xx',b,42,44,kit=25)
        if b>=2: t.d('....X.......X...',b,39,92,kit=25)
        if b>=4 and b%2==0: [t.n('ld',80,p,b*4+x,.4,60) for p,x in((76,0),(79,.75),(81,1.5),(79,2.5),(76,3.25))]
    t.render({'ep':(.6,-.1,1.2,200),'bass':(.7,0,.05,None,1100),'pad':(.26,0,1,300,5000),'drums':(1,0,.12),'ld':(.14,.2,2,None,4000)},'06-هاوس-راقي',.18,side=['pad','bass','ep'])
if go('07'):
    t=T(96,7); C=[P('57 60 64'),P('53 57 60'),P('60 64 67'),P('55 59 62')]
    for b in range(bars(t)):
        c=C[b%4]
        for i in range(8): t.n('stc',48,c[[0,2,1,2,0,2,1,2][i]]+(0 if b<4 else 12),b*4+i*.5,.22,84+(18 if i%4==0 else 0))
        for i in range(8): t.n('low',42,c[0]-12,b*4+i*.5,.25,80+(20 if i%4==0 else 0))
        ch(t,'pno',0,[c[0]-12,c[0],c[1]+12,c[2]+12],b*4,3.6,82)
        if b>=2: ch(t,'brs',61,[c[0]-12,c[2]-12,c[0]],b*4,3.4,64+b*4)
        t.d('X.......' if b<4 else 'X...X.X.',b,41,116,stem='tk'); t.d('........' if b<2 else '..x.X.xx',b,43,100,stem='tk')
        if b>=4: t.d('....X...',b,38,96,kit=16); t.n('drums',16,49,b*4,2,84,True) if b%4==0 else 0
        for i,p in enumerate((76,79,76,74) if b%2==0 else (72,74,71,72)): t.n('vio',48,p+(12 if b>=6 else 0),b*4+i,1.05,70) if b>=4 else 0
    t.render({'stc':(.6,.2,1),'low':(.6,-.2,.7),'pno':(.55,0,1),'brs':(.42,0,1.3),'tk':(.9,0,.8,None,2500),'drums':(.5,0,.6),'vio':(.4,.1,1.4)},'07-سينمائي-ملهم',.27)
if go('08'):
    t=T(142,8); m=[69,72,76,72,77,76,72,71]
    for b in range(bars(t)):
        for i,p in enumerate(m): t.n('bel',14 if 0 else 10,p-(0 if b%4<2 else 2),b*4+i*.5,.6,86 if i%2==0 else 66)
        r=[33,33,29,31][b%4]
        for x,l in(((0,1.4),(1.75,.7),(2.75,1)) if b%2==0 else ((0,1.4),(2.5,1.2))): t.n('808',38,r,b*4+x,l,120)
        t.d('X.....X...X.....',b,36,116,kit=25); t.d('........X.......',b,39,112,kit=25); t.d('........X.......',b,40,90,kit=25)
        t.d(['x.x.x.x.x.x.xxxx','x.xxx.x.xxx.x.x.'][b%2],b,42,72,kit=25)
        if b%4==3: t.d('........................xxxxxxxx',b,42,66,kit=25)
        ch(t,'pad',91,[57,60,64] if b%4<2 else [53,57,60],b*4,4,46)
    t.render({'bel':(.42,.1,1.6),'808':(.95,0,.03,None,420),'drums':(.85,0,.12),'pad':(.18,0,1.4,300)},'08-تراب-شبابي',.18,1.25)
if go('09'):
    t=T(104,9); C=[P('55 59 62 67'),P('50 57 62 66'),P('52 59 64 67'),P('48 55 60 64')]; mel=[(74,0,.5),(76,.5,.5),(79,1,1),(78,2,.5),(76,2.5,.5),(74,3,1)]
    for b in range(bars(t)):
        c=C[b%4]
        for i in range(8): t.n('gtr',25,c[[0,2,3,2,1,3,2,3][i]],b*4+i*.5,.6,80 if i%4==0 else 62)
        ch(t,'pno',0,[c[0]-12]+[x+12 for x in c[1:]],b*4,1.8,70); ch(t,'pno',0,[x+12 for x in c[1:]],b*4+2.5,1,56)
        if b%2==1 or b>=4: [t.n('glk',9,p+(0 if b%4<2 else -2 if p==79 else 0),b*4+x,l,62) for p,x,l in mel]
        t.n('bass',32,c[0]-12,b*4,1.4,86); t.n('bass',32,c[0]-12,b*4+2,1.4,80)
        t.d('....X.......X...',b,39,84); 
        if b>=2: t.d('X.....X.X.......',b,36,96); t.d('x.x.x.x.x.x.x.x.',b,70,56)
    t.render({'gtr':(.55,-.2,.8),'pno':(.55,.1,1),'glk':(.2,.25,1.5),'bass':(.55,0,.1,None,1200),'drums':(.7,0,.35)},'09-متفائل-وخفيف',.2)
if go('10'):
    t=T(108,10); t.sw=.12
    for b in range(bars(t)):
        r=[40,40,45,43][b%4]
        for x,k,v in((0,0,112),(.75,12,96),(1.5,0,90),(1.75,3,84),(2.25,5,98),(2.75,6,88),(3,7,100),(3.5,10,90)): t.n('bass',36,r-12+k,b*4+x,.3,v)
        c=[r+12+k for k in(4,10,14)]
        for x in(.5,1.25,2.5,3.25): ch(t,'gtr',28,[p+7 for p in c],b*4+x,.12,84)
        ch(t,'clv',7,c,b*4+.75,.2,80); ch(t,'clv',7,c,b*4+2,.2,72)
        if b>=2: ch(t,'brs',61,[p+12 for p in c],b*4+(3.5 if b%2 else 1.5),.3,104); ch(t,'brs',61,[p+12 for p in c],b*4+(3.75 if b%2 else 1.75),.3,88)
        t.d('X..X..x...X..X..',b,36,110,kit=8); t.d('....X..x.x..X...',b,38,106,kit=8); t.d('x.xxx.xxx.xxx.x.',b,42,66,kit=8); t.d('..............x.',b,46,70,kit=8)
    t.render({'bass':(.8,0,.05),'gtr':(.4,-.3,.5),'clv':(.4,.25,.5),'brs':(.42,.1,.9),'drums':(.95,0,.25)},'10-مرح-وفكاهي',.14)
