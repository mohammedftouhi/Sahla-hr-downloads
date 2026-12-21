#!/usr/bin/env python3
"""فحص آلي: التغطية، المقاسات، الأحجام، مدة الريل، الكلمات الممنوعة، تكرار الأفكار، الدعوة الواحدة، الآيات"""
import json,os,re,sys,glob,subprocess,datetime,difflib
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); O=os.path.dirname(H); a,b=(sys.argv[1:3]+['2027-01-01','2027-03-31'])[:2] if len(sys.argv)>2 else ('2027-01-01','2027-03-31')
D=json.load(open(H+'/content.json'))['days']; A=json.load(open(H+'/assets/ayat.json')); bad=[]
BAN=['سحاب','الأسعار نهائية','بدون إنترنت','بدون انترنت','تطويرات','بريدة','القصيم','محمد','جسر','زين اتش','ميناتل','بيزات','ستي سنتر','سيتي سنتر','بيج ماسل','عناية الرجل','99','QR','كيو آر','1,999','1999','2,499','2499','4,200','6,500','1,299','699','588','تطبيق الجوال','حمّل التطبيق','لكل الموظفين','الصفراء','عميل قال','عملاؤنا','يرفع مباشرة','رفع مباشر','تصويت','ستيكر','دوام المرن','دوام مرن','1.53','التطبيق','تطبيق ','رقم الجوال','برقم جوال']
def walk(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k not in('t','sc','ph','bg','ref'): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
    elif isinstance(x,str): yield x
want=[str(datetime.date(2027,1,1)+datetime.timedelta(i)) for i in range(90)]
if [d['date'] for d in D]!=want: bad.append('تواريخ ناقصة')
heads=[]
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']; MN={'يناير':1,'فبراير':2,'مارس':3}
def tables(x):
    if isinstance(x,dict):
        if 'r' in x: yield x['r']
        for v in x.values(): yield from tables(v)
    elif isinstance(x,list):
        for v in x: yield from tables(v)
def N(t):
    m=re.fullmatch(r'([+\-×]?)\s*([\d,]+)(?:\s*(?:يوم|ساعة|دقيقة|أيام))?',t.strip()); return (m[1],float(m[2].replace(',',''))) if m else None
for d in D: # منطق: يوم الأسبوع مقابل التاريخ، وجمع الجداول
    for t in walk(d):
        for m in re.finditer(r'(%s)\s+(\d+)\s+(يناير|فبراير|مارس)'%'|'.join(WD),t):
            if WD[datetime.date(2027,MN[m[3]],int(m[2])).weekday()]!=m[1]: bad.append((d['date'],'يوم لا يطابق التاريخ',m[0]))
    for r in tables(d):
        v=[N(z.split('|')[1]) for z in r]
        if None in v or len(v)<3 or r[-1][0]!='=': continue
        A1=[q if o!='-' else -q for o,q in v[:-1]]; z=v[-1][1]; ok={sum(A1),A1[0]-A1[1],A1[1]-A1[0],A1[0]*A1[1]}
        if len(A1)==3: ok|={A1[1]*A1[2]}
        if z not in ok and z!=A1[0]: bad.append((d['date'],'جمع الجدول',r))
for d in D:
    for t in walk(d):
        for w in BAN:
            if w in t: bad.append((d['date'],'كلمة ممنوعة',w,t))
        if d['date']>'2027-01-10' and 'نهاية العام' in t: bad.append((d['date'],'عرض منتهي',t))
    for s in d['stories']:
        if s['t']=='fri':
            if s['q'] not in A[s['ref']]: bad.append((d['date'],'آية',s['q']))
    if datetime.date.fromisoformat(d['date']).weekday()==4 and d['stories'][0]['t']!='fri': bad.append((d['date'],'بدون جمعة مباركة'))
    for p in d['posts']+[dict(slides=[{'h':d['reel']['hook']}])]+[dict(slides=[s]) for s in d['stories'] if s['t']!='fri']:
        s=p['slides'][0]; h=s.get('h') or s.get('w') or s.get('q') or s.get('b') or ' '.join(s.get('m') or s.get('i') or ''); heads.append((d['date'],re.sub(r'[*\n]+',' ',h).strip()))
F=lambda x:datetime.date.fromisoformat(x)
for i in range(len(heads)):
    for j in range(i+1,len(heads)):
        if (F(heads[j][0])-F(heads[i][0])).days>30: break
        if len(heads[i][1])>9 and difflib.SequenceMatcher(None,heads[i][1],heads[j][1]).ratio()>.8: bad.append(('تشابه',heads[i],heads[j]))
n=dict(posts=0,slides=0,car=0,reels=0,stories=0,cap=0); dur=[]
for d in D:
    x=d['date']
    if not a<=x<=b: continue
    for i in(1,2):
        fs=sorted(glob.glob(f'{O}/posts/{x}-{i}/*.jpg')); n['posts']+=bool(fs); n['slides']+=len(fs); n['car']+=len(fs)>1
        exp=len(d['posts'])  
        for f in fs:
            if Image.open(f).size!=(1080,1350): bad.append((f,'مقاس'))
            if os.path.getsize(f)>400_000: bad.append((f,'حجم',os.path.getsize(f)))
        if not fs: bad.append((x,'بوست ناقص',i))
    if sorted(len(glob.glob(f'{O}/posts/{x}-{i}/*.jpg')) for i in(1,2))!=sorted(len(p['slides']) for p in d['posts']): bad.append((x,'عدد شرائح'))
    for s in('-am','','-pm'):
        f=f'{O}/stories/story-{x}{s}.png'
        if not os.path.exists(f): bad.append((f,'ناقص')); continue
        n['stories']+=1; im=Image.open(f)
        if im.size!=(1080,1920) or im.format!='PNG': bad.append((f,'مقاس'))
        if os.path.getsize(f)>400_000: bad.append((f,'حجم',os.path.getsize(f)))
    f=f'{O}/reels/reel-{x}.mp4'
    if not os.path.exists(f): bad.append((f,'ناقص'))
    else:
        n['reels']+=1; j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f])); v,u=[next(s for s in j['streams'] if s['codec_type']==k) for k in('video','audio')]; t=float(j['format']['duration']); dur.append(t)
        if (v['codec_name'],u['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])!=('h264','aac',1080,1920,'30/1','yuv420p') or not 10<=t<=25.05 or os.path.getsize(f)>3_700_000: bad.append((f,v['codec_name'],t,os.path.getsize(f)))
    if not os.path.exists(f[:-4]+'-cover.jpg') or Image.open(f[:-4]+'-cover.jpg').size!=(1080,1920): bad.append((x,'غلاف'))
    c=f'{O}/captions/{x}.json'
    if not os.path.exists(c): bad.append((x,'كابشن'))
    else:
        n['cap']+=1; C=json.load(open(c))
        for k,v in C.items():
            if isinstance(v,dict) and 'files' in v:
                for q in v['files']:
                    if not os.path.exists(os.path.dirname(O)+'/'+q): bad.append((c,q))
        for t in walk(C):
            for w in BAN:
                if w in t: bad.append((x,'كابشن ممنوع',w))
            if sum(k in t for k in('عروض نهاية العام —','جرّبه 14 يوم مجاناً —','احفظ المنشور','احفظ الفيديو','شاركها مع شخص','ردّ علينا'))>1: bad.append((x,'أكثر من دعوة',t))
print(n,'مدة الريلز',round(min(dur),1) if dur else '',round(max(dur),1) if dur else ''); print('مشاكل:',len(bad)); [print(' ',z) for z in bad[:60]]
