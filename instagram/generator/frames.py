#!/usr/bin/env python3
"""لوحة إطارات: آخر لحظة من كل مشهد لكل ريل. python3 frames.py OUT FROM TO"""
import sys,json,datetime; from PIL import Image
import build,reels; from engine import Page
o,a,b=sys.argv[1:4]; ds=[d for d in json.load(open(build.HERE+'/content.json'))['days'] if a<=d['date']<=b]; w=200; h=356; W=Image.new('RGB',(9*(w+4),len(ds)*(h+6)),'#777')
with Page() as P:
    for r,d in enumerate(ds):
        row,dt=build.meta(d); T=build.TONES[dt.month]; v=build.vid_tones(T,dt)
        info,ims=reels.render(P,build.reel_spec(d),dict(tones=v,row=row,first=T['reel']),None,'x',frames=lambda i:[c-.05 for c in i['cuts'][1:]]+[i['dur']-.1])
        print(d['date'],info['dur'],[z for z in P.zoom()])
        for c,im in enumerate(ims[:9]): W.paste(im.resize((w,h),3),(c*(w+4),r*(h+6)))
W.save(o,quality=85)
