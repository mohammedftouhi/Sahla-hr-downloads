"""محرك الرسم: Chrome بدون واجهة + قوالب templates.js"""
import os, glob, base64
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
class Page:
    def __enter__(s):
        s.pw=sync_playwright().start()
        s.b=s.pw.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files','--force-color-profile=srgb','--hide-scrollbars'])
        s.p=s.b.new_page(viewport={'width':1080,'height':1920}); s.p.goto('file://'+HERE+'/page.html')
        s.errs=[]; s.p.on('pageerror',lambda e:s.errs.append(str(e)))
        fs=[os.path.relpath(f,HERE) for f in glob.glob(HERE+'/assets/**/*.*',recursive=True) if f.endswith(('jpg','png','webp'))]
        s.p.evaluate("""async fs=>{window.K=[];for(const w of [300,400,500,700])await document.fonts.load(w+' 40px Dubai','سهلة 123');for(const f of fs){const i=new Image();i.src=f;await i.decode().catch(()=>0);K.push(i)}}""",fs)
        s.c=s.p.context.new_cdp_session(s.p); return s
    def __exit__(s,*a): s.b.close(); s.pw.stop()
    def draw(s,kind,spec,opt):
        s.p.evaluate("async([k,s,o])=>{G[k](s,o);await G.ready();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}",[kind,spec,opt])
        if s.errs: raise RuntimeError(s.errs)
    def zoom(s): return s.p.evaluate("[...document.querySelectorAll('.body')].map(b=>[+b.dataset.zoom,+b.dataset.over])")
    def shot(s,h,fmt='png',q=92):
        a={'format':fmt,'clip':{'x':0,'y':0,'width':1080,'height':h,'scale':1},'optimizeForSpeed':True}
        if fmt=='jpeg': a['quality']=q
        return base64.b64decode(s.c.send('Page.captureScreenshot',a)['data'])
