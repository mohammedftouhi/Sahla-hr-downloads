"""الكابشنات لكل منصة. دعوة وحدة لكل قطعة، و3 إلى 4 هاشتاقات."""
import json, os, datetime, zlib
OFFER_END='2027-01-10'
TAGS=dict(pay=['#رواتب_الموظفين','#مسير_الرواتب','#حماية_الأجور'],att=['#بصمة_الحضور','#برنامج_حضور_وانصراف','#شؤون_الموظفين'],leave=['#حساب_الإجازات','#الإجازة_السنوية','#نظام_العمل_السعودي'],eos=['#مكافأة_نهاية_الخدمة','#نظام_العمل_السعودي','#شؤون_الموظفين'],law=['#نظام_العمل_السعودي','#الموارد_البشرية','#مسؤول_موارد_بشرية'],own=['#برنامج_موارد_بشرية','#المنشآت_الصغيرة_والمتوسطة','#ريادة_الأعمال'],ops=['#شؤون_الموظفين','#إدارة_الموارد_البشرية','#ريادة_الأعمال'],plus=['#بصمة_الحضور','#برنامج_حضور_وانصراف','#موظفين_ميدانيين'],ram=['#رمضان','#السعودية'],eid=['#عيد_الفطر','#السعودية'],nat=['#السعودية','#الموارد_البشرية'])
BIG=['#السعودية','#رواد_الأعمال','#الموارد_البشرية','#الرياض']
def cta(kind,date,plat):
    link={'instagram':'الرابط في البايو','tiktok':'الرابط في البايو','snapchat':'hr.sahla-sa.com/lifetime','whatsapp':'hr.sahla-sa.com/lifetime'}[plat]
    if kind=='none': return ''
    if kind=='save': return {'instagram':'احفظ المنشور لوقت الحاجة 📌','tiktok':'احفظ الفيديو لوقت الحاجة 📌','snapchat':'صوّرها واحفظها 📌','whatsapp':'احفظها لوقت الحاجة 📌'}[plat]
    if kind=='share': return 'شاركها مع شخص يحتاجها 🤝'
    if kind=='reply': return 'ردّ علينا برسالة 💬'
    if date<=OFFER_END: return 'اسأل عن عروض نهاية العام — حتى 10 يناير 💬'
    return f'جرّبه 14 يوم مجاناً — {link}'
def tags(t,date,n):
    b=TAGS[t]; big=BIG[zlib.crc32((date+t).encode())%len(BIG)]; r=[x for x in b]; 
    if big not in r: r.append(big)
    if t not in('ram','eid','nat'): r=['#سهلة_HR']+r
    return ' '.join(r[:n])
def first(x): 
    for ch in '.؟':
        if ch in x[:-1]: return x[:x.index(ch)+1]
    return x
def head(p):
    s=p['slides'][0] if 'slides' in p else {'h':p['hook']}
    h=s.get('h') or s.get('w') or s.get('q') or s.get('b') or (s.get('m') or [''])[0].lstrip('>') 
    return ' '.join(h.replace('*','').split())
def pack(p,date):
    h=head(p); c=p['cap']; k,t=p['cta'],p['tag']; j=lambda *a:'\n\n'.join(x for x in a if x)
    return dict(instagram=j(h,c,cta(k,date,'instagram'),tags(t,date,4)),tiktok=j(f'{h} | {first(c)}' if first(c)!=h else h,cta(k,date,'tiktok'),tags(t,date,3)),snapchat=j(h,cta(k,date,'snapchat')),alt=h)
def write(ds,plan,OUT):
    os.makedirs(OUT+'/captions',exist_ok=True); import build
    for d in ds:
        ps,row,T,dt=plan(d); r={'date':d['date'],'publish_order':['post-1','reel','post-2'],'times_riyadh':{'story_am':'10:00' if dt.weekday()==4 else '11:00','story':'16:00','post_1':'20:30','reel':'21:00','post_2':'21:30','story_pm':'22:30'}}
        if d.get('hold'): r['hold']=d['hold']
        for i,(p,t) in enumerate(ps):
            r[f'post_{i+1}']=dict(files=[f"instagram/posts/{d['date']}-{i+1}/{k+1:02d}.jpg" for k in range(len(p['slides']))],type='carousel' if len(p['slides'])>1 else 'image',**pack(p,d['date']))
        r['reel']=dict(file=f"instagram/reels/reel-{d['date']}.mp4",cover=f"instagram/reels/reel-{d['date']}-cover.jpg",**pack(d['reel'],d['date']))
        for i,(s,suf,n) in enumerate(zip(d['stories'],('-am','','-pm'),('story_am','story','story_pm'))):
            c=build.story_cta(d,s,i); kind='reply' if c=='reply' else 'try' if c else 'none'
            h='جمعة مباركة 🤍' if s['t']=='fri' else head({'slides':[s]})
            r[n]=dict(file=f"instagram/stories/story-{d['date']}{suf}.png",instagram='',snapchat='',whatsapp='\n\n'.join(x for x in ('*'+h+'*' if s['t']!='fri' else h,cta(kind,d['date'],'whatsapp')) if x),alt=h+((' '+s['q']+' — '+s['src']) if s['t']=='fri' else ''))
        json.dump(r,open(f"{OUT}/captions/{d['date']}.json",'w'),ensure_ascii=False,indent=1)
