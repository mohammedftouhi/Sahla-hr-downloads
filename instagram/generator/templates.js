/* سهلة HR — نظام «خط الدوام»: كل القوالب هنا، والمحتوى في content.json */
const C=document.getElementById('c');
const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/\n/g,'<br>');
// *نص* = وزن خفيف داخل العنوان
const rich=s=>esc(s).replace(/\*(.+?)\*/gs,'<span class="l">$1</span>').replace(/[a-z][\w.-]+\.com[\/\w]*/g,'<bdi style="white-space:nowrap">$&</bdi>');
const tick=(c='var(--acc)',on='var(--on)')=>`<svg class="tick" viewBox="0 0 52 52"><rect width="52" height="52" rx="16" fill="${c}"/><path d="M14 27l8 8 16-18" fill="none" stroke="${on}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const cross=()=>`<svg class="tick" viewBox="0 0 52 52"><rect width="52" height="52" rx="16" fill="#F0444F"/><path d="M17 17l18 18M35 17L17 35" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>`;
function rng(seed){let h=2166136261;for(const ch of String(seed))h=Math.imul(h^ch.charCodeAt(0),16777619);return()=>{h=Math.imul(h^h>>>15,2246822507);h=Math.imul(h^h>>>13,3266489909);return((h^=h>>>16)>>>0)/4294967296}}
const darkTone=t=>['navy','night','plus'].includes(t);

/* ---------- عناصر بصرية ---------- */
// كشف حضور تجريدي: كل شريط موظف، يبدأ من وقت بصمته (المحور من اليمين)
function gantt(seed,w,h,n=5,late=true){const r=rng(seed),gh=h/n,bh=gh*.58;let o='';const L=Math.floor(r()*n);
 for(let i=0;i<n;i++){const s=(i===L&&late)?w*(.3+r()*.1):w*(.02+r()*.1),e=w*(.62+r()*.38),y=i*gh+(gh-bh)/2,x=w-e;
  o+=`<rect x="${x}" y="${y}" width="${e-s}" height="${bh}" rx="${bh/2}" fill="var(--bar)"/>`;
  const cx=w-s-bh/2; o+=`<circle cx="${cx}" cy="${y+bh/2}" r="${bh*.3}" fill="${i===L&&late?'#F0444F':'var(--acc)'}"/>`;}
 return`<svg class="abs" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${o}</svg>`}
// نجمة ثمانية متكررة
function lattice(w,h,k=180,col='var(--line)',sw=3){let o='';const st=(x,y,R)=>{let p='';for(let i=0;i<16;i++){const a=Math.PI/8*i-Math.PI/2,rr=i%2?R*.765:R;p+=(i?'L':'M')+(x+rr*Math.cos(a)).toFixed(1)+' '+(y+rr*Math.sin(a)).toFixed(1)}return p+'Z'};
 for(let y=0;y<=h+k;y+=k)for(let x=0;x<=w+k;x+=k){o+=`<path d="${st(x,y,k*.5)}"/>`;o+=`<path d="M${x+k/2} ${y+k*.27}L${x+k*.73} ${y+k/2}L${x+k/2} ${y+k*.73}L${x+k*.27} ${y+k/2}Z"/>`}
 return`<svg class="abs" style="left:0;top:0" width="${w}" height="${h}"><g fill="none" stroke="${col}" stroke-width="${sw}">${o}</g></svg>`}
function rosette(R,n=16,col='var(--acc)',sw=3){let o='';const P=(i,r)=>{const a=2*Math.PI*i/n-Math.PI/2;return(R+r*Math.cos(a)).toFixed(1)+' '+(R+r*Math.sin(a)).toFixed(1)};
 for(const[k,r,op]of[[Math.round(n*.31),1,1],[Math.round(n*.25),1,.55],[Math.round(n*.31),.52,.9]])for(let i=0;i<n;i++)o+=`<path d="M${P(i,R*r)}L${P(i+k,R*r)}" opacity="${op}"/>`;
 return`<svg width="${2*R}" height="${2*R}" style="overflow:visible;display:block"><g fill="none" stroke="${col}" stroke-width="${sw}">${o}<circle cx="${R}" cy="${R}" r="${R}"/><circle cx="${R}" cy="${R}" r="${R*1.05}" opacity=".5"/></g></svg>`}
// مثلثات البناء النجدي
function najd(w,rows,s=54,col='var(--bar)'){let o='';for(let r=0;r<rows;r++)for(let x=(r%2)*s/2-s;x<w+s;x+=s)o+=`<path d="M${x} ${r*s*1.25+s}L${x+s/2} ${r*s*1.25}L${x+s} ${r*s*1.25+s}Z"/>`;return`<svg class="abs" style="left:0;top:0" width="${w}" height="${rows*s*1.25}"><g fill="${col}">${o}</g></svg>`}
function crescent(R,col='var(--acc)'){return`<svg width="${2*R}" height="${2*R}" viewBox="0 0 200 200"><path d="M130 14a88 88 0 1 0 56 130 72 72 0 1 1-56-130z" fill="${col}"/></svg>`}
function arch(w,h,col='var(--card)',st='var(--line)',sw=4){return`<svg class="abs" style="left:0;top:0" width="${w}" height="${h}"><path d="M${sw} ${h}V${h*.38}C${sw} ${h*.2} ${w*.28} ${h*.13} ${w/2} ${sw}C${w*.72} ${h*.13} ${w-sw} ${h*.2} ${w-sw} ${h*.38}V${h}Z" fill="${col}" stroke="${st}" stroke-width="${sw}"/></svg>`}
function fingerprint(R,col='var(--acc)'){let o='';for(let i=0;i<7;i++){const r=14+i*13;o+=`<path d="M${100-r} ${112+i*3}V100a${r} ${r} 0 0 1 ${2*r} 0v${18+i*4}" />`}return`<svg width="${2*R}" height="${2*R}" viewBox="0 0 200 200"><g fill="none" stroke="${col}" stroke-width="7" stroke-linecap="round">${o}</g></svg>`}
function clock(R,hh=8,mm=7){const a=(hh%12+mm/60)*30-90,b=mm*6-90,P=(d,l)=>[100+l*Math.cos(d*Math.PI/180),100+l*Math.sin(d*Math.PI/180)];let t='';for(let i=0;i<12;i++){const[p,q]=P(i*30,84),[x,y]=P(i*30,i%3?76:68);t+=`<path d="M${p} ${q}L${x} ${y}"/>`}
 const A=P(a,44),B=P(b,66);return`<svg width="${2*R}" height="${2*R}" viewBox="0 0 200 200"><circle cx="100" cy="100" r="97" fill="var(--card)" stroke="var(--line)" stroke-width="5"/><g stroke="var(--mute)" stroke-width="4" stroke-linecap="round">${t}</g><g stroke-linecap="round"><path d="M100 100L${A}" stroke="var(--ink)" stroke-width="10"/><path d="M100 100L${B}" stroke="var(--acc)" stroke-width="7"/></g><circle cx="100" cy="100" r="7" fill="var(--acc)"/></svg>`}

/* ---------- خط الدوام ---------- */
// span: [بداية,نهاية] بنسبة الخلية من اليمين، أو null ليوم راحة
function shift(y,o){const{x0,x1,step,span,label,on}=o,w=x1-x0;let t='';
 for(let i=0;i<=12;i++){const x=x1-i*step;t+=`<rect x="${x-1.5}" y="${y+14}" width="3" height="${i%3?12:24}" fill="${on}" opacity=".45"/>`}
 let b=`<rect x="0" y="${y-2}" width="1080" height="4" fill="${on}" opacity=".28"/>`;
 if(span){const a=span[0]==null?1080:x1-span[0]*w,z=span[1]==null?0:x1-span[1]*w;b+=`<rect x="${z}" y="${y-7}" width="${a-z}" height="14" fill="var(--acc)"/>`;
  if(span[0]!=null)b+=`<circle cx="${a}" cy="${y}" r="20" fill="var(--acc)"/><circle cx="${a}" cy="${y}" r="8" fill="var(--bg)"/>`;
  if(span[1]!=null)b+=`<circle cx="${z}" cy="${y}" r="20" fill="var(--bg)" stroke="var(--acc)" stroke-width="9"/>`;
 }
 return`<svg class="abs" style="left:0;top:0" width="1080" height="${y+60}"><g>${t}${b}</g></svg>`}
function rowSpan(row,pos){ // pos 1=يمين 2=يسار r=ريل
 if(row.rest)return null; const S=row.ram?[.75,1/4]:[.5,.75];
 return pos==1?[S[0],null]:pos==2?[null,S[1]]:[null,null]}
const LOGO=t=>`assets/${darkTone(t)?'logo-dark':'logo-light'}.png`;
function logo(t,x,y,w){ // على السماوي: الشعار الأصلي داخل لوحة كحلية (بدون تعديل عليه)
 if(t==='cyan')return`<div class="abs" style="right:${x-22}px;top:${y-16}px;background:#0A1C38;border-radius:20px;padding:16px 22px"><img src="assets/logo-dark.png" style="display:block;width:${w-20}px"></div>`;
 return`<img class="logo" src="${LOGO(t)}" style="right:${x}px;top:${y}px;width:${w}px">`}

/* ---------- كتل المحتوى (تُستخدم في البوست والستوري والريل) ---------- */
const H=(t,sz,max,st='')=>`<div class="h fit" data-max="${max}" style="font-size:${sz}px;${st}">${rich(t)}</div>`;
const P=(t,sz=44,st='')=>t?`<div class="p" style="font-size:${sz}px;${st}">${esc(t)}</div>`:'';
const CROPS={dashboard:[574,68,1110,560],attendance:[944,250,740,600],balances:[844,130,840,620],loans:[884,60,800,460],discipline:[864,60,820,640],rules:[864,460,820,320,'discipline'],tasks:[744,60,940,560],letters:[205,150,840,560],payroll_run:[884,70,800,640],recruitment:[744,60,940,520],assets:[864,60,820,600],schedules:[724,60,960,520],company_bills:[844,60,840,380],leaves:[804,60,880,620],documents:[844,60,840,480],company_docs:[844,60,840,420],expenses:[844,60,840,460],permissions:[844,60,840,460],training:[844,60,840,600],appraisals:[844,60,840,600],lifecycle:[844,60,840,620],circulars:[844,60,840,420],adjustments:[844,60,840,620],reports:[704,60,980,600],employees:[844,60,840,620],employee:[744,60,940,480],audit:[844,60,840,440],set_leave:[760,60,780,600],loan_consent:[620,260,680,520]};
const ZW={dashboard:760,letters:840,recruitment:820,schedules:960,tasks:900,set_leave:780,loan_consent:680,reports:800,employee:820,balances:760,company_bills:760,payroll_run:700};
function win(name,W,Hh,extra=''){const c0=CROPS[name],mw=ZW[name]||620,c=c0[2]>mw?[c0[0]+c0[2]-mw,c0[1],mw]:c0,src=c0[4]||name,k=W/c[2];return`<div class="win" style="width:${W}px;height:${Hh}px;${extra}"><div class="bar"><s></s><s></s><s></s></div><div class="im" style="height:${Hh-58}px"><img data-pan src="assets/sc/${src}.webp" style="position:absolute;left:${-c[0]*k}px;top:${-c[1]*k}px;transform-origin:0 0;width:${1920*k}px"></div></div>`}
const PH={payslip:'m-slip',bal:'m-bal',leave:'m-leave',dash:'dashboard-m',att:'attendance-m',pay:'payroll-run-m'};
const phone=(n,W,st='')=>`<div class="phone" style="width:${W}px;${st}"><img src="assets/sc/${PH[n]}.webp"></div>`;
const wa=(name,ms)=>`<div class="wa"><div class="top"><div class="av"><svg width="36" height="36" viewBox="0 0 24 24" fill="var(--on)"><path d="M12 12a5 5 0 1 0 0-10 5 5 0 0 0 0 10zm0 2c-5 0-9 2.6-9 6v2h18v-2c0-3.4-4-6-9-6z"/></svg></div>${esc(name||'شؤون الموظفين')}</div>${ms.map((m,i)=>`<div dir="auto" data-b="${i}" class="m ${m[0]=='>'?'r':'s'}">${esc(m.replace(/^>/,''))}</div>`).join('')}<div style="height:32px"></div></div>`;
const list=(it,sz=46,ok=true)=>`<div>${it.map((x,i)=>{const[a,b]=x.split('|');return`<div class="li" data-b="${i}">${ok===null?'':ok?tick():cross()}<div><b style="font-size:${sz}px">${esc(a)}</b>${b?`<i style="font-size:${sz-10}px">${esc(b)}</i>`:''}</div></div>`}).join('')}</div>`;
const steps=(it,sz=48,n0=0)=>`<div style="position:relative;padding-inline-start:110px"><div class="abs" style="right:35px;top:40px;bottom:60px;width:6px;background:var(--line)"></div>${it.map((x,i)=>{const[a,b]=x.split('|');return`<div data-b="${i}" style="position:relative;padding:20px 0 26px"><div class="abs" style="right:-110px;top:18px;width:76px;height:76px;border-radius:50%;background:var(--acc);color:var(--on);display:grid;place-items:center;font-weight:700;font-size:44px">${n0+i+1}</div><b style="font-size:${sz}px;font-weight:500;line-height:1.3;display:block">${esc(a)}</b>${b?`<span style="font-size:${sz-10}px;color:var(--mute);line-height:1.4;display:block">${esc(b)}</span>`:''}</div>`}).join('')}</div>`;
const rowsT=(rs,sz=44)=>`<div>${rs.map((r,i)=>{const[a,b]=r.split('|'),tot=a[0]=='=';return`<div class="row" data-b="${i}" style="font-size:${tot?sz+10:sz}px;${tot?'border:0;padding-top:30px;font-weight:700':''}"><span style="${tot?'':'color:var(--mute)'}">${esc(a.replace(/^=/,''))}</span><span style="font-weight:${tot?700:500};white-space:nowrap;${tot?'color:var(--acc)':''}">${esc(b)}</span></div>`}).join('')}</div>`;
const bubs=(ms,sz=50)=>`<div style="display:flex;flex-direction:column;gap:24px">${ms.map((m,i)=>`<div data-b="${i}" class="bub ${m[0]=='>'?'b':'a'}" style="font-size:${sz}px">${esc(m.replace(/^>/,''))}</div>`).join('')}</div>`;
function cal(m,on,W){const d0=new Date(Date.UTC(2027,m-1,1)).getUTCDay(),n=[31,28,31][m-1];const nm=['ح','ن','ث','ر','خ','ج','س'];let o=nm.map(x=>`<div class="hd">${x}</div>`).join('');for(let i=0;i<d0;i++)o+='<div class="o"></div>';for(let d=1;d<=n;d++){const f=(d0+d-1)%7==5;o+=`<div class="${on.includes(d)?'on':f?'f':''}">${d}</div>`}return`<div class="cal" style="width:${W}px">${o}</div>`}
function dayline(ev,sz=44){return`<div style="position:relative;padding-inline-start:220px">${`<div class="abs" style="right:178px;top:34px;bottom:44px;width:12px;border-radius:9px;background:var(--acc)"></div>`}${ev.map((x,i)=>{const[t,a]=x.split('|');return`<div data-b="${i}" style="position:relative;padding:20px 0;min-height:92px"><span class="abs" dir="ltr" style="right:-220px;width:150px;text-align:left;font-size:${sz}px;font-weight:700">${t}</span><span class="abs" style="right:-53px;top:34px;width:34px;height:34px;border-radius:50%;background:var(--bg);border:8px solid var(--acc)"></span><span style="font-size:${sz}px;font-weight:400;line-height:1.35;display:block">${esc(a)}</span></div>`}).join('')}</div>`}

/* ---------- قوالب البوست/الستوري: ترجع HTML داخل منطقة W×Hh ---------- */
const T={
 hook:(s,W,h)=>`<div style="height:${h*.36}px;position:relative;flex:none">${gantt(s.h,W,h*.34,5,!s.calm)}</div><div class="grow"></div>${H(s.h,132,h*.42)}${P(s.p,46,'margin-top:26px')}`,
 big:(s,W,h)=>`<div class="grow"></div>${H(s.h,168,h*.62)}<div style="height:36px"></div>${P(s.p,50)}<div class="grow"></div>`,
 screen:(s,W,h)=>`${H(s.h,88,h*.27)}${P(s.p,42,'margin-top:16px')}<div style="height:40px;flex:none"></div><div class="grow" data-win="${s.sc}"></div>`,
 phone:(s,W,h)=>`<div class="abs" style="left:0;top:30px;height:${h-30}px;overflow:hidden;border-radius:64px 64px 0 0">${phone(s.ph,W*.44)}</div><div style="width:${W*.5}px;display:flex;flex-direction:column;height:100%;justify-content:center">${H(s.h,84,h*.6)}${P(s.p,42,'margin-top:26px')}</div>`,
 chat:(s,W,h)=>`${H(s.h,84,h*.27)}${P(s.p,42,'margin-top:14px')}<div class="grow"></div>${wa(s.who,s.m)}<div class="grow"></div>`,
 list:(s,W,h)=>`${H(s.h,88,h*.28)}<div class="grow"></div>${list(s.i,s.i.length>4?42:46,s.x?false:true)}<div class="grow"></div>`,
 strike:(s,W,h)=>`<div class="grow"></div>${s.i.map((x,i)=>`<div data-b="${i}" class="h" style="font-weight:500;font-size:80px;line-height:1.5"><span class="strk">${esc(x)}</span></div>`).join('')}<div style="height:44px"></div>${H(s.h,118,h*.42)}${P(s.p,44,'margin-top:22px')}<div class="grow"></div>`,
 num:(s,W,h)=>`${H(s.h,72,h*.24)}<div class="grow"></div><div data-num style="display:flex;align-items:baseline;gap:34px;line-height:.86"><span class="nfit" style="font-size:${String(s.n).length>3?300:String(s.n).length>2?360:430}px;font-weight:700;color:var(--acc);font-family:Sahla Speed;font-weight:900" dir="ltr">${esc(s.n)}</span><span style="font-size:76px;font-weight:300;line-height:1.1">${esc(s.u)}</span></div><div class="grow"></div>${P(s.p,46)}${s.src?`<div class="src" style="margin-top:20px">${esc(s.src)}</div>`:''}`,
 vs:(s,W,h)=>`${s.h?H(s.h,78,h*.2):''}<div style="height:34px;flex:none"></div><div class="grow" style="display:flex;flex-direction:column;gap:22px"><div data-b="0" style="flex:1;border-radius:32px;border:4px solid var(--line);padding:34px 42px;display:flex;flex-direction:column;justify-content:center"><div style="display:flex;gap:22px;align-items:center;font-size:38px;font-weight:700;color:var(--no)">${cross()}${esc(s.la||'قبل')}</div><div class="fit" data-max="${h*.21}" style="font-size:52px;line-height:1.34;margin-top:14px;color:var(--mute)">${esc(s.a)}</div></div><div data-b="1" style="flex:1;border-radius:32px;background:var(--acc);color:var(--on);padding:34px 42px;display:flex;flex-direction:column;justify-content:center"><div style="display:flex;gap:22px;align-items:center;font-size:38px;font-weight:700">${tick('var(--on)','var(--acc)')}${esc(s.lb||'بعد')}</div><div class="fit" data-max="${h*.21}" style="font-size:52px;font-weight:500;line-height:1.34;margin-top:14px">${esc(s.b)}</div></div></div>`,
 steps:(s,W,h)=>`${H(s.h,86,h*.27)}<div class="grow"></div>${steps(s.i,s.i.length>3?44:48,s.n0||0)}<div class="grow"></div>`,
 qa:(s,W,h)=>`<div class="card" data-b="0" style="padding:44px 46px;border-start-start-radius:6px">${H(s.q,74,h*.34)}</div><div class="grow"></div><div data-b="1"><div class="h" style="font-size:112px;color:var(--acc)">${esc(s.a)}</div>${P(s.p,48,'margin-top:14px;color:var(--ink)')}</div><div class="grow"></div>`,
 cal:(s,W,h)=>`${H(s.h,80,h*.23)}${P(s.p,40,'margin-top:12px')}<div class="grow"></div>${cal(s.mo,s.on,W)}<div class="grow" style="max-height:20px"></div>`,
 slip:(s,W,h)=>`${H(s.h,84,h*.26)}<div class="grow"></div><div class="card" style="padding:26px 46px 30px">${rowsT(s.r,s.r.length>5?38:43)}</div><div class="grow"></div>${P(s.p,38)}${s.src?`<div class="src" style="margin-top:8px">${esc(s.src)}</div>`:''}`,
 term:(s,W,h)=>`<div class="grow" style="max-height:60px"></div><div class="h fit" data-max="${h*.36}" style="font-size:150px">${esc(s.w)}</div><div style="height:10px;width:190px;background:var(--acc);margin:34px 0"></div>${P(s.d,54,'color:var(--ink);font-weight:500')}<div class="grow"></div>${s.e?`<div class="card" style="padding:32px 38px"><div class="p" style="font-size:42px">${esc(s.e)}</div></div>`:''}`,
 talk:(s,W,h)=>`${s.h?H(s.h,78,h*.22):''}<div class="grow"></div>${bubs(s.m,s.m.length>4?44:50)}<div class="grow"></div>${P(s.p,44)}`,
 day:(s,W,h)=>`${H(s.h,84,h*.25)}<div class="grow"></div>${dayline(s.i,s.i.length>5?39:43)}<div class="grow"></div>`,
 icon:(s,W,h)=>`<div style="flex:none;height:${h*.5}px;display:flex;align-items:center;justify-content:flex-start">${s.ic=='clock'?clock(h*.25,s.hh??8,s.mm??7):s.ic=='moon'?crescent(h*.22):s.ic=='star'?rosette(h*.24):fingerprint(h*.25)}</div><div class="grow"></div>${H(s.h,112,h*.38)}${P(s.p,46,'margin-top:24px')}`,
 plus:(s,W,h)=>`<img src="assets/plus-lockup-dark.png" style="width:430px;display:block;margin-right:-14px"><div class="grow"></div>${H(s.h,88,h*.27)}<div style="height:26px"></div>${s.i?list(s.i,42):''}${P(s.p,44,'margin-top:24px')}<div class="grow"></div>`,
 occ:(s,W,h)=>`<div class="grow"></div>${H(s.h,150,h*.5)}${P(s.p,50,'margin-top:30px')}`,
 choose:(s,W,h)=>`${H(s.h,88,h*.32)}<div class="grow"></div><div style="display:flex;flex-direction:column;gap:26px">${s.i.map((x,i)=>`<div class="opt" data-b="${i}"><span>${['أ','ب','ج','د'][i]}</span>${esc(x)}</div>`).join('')}</div><div class="grow"></div>`,
 ask:(s,W,h)=>`<div class="grow"></div>${H(s.h,124,h*.55)}${P(s.p,48,'margin-top:28px')}<div class="grow"></div>`,
 truth:(s,W,h)=>`<div class="grow"></div><div style="font-size:44px;font-weight:700;color:var(--no);display:flex;gap:20px;align-items:center">${cross()}الشائع</div><div class="h fit" data-max="${h*.26}" style="font-size:78px;font-weight:300;margin-top:12px">${esc(s.a)}</div><div style="height:4px;background:var(--line);margin:46px 0"></div><div style="font-size:44px;font-weight:700;color:var(--acc);display:flex;gap:20px;align-items:center">${tick()}الصحيح</div><div class="h fit" data-max="${h*.32}" style="font-size:84px;margin-top:12px">${esc(s.b)}</div>${s.src?`<div class="src" style="margin-top:22px">${esc(s.src)}</div>`:''}<div class="grow"></div>`,
 card:(s,W,h)=>`${H(s.h,80,h*.2)}<div class="grow"></div><div class="card" style="padding:50px 50px 56px;border-start-start-radius:6px"><div style="font-size:58px;line-height:1.6;font-weight:500">${esc(s.x)}</div></div><div class="grow"></div>`,
 photo:(s,W,h)=>`<div class="grow"></div>${H(s.h,s.sm||112,h*.55)}${P(s.p,46,'margin-top:22px;color:#DCE8F5')}`,
};
let BL=false; // تنعيم خفيف لصور الستوري حتى يصغر ملف PNG
const PF={clipboard:'22% 50%',tablet:'22% 50%',writing:'62% 50%',notebook:'70% 50%',office_thobe:'48% 50%',white_desk:'20% 50%',charts:'62% 50%',kingdom:'62% 50%',riyadh_night:'45% 50%',calc_dark:'65% 50%',finger:'50% 50%',site:'60% 40%',site2:'50% 92%',helmet:'50% 72%',sunset:'50% 92%',dome:'50% 22%',faisaliah:'50% 35%'};
function photoBg(name,Hh,f){const bl=BL?(name=='riyadh_night'?'blur(3px) ':'blur(1.3px) '):'';f=f||PF[name]||'50% 50%';return`<div class="abs" data-photo style="inset:0;background:url(assets/ph/${name}.jpg) ${f}/cover;filter:${bl}saturate(.5) contrast(1.04)"></div><div class="abs" style="inset:0;background:#0B3C78;mix-blend-mode:color;opacity:.75"></div><div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(5,16,36,.74) 0%,rgba(5,16,36,.52) 15%,rgba(5,16,36,.2) 32%,rgba(5,16,36,.86) 64%,rgba(5,16,36,.97) 100%)"></div>`}
function occBg(k,Hh){if(k=='najd')return`<div class="abs" style="left:0;top:0;opacity:.95">${najd(1080,6,90)}</div>`;if(k=='moon')return`${lattice(1080,Hh*.62,216,'var(--bar)')}<div class="abs" style="left:90px;top:110px">${crescent(170)}</div>`;if(k=='line')return`<div class="abs" style="left:84px;top:84px;width:912px;height:480px">${gantt('11 مارس',912,480,6,false)}</div>`;if(k=='star')return`<div class="abs" style="left:-130px;top:-130px;opacity:.9">${rosette(330,16,'var(--acc)',4)}</div>`;if(k=='arc')return`<svg class="abs" style="left:0;top:0" width="1080" height="620">${[1,2,3,4,5,6,7,8].map(i=>`<circle cx="0" cy="0" r="${i*66}" fill="none" stroke="${i==5?'var(--acc)':'var(--bar)'}" stroke-width="30"/>`).join('')}</svg>`;return lattice(1080,Hh*.46,180,'var(--line)')}

/* ---------- رسم قطعة ---------- */
function fitAll(){for(const e of C.querySelectorAll('.fit')){let f=parseFloat(getComputedStyle(e).fontSize);const m=+e.dataset.max;const over=()=>e.scrollHeight>m+4||e.scrollWidth>e.clientWidth+4;while(over()&&f>40){f-=2;e.style.fontSize=f+'px'}}
 for(const e of C.querySelectorAll('.nfit')){let f=parseFloat(getComputedStyle(e).fontSize);const p=e.parentElement;while(p.scrollWidth>p.clientWidth+2&&f>120){f-=8;e.style.fontSize=f+'px'}}
 for(const e of C.querySelectorAll('[data-win]')){const W=e.clientWidth,h=e.clientHeight;e.innerHTML=win(e.dataset.win,W,h)}
 // موازنة: يصغّر إذا فاض، ويكبّر إذا بقي فراغ كبير
 for(const b of C.querySelectorAll('.body')){const ks=[...b.children].filter(k=>!k.classList.contains('grow')&&!k.classList.contains('abs')),setz=z=>ks.forEach(k=>k.style.zoom=z);
  const over=()=>{const B=b.getBoundingClientRect();return[...b.children].some(k=>!k.classList.contains('abs')&&!k.classList.contains('grow')&&(k.getBoundingClientRect().bottom>B.bottom+4||k.scrollWidth>k.clientWidth+6||k.getBoundingClientRect().left<B.left-3))||b.scrollWidth>b.clientWidth+3};b._over=over;
  let z=1;if(over())while(over()&&z>.6){z-=.03;setz(z)}
  else if(!C.querySelector('[data-win]')&&!b.dataset.fix){const free=()=>{const g=[...b.children].filter(k=>k.classList.contains('grow'));return g.reduce((a,k)=>a+k.clientHeight,0)/b.clientHeight};
   const zm=b.dataset.zm?+b.dataset.zm:1.36;while(z<zm&&free()>.2){setz(z+.03);if(over()){setz(z);break}z+=.03}}
  b.dataset.zoom=z.toFixed(2);b.dataset.over=over()?1:0}}
/* ---------- رسم قطعة ---------- */
const tone=t=>{C.className=t};
const ZM={photo:1.08,occ:1.15,big:1.12,ask:1.18,hook:1.05};
const post=(s,o)=>{const Hh=1350;C.style.height=Hh+'px';const t=s.ph&&s.t=='photo'?'navy':o.tone;tone(t);let bg='';if(s.t=='photo')bg=photoBg(s.ph,Hh,s.f);if(s.t=='occ')bg=occBg(s.bg,Hh);
 const on=darkTone(t)?'#fff':'#0A1C38';
 C.innerHTML=`${bg}<div class="body" data-zm="${ZM[s.t]||1.36}" style="left:84px;right:84px;top:84px;height:1030px">${T[s.t](s,912,1030)}</div>${shift(1174,{x0:33.75,x1:1046.25,step:84.375,span:o.span===undefined?rowSpan(o.row,o.pos):o.span,on})}${logo(t,84,1222,150)}<div class="foot" style="left:84px;top:1236px;font-size:33px" dir="${o.foot&&/[؀-ۿ]/.test(o.foot)?'rtl':'ltr'}">${esc(o.foot||'@sahla.hr')}</div>`;fitAll()};
const cover=(s,o)=>{const Hh=1920;C.style.height=Hh+'px';const t=o.tone;tone(t);const on=darkTone(t)?'#fff':'#0A1C38',y0=240;
 const AW=912,AH=520,A=s.art||{};const box=x=>`<div class="abs" style="left:84px;top:${y0+76}px;width:${AW}px;height:${AH}px;overflow:hidden">${x}</div>`;let art;
 if(A.t=='screen')art=`<div class="abs" style="left:84px;top:${y0+76}px">${win(A.sc,AW,AH,'border-radius:26px;box-shadow:none;border:3px solid var(--line)')}</div>`;
 else if(A.t=='talk')art=box(`<div style="padding-top:10px">${bubs(A.m.slice(0,3),56)}</div>`);
 else if(A.t=='pic')art=`<div class="abs" style="left:0;top:${y0}px;width:1080px;height:${AH+110}px;overflow:hidden">${photoBg(A.ph,AH)}<div class="abs" style="inset:0;background:linear-gradient(180deg,transparent 45%,var(--bg) 99%)"></div></div>`;
 else if(A.t=='clock')art=box(`<div style="position:absolute;right:0;top:0">${clock(255,A.hh,A.mm)}</div>`);
 else if(A.t=='finger')art=box(`<div style="position:absolute;right:0;top:0">${fingerprint(250)}</div>`);
 else if(A.t=='wa')art=box(wa(A.who,A.m.slice(0,3)));
 else if(A.t=='strike')art=box(`<div style="padding-top:14px">${A.i.slice(0,3).map(x=>`<div class="h" style="font-weight:500;font-size:84px;line-height:1.62"><span class="strk">${esc(x)}</span></div>`).join('')}</div>`);
 else if(A.t=='list'||A.t=='steps')art=box(A.t=='list'?list(A.i.slice(0,4),52,!A.x):steps(A.i.slice(0,3),54));
 else if(A.t=='calc')art=box(`<div class="card" style="padding:24px 46px 26px">${rowsT(A.r.slice(-3),50)}</div>`);
 else if(A.t=='day')art=box(dayline(A.i.slice(0,4),50));
 else if(o.month==2)art=`<div class="abs" style="left:0;top:${y0}px">${lattice(1080,600,216,'var(--bar)')}</div><div class="abs" style="left:96px;top:${y0+96}px">${crescent(170,'var(--acc)')}</div>`;
 else art=box(gantt(s.h,AW,AH,6,true));
 C.innerHTML=`${art}<div class="body" style="left:84px;right:84px;top:${y0+630}px;height:560px"><div class="grow"></div>${H(s.h,170,520)}</div>${shift(1492,{x0:0,x1:1080,step:90,span:o.row.rest?null:[null,null],on})}${logo(t,84,1546,160)}<div class="foot" style="left:84px;top:1566px;font-size:38px;display:flex;align-items:center;gap:16px" dir="ltr"><svg width="30" height="34" viewBox="0 0 30 34"><path d="M2 2l26 15L2 32z" fill="var(--ink)"/></svg>${o.dur||''}</div>`;fitAll()};
const REPLY='<svg width="46" height="40" viewBox="0 0 46 40" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4L4 16l12 12"/><path d="M4 16h24a14 14 0 0 1 14 14v6"/></svg>';
const story=(s,o)=>{const Hh=1920;C.style.height=Hh+'px';const t=s.t=='photo'?'navy':o.tone;tone(t);if(s.t=='fri'){BL=true;const r=friday(s,o);BL=false;return r}
 let bg='';BL=true;if(s.t=='photo')bg=photoBg(s.ph,Hh,s.f);BL=false;if(s.t=='occ')bg=occBg(s.bg,Hh);const on=darkTone(t)?'#fff':'#0A1C38';
 const cta=s.cta?`<div class="abs" style="right:84px;bottom:${1920-1412}px">${s.cta=='reply'?`<div class="reply">${REPLY}ردّ علينا برسالة</div>`:`<div style="font-size:42px;font-weight:500;line-height:1.3">${esc(s.cta)}</div>`}</div>`:'';
 const h=s.cta?(s.cta=='reply'?870:850):985;const seg={am:[.12,.42],mid:[.36,.68],pm:[.6,.92]}[o.slot];
 C.innerHTML=`${bg}${logo(t,84,264,190)}<div class="body" data-zm="${ZM[s.t]||1.36}" style="left:84px;right:84px;top:400px;height:${h}px">${T[s.t](s,912,h)}</div>${cta}${shift(1450,{x0:33.75,x1:1046.25,step:84.375,span:o.row.rest?null:seg,on})}`;fitAll()};
/* جمعة مباركة: 13 تركيبة مختلفة */
const friday=(s,o)=>{const v=s.v,W=1080,Hh=1920;const TN=['navy','fog','night','sky','navy','night','fog','navy','night','white','navy','sky','night'][v%13];tone(TN);let bg='',box='top:760px;height:560px;left:110px;right:110px',tt='top:520px',col='var(--ink)';
 const L=v%13;
 if(L==0)bg=`<div class="abs" style="left:120px;top:400px;width:840px;height:1060px">${arch(840,1060)}</div>`;
 if(L==1)bg=`<div class="abs" style="left:540px;top:120px;transform:translateX(-50%);opacity:.8">${rosette(520,16,'var(--line)',4)}</div>`;
 if(L==2)bg=`${photoBg('minaret_blue',Hh,'50% 60%')}`;
 if(L==3)bg=`${lattice(W,Hh,216,'var(--line)',3)}<div class="abs" style="left:90px;right:90px;top:430px;height:1010px;background:var(--card);border-radius:460px 460px 36px 36px"></div>`;
 if(L==4)bg=`<div class="abs" style="left:-250px;top:-230px">${rosette(470,20,'var(--acc)',3)}</div>`;
 if(L==5)bg=`${lattice(W,430,144,'var(--bar)',3)}<div class="abs" style="left:0;bottom:0;width:1080px;height:440px;overflow:hidden">${lattice(W,440,144,'var(--bar)',3)}</div><div class="abs" style="left:440px;top:400px">${crescent(100)}</div>`;
 if(L==6)bg=`<div class="abs" style="left:60px;right:60px;top:380px;height:1100px;border:5px solid var(--acc);border-radius:40px"></div><div class="abs" style="left:84px;right:84px;top:404px;height:1052px;border:2px solid var(--line);border-radius:24px"></div>`;
 if(L==7)bg=photoBg('dome',Hh,'50% 40%');
 if(L==8)bg=`${[0,1,2].map(i=>`<div class="abs" style="left:${90+i*50}px;top:${360+i*60}px;width:${900-i*100}px;height:${1130-i*80}px">${arch(900-i*100,1130-i*80,i==2?'var(--card)':'none')}</div>`).join('')}`;
 if(L==9)bg=`<div class="abs" style="left:540px;bottom:-760px;transform:translateX(-50%)">${rosette(690,20,'var(--acc)',3)}</div>`;
 if(L==10)bg=photoBg('mosque_moon',Hh,'50% 50%');
 if(L==11)bg=`<div class="abs" style="left:0;top:0;width:1080px;height:360px;overflow:hidden">${lattice(W,360,180,'var(--acc)',3)}</div><div class="abs" style="left:0;bottom:0;width:1080px;height:380px;overflow:hidden">${lattice(W,380,180,'var(--acc)',3)}</div>`;
 if(L==12)bg=`<div class="abs" style="left:240px;top:380px">${rosette(290,16,'var(--acc)',3)}</div>`;
 const ph=[2,7,10].includes(L),up=L==12||L==5;
 const lg=(L==11||L==3)?`<div class="abs" style="left:50%;transform:translateX(-50%);top:${L==11?400:262}px;${L==3?'background:var(--bg);padding:14px 26px;border-radius:20px':''}"><img src="${LOGO(TN)}" style="width:180px;display:block"></div>`:`<img class="abs" src="${LOGO(TN)}" style="left:50%;transform:translateX(-50%);top:262px;width:180px">`;
 const y=L==12?1010:L==5?640:L==11?560:ph?760:L==8?640:L==0?590:560;
 C.style.height=Hh+'px';
 C.innerHTML=`${bg}${lg}<div class="body" style="left:150px;right:150px;top:${y}px;height:${1480-y-(L==6?50:0)}px;justify-content:center;align-items:center;text-align:center"><div class="h" style="font-size:${L==4||L==9?150:118}px">جمعة مباركة</div><div style="height:46px"></div><div class="ayah fit" data-max="${L==12?300:480}" style="font-size:${s.q?58:64}px">${s.q?'﴿ '+esc(s.q)+' ﴾':esc(s.d)}</div>${s.src?`<div class="p" style="font-size:36px;margin-top:26px">${esc(s.src)}</div>`:''}</div>`;fitAll()};

/* ---------- الريلز: مشاهد بحركة محسوبة ---------- */
const ez=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,4);const ezb=x=>{if(x<=0)return 0;if(x>=1)return 1;const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
let RS=null;
const RX={ // محتوى المشهد داخل 850×H ، right=160 (بعيد عن الأزرار)
 say:(b,W,h)=>`<div class="grow"></div>${H(b.h,b.sz||138,h*.78)}${P(b.p,50,'margin-top:28px')}<div class="grow"></div>`,
 pic:(b,W,h)=>`<div class="grow"></div>${H(b.h,112,h*.6)}${P(b.p,48,'margin-top:22px;color:#DCE8F5')}`,
 talk:(b,W,h)=>`${b.h?H(b.h,72,h*.2):''}<div class="grow"></div>${bubs(b.m,b.m.length>4?46:52)}<div class="grow"></div>`,
 wa:(b,W,h)=>`${H(b.h,82,h*.28)}<div class="grow"></div>${wa(b.who,b.m)}<div class="grow"></div>`,
 list:(b,W,h)=>`${H(b.h,84,h*.27)}<div class="grow"></div>${list(b.i,46,b.x?false:true)}<div class="grow"></div>`,
 steps:(b,W,h)=>`${H(b.h,84,h*.27)}<div class="grow"></div>${steps(b.i,48)}<div class="grow"></div>`,
 screen:(b,W,h)=>`${H(b.h,80,h*.24)}${P(b.p,42,'margin-top:14px')}<div style="height:36px;flex:none"></div><div class="grow" data-win="${b.sc}"></div>`,
 calc:(b,W,h)=>`${H(b.h,80,h*.25)}<div class="grow"></div><div class="card" style="padding:26px 42px 30px">${rowsT(b.r,44)}</div><div class="grow"></div>${b.src?`<div class="src">${esc(b.src)}</div>`:''}`,
 phone:(b,W,h)=>`<div class="abs" style="left:0;top:${h*.2}px;height:${h*.8}px;overflow:hidden;border-radius:64px 64px 0 0">${phone(b.ph,W*.56)}</div>${H(b.h,88,h*.19)}`,
 num:(b,W,h)=>`<div class="grow"></div>${H(b.h,76,h*.25)}<div style="height:60px"></div><div style="display:flex;align-items:baseline;gap:28px;line-height:.9"><span class="nfit" data-count="${esc(b.n)}" dir="ltr" style="font-size:${String(b.n).length>3?260:400}px;font-weight:700;color:var(--acc);font-family:Sahla Speed;font-weight:900">${esc(b.n)}</span><span style="font-size:76px;font-weight:300">${esc(b.u)}</span></div><div style="height:50px"></div>${P(b.p,48)}${b.src?`<div class="src" style="margin-top:18px">${esc(b.src)}</div>`:''}<div class="grow"></div>`,
 strike:(b,W,h)=>`<div class="grow"></div>${b.i.map((x,i)=>`<div data-b="${i}" data-strike class="h" style="font-weight:500;font-size:86px;line-height:1.6"><span class="strk">${esc(x)}</span></div>`).join('')}<div class="grow"></div>`,
 vs:(b,W,h)=>T.vs(b,W,h), day:(b,W,h)=>`${H(b.h,82,h*.25)}<div class="grow"></div>${dayline(b.i,44)}<div class="grow"></div>`,
 clock:(b,W,h)=>`<div class="grow"></div><div>${clock(230,b.hh,b.mm)}</div><div style="height:50px"></div>${H(b.h,100,h*.4)}${P(b.p,48,'margin-top:20px')}<div class="grow"></div>`,
 finger:(b,W,h)=>`<div class="grow"></div><div data-scan style="position:relative;width:440px;height:440px">${fingerprint(220)}</div><div style="height:40px"></div>${H(b.h,104,h*.4)}${P(b.p,48,'margin-top:20px')}<div class="grow"></div>`,
 plus:(b,W,h)=>`<img src="assets/plus-lockup-dark.png" style="width:430px;display:block"><div class="grow"></div>${H(b.h,96,h*.4)}<div style="height:22px"></div>${b.i?list(b.i,44):P(b.p,48)}<div class="grow"></div>`,
 end:(b,W,h)=>`<div class="grow"></div><img src="${LOGO(b.tone)}" style="width:480px;display:block"><div style="height:60px"></div>${H(b.h,96,h*.4)}${P(b.p,50,'margin-top:22px;color:var(--ink)')}<div class="grow"></div>`,
};
const HOLD={say:2.3,pic:2.6,talk:1.0,wa:1.5,list:1.1,steps:1.15,screen:3.6,calc:1.0,num:3.0,strike:1.5,vs:3.6,day:1.0,clock:2.6,finger:2.6,phone:3.2,plus:3.4,end:3.0};
function reelLoad(s,o){ // يحسب المدة ويجهز المشاهد
 const bs=s.b.map(x=>({...x}));let t=0;RS={bs,o,row:o.row};bs.forEach((b,i)=>{const n=(b.m||b.i&&['list','steps','strike','day'].includes(b.t)&&b.i||b.r||[]).length;const words=((b.h||'')+' '+(b.p||'')).split(/\s+/).length;
  let d=['talk','wa','list','steps','calc','day','strike'].includes(b.t)?.6+n*HOLD[b.t]+1.1:Math.max(HOLD[b.t],.9+words*.27);if(b.d)d=b.d;if(i==0)d=Math.max(2.4,Math.min(d,3.6));b.t0=t;b.d=Math.round(d*30)/30;t+=b.d;});
 const max=24.5,min=11;let k=t>max?max/t:t<min?min/t:1;t=0;bs.forEach(b=>{b.d=Math.round(b.d*k*30)/30;b.t0=t;t+=b.d});RS.dur=Math.round(t*30)/30;RS.cur=-1;const ev=[];bs.forEach(b=>{const n=['talk','wa','list','steps','calc','day','strike'].includes(b.t)?(b.m||b.i||b.r||[]).length:b.t=='vs'?2:0;const st=b.t=='vs'?.9:(b.d-1.5)/Math.max(1,n);for(let k=0;k<n;k++)ev.push(b.t0+.45+k*st)});return{dur:RS.dur,cuts:bs.map(b=>b.t0),ev}}
function mount(i){const b=RS.bs[i];const t=b.t=='pic'?'navy':b.t=='plus'?'plus':b.tone||(i==0&&RS.o.first)||RS.o.tones[i%RS.o.tones.length];b.tone=t;tone(t);C.style.height='1920px';
 const bg=b.t=='pic'?photoBg(b.ph,1920,b.f):b.bg?occBg(b.bg,1920):'';
 const on=darkTone(t)?'#fff':'#0A1C38';
 C.innerHTML=`<div class="abs" data-bg style="inset:0;overflow:hidden">${bg}</div>${b.t=='end'?'':logo(t,160,262,170)}<div class="body" style="left:70px;width:850px;top:400px;height:1030px">${RX[b.t](b,850,1030)}</div>${shift(1478,{x0:0,x1:1080,step:90,span:null,on})}`;fitAll();RS.cur=i;RS.n=C.querySelectorAll('[data-b]').length;RS.tone=getComputedStyle(C).getPropertyValue('--acc').trim();RS.bg=getComputedStyle(C).getPropertyValue('--bg').trim()}
function seek(t){let i=RS.bs.length-1;while(i>0&&t<RS.bs[i].t0-1e-6)i--;if(i!=RS.cur)mount(i);const b=RS.bs[i],u=t-b.t0,first=i==0;
 const body=C.querySelector('.body');
 // دخول المشهد: انزلاق من اليمين مع خط الدوام (الهوك ظاهر من أول إطار)
 const e=first?1:ez(u/.42);body.style.transform=`translateX(${(1-e)*140}px)`;body.style.opacity=first?1:Math.min(1,u/.18+.01);
 const its=[...C.querySelectorAll('[data-b]')];const st=first?-.5:.45,step=b.t=='vs'?.9:(b.d-1.5+(first?.6:0))/Math.max(1,its.length); // أول مشهد: أول عنصر ظاهر من الإطار صفر

 its.forEach((el,k)=>{const a=ezb((u-st-k*step)/.4);el.style.opacity=Math.min(1,Math.max(0,(u-st-k*step)/.16));if(el.dataset.strike!==undefined){el.style.opacity=1;el.querySelector('.strk').style.setProperty('--k',100*ez((u-st-k*step)/.45)+'%')}else el.style.transform=`translateY(${(1-a)*46}px)`});
 const c=C.querySelector('[data-count]');if(c){const N=c.dataset.count,num=parseFloat(N.replace(/[^\d.]/g,''));const q=ez((u-.2)/1.1);const v=Number.isInteger(num)?Math.round(num*q):(num*q).toFixed(1);c.textContent=N.replace(/[\d.]+/,v)}
 const ph=C.querySelector('[data-photo]');if(ph)ph.style.transform=`scale(${1.02+.06*u/b.d})`;
 const pn=C.querySelector('[data-pan]');if(pn){const z=ez((u-.7)/1.6);pn.style.transform=`scale(${1+.0*z}) translateY(${-46*z}px)`}
 const live=!!ph;const lastItem=its.length?st+(its.length-1)*step+.45:0;let busy=u<.44&&!first||live||(c&&u<1.35)||(pn&&u>.66&&u<2.4);
 its.forEach((_,k)=>{const q=u-st-k*step;if(q>-.04&&q<.47)busy=true});
 return{busy:!!busy||u<.05,i,acc:RS.tone,bg:RS.bg}}
window.G={post,cover,story,reelLoad,seek,ready:()=>document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0))))};
