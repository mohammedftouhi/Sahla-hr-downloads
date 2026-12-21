"""رندر الريل: نلتقط الإطار فقط لما يتغير شي، وخط الدوام يُرسم فوق كل إطار"""
import io, os, subprocess, tempfile, numpy as np
from PIL import Image, ImageDraw
import music
Y=1478
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def sprite(acc,bg,R=21,S=6):
    im=Image.new('RGBA',(2*R*S,2*R*S),acc+(0,)); d=ImageDraw.Draw(im); d.ellipse([0,0,2*R*S-1,2*R*S-1],fill=acc+(255,)); c=R*S; q=8*S; d.ellipse([c-q,c-q,c+q,c+q],fill=bg+(255,))
    return np.asarray(im.resize((2*R,2*R),Image.LANCZOS)).astype(np.float32)
def render(P,spec,opt,out,seed,calm=False,frames=None):
    P.p.evaluate("async()=>{await G.ready()}"); info=P.p.evaluate("([s,o])=>G.reelLoad(s,o)",[spec,opt]); dur=info['dur']; N=round(dur*30)
    if frames is not None: # معاينة إطارات فقط
        res=[]
        for f in frames(info):
            P.p.evaluate("t=>{G.seek(t)}",f); P.p.evaluate("async()=>{await G.ready();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}"); res.append(Image.open(io.BytesIO(P.shot(1920,'jpeg'))).convert('RGB'))
        return info,res
    wav=tempfile.mktemp('.wav'); music.save(wav,dur,seed,calm,info['cuts'],info['ev'])
    tmp=out[:-4]+'.tmp.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',wav,'-c:v','libx264','-preset','veryfast','-crf','21','-maxrate','1700k','-bufsize','3400k','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    base=None; cur=None; was=False; sp=None
    for f in range(N):
        r=P.p.evaluate("t=>G.seek(t)",f/30)
        if base is None or r['busy'] or was or r['i']!=cur:
            if r['i']!=cur: P.p.evaluate("async()=>{await G.ready();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}")
            base=np.asarray(Image.open(io.BytesIO(P.shot(1920,'jpeg',94))).convert('RGB')); acc,bg=rgb(r['acc']),rgb(r['bg']); sp=sprite(acc,bg)
        was=r['busy']; cur=r['i']; a=base.copy(); x=int(round(1080*(1-(f+1)/N)))
        a[Y-7:Y+7,x:]=acc; x0=x-21; l,rg=max(0,x0),min(1080,x0+42)
        if rg>l:
            s=sp[:,l-x0:rg-x0]; al=s[...,3:]/255; reg=a[Y-21:Y+21,l:rg].astype(np.float32); a[Y-21:Y+21,l:rg]=(reg*(1-al)+s[...,:3]*al).astype(np.uint8)
        ff.stdin.write(a.tobytes())
    ff.stdin.close(); rc=ff.wait(); os.remove(wav)
    if rc: raise RuntimeError('ffmpeg '+out)
    os.replace(tmp,out); return info
