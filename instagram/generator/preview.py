#!/usr/bin/env python3
"""معاينات: python3 preview.py grid OUT FROM TO | stories OUT FROM TO | posts OUT FROM TO (كل الشرائح)"""
import sys,os,glob,datetime
from PIL import Image,ImageDraw
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def days(a,b):
    a,b=map(datetime.date.fromisoformat,(a,b)); return [str(a+datetime.timedelta(i)) for i in range((b-a).days+1)]
def grid(o,a,b,w=300):
    ds=days(a,b)[::-1]; h=w*4//3; W=Image.new('RGB',(3*w+8,len(ds)*(h+4)),'white')
    for r,d in enumerate(ds):
        L=Image.open(f'{OUT}/posts/{d}-2/01.jpg').crop((34,0,1046,1350)); M=Image.open(f'{OUT}/reels/reel-{d}-cover.jpg').crop((0,240,1080,1680)); R=Image.open(f'{OUT}/posts/{d}-1/01.jpg').crop((34,0,1046,1350))
        for c,im in enumerate((L,M,R)): W.paste(im.resize((w,h),Image.LANCZOS),(c*(w+4),r*(h+4)))
    W.save(o,quality=88)
def sheet(fs,o,cols,w):
    ims=[]; 
    for f in fs: im=Image.open(f).convert('RGB'); im=im.resize((w,im.height*w//im.width),Image.LANCZOS); ims.append(im)
    h=max(i.height for i in ims); W=Image.new('RGB',(cols*(w+6),((len(ims)+cols-1)//cols)*(h+6)),'#888')
    for i,im in enumerate(ims): W.paste(im,(i%cols*(w+6),i//cols*(h+6)))
    W.save(o,quality=88)
if __name__=='__main__':
    k,o,a,b=sys.argv[1:5]
    if k=='grid': grid(o,a,b,int(sys.argv[5]) if len(sys.argv)>5 else 300)
    if k=='stories': sheet([f'{OUT}/stories/story-{d}{s}.png' for d in days(a,b) for s in('-am','','-pm')],o,9,220)
    if k=='posts': sheet([f for d in days(a,b) for i in(1,2) for f in sorted(glob.glob(f'{OUT}/posts/{d}-{i}/*.jpg'))],o,8,250)
