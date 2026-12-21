#!/usr/bin/env python3
"""يولّد وثيقة الخطة والهوية من content.json: python3 plan_doc.py OUT.md"""
import json,sys,datetime,build
D=json.load(open(build.HERE+'/content.json'))['days']; c=lambda s:' '.join(str(s).replace('*','').replace('|','/').split())
def ttl(p): s=p['slides'][0]; return c(s.get('h') or s.get('w') or s.get('q') or s.get('b') or ' / '.join(s.get('m') or s.get('i') or []))
def st(s): return 'جمعة مباركة — '+s['src'] if s['t']=='fri' else c(s.get('h') or s.get('q') or s.get('b') or ' / '.join(s.get('m') or s.get('i') or []) or f"{s.get('a','')} / {s.get('b','')}")
AR=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
T=open(build.HERE+'/plan_head.md').read()
for m,n in((1,'يناير'),(2,'فبراير'),(3,'مارس')):
    T+=f'\n### {n} 2027\n\n| اليوم | بوست 1 (يمين) | ريل | بوست 2 (يسار) | ستوري صباح | ستوري ظهر | ستوري مساء |\n|---|---|---|---|---|---|---|\n'
    for d in D:
        dt=datetime.date.fromisoformat(d['date'])
        if dt.month!=m: continue
        ps,_,_,_=build.plan(d); f=lambda p:ttl(p)+(f" ({len(p['slides'])} شرائح)" if len(p['slides'])>1 else '')
        T+=f"| {AR[dt.weekday()]} {dt.day}{' ⏸' if d.get('hold') else ''} | {f(ps[0][0])} | {c(d['reel']['hook'])} | {f(ps[1][0])} | "+' | '.join(st(s) for s in d['stories'])+' |\n'
T+='\n⏸ = يُراجع مع الإعلان الرسمي قبل النشر.\n'
open(sys.argv[1],'w').write(T)
