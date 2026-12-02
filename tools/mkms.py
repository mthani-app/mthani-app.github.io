"""Build the independent site for «مجمع حلقات جامع محمد بن سلطان» from the Watad app + memorization module."""
import re,json,sys
SRC='/home/claude/wtd-halaqa.github.io/index.html'
DST=sys.argv[1] if len(sys.argv)>1 else '/home/claude/msultan/index.html'
import os
# إعدادات Firebase: جذر المستودع. إذا كانت مفقودة نوقف، لا نبني بمفتاح وهمي.
# للاختبار فقط: MKMS_ALLOW_TEST_CONFIG=1 يسمح ببناء نسخة بدون إعدادات.
FB_PATH=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','msultan_fb.json')
if os.path.exists(FB_PATH):
    FBCFG=open(FB_PATH,encoding='utf-8').read().strip()
elif os.environ.get('MKMS_ALLOW_TEST_CONFIG')=='1':
    FBCFG='null'
else:
    raise SystemExit('msultan_fb.json غير موجود في جذر المستودع. أوقفت البناء. للاختبار فقط: MKMS_ALLOW_TEST_CONFIG=1')
s=open(SRC,encoding='utf-8').read()
Q=open('/home/claude/quran_meta.json',encoding='utf-8').read()
TITLE='حلقات جامع محمد بن سلطان'
def R(a,b,cnt=1):
    global s
    if a not in s: raise SystemExit('MISSING: '+a[:100])
    s=s.replace(a,b) if cnt==0 else s.replace(a,b,cnt)

# ---------- identity ----------
R('<title>تحضير وتد</title>','<title>مثاني · '+TITLE+'</title>')
R('content="تحضير وتد">','content="مثاني">')
R("const hTitle=()=>((S.cfg.title||'').trim()||'وتد');","const hTitle=()=>((S.cfg.title||'').trim()||'"+TITLE+"');")
R("b.innerHTML=(logo?`<img src=\"${esc(logo)}\" alt=\"\">`:'')+'تحضير '+esc(title);document.title='تحضير '+title;","b.innerHTML=(logo?`<img src=\"${esc(logo)}\" alt=\"\">`:'')+esc(title);document.title=title;")
s=s.replace("(HIDN()==='wtd'?'logo.png':'')","(HIDN()==='wtd'?'logo-w.png':'')")
s=s.replace("logo:'logo.png'","logo:'logo-w.png'").replace("d.hid==='wtd'?'logo.png'","d.hid==='wtd'?'logo-full.png'")
# report logo + login card logo use the full colour logo
R("const lu=S.cfg.logo||(HIDN()==='wtd'?'logo-w.png':'');","const lu=S.cfg.logo||(HIDN()==='wtd'?'logo-full.png':'');")
s=s.replace("const cb=HIDV==='wtd'?{t:'وتد',l:'logo.png'}","const cb=HIDV==='wtd'?{t:'"+TITLE+"',l:'logo-full.png'}")
s=s.replace("applyBrand(d.title||'وتد',","applyBrand(d.title||'"+TITLE+"',")
s=s.replace('<img src="logo.png" alt="وتد">','<img src="logo-w.png" alt="">').replace('<img src="logo.png" alt="">','<img src="logo-w.png" alt="">')
s=re.sub(r'(<div class="brand">)(.*?)(</div>)',lambda m:m.group(1)+'<img src="logo-w.png" alt="">'+TITLE+m.group(3),s,count=1)
R("if(cb.t)applyBrand(cb.t,cb.l);","if(cb.t)applyBrand(cb.t,HIDV==='wtd'?'logo-w.png':cb.l);")

R('AUTHV=`<section class="authc">${cb.l?`<img src="${esc(cb.l)}" alt="" class="alogo">`:\'\'}','AUTHV=`<section class="authc">${HIDV===\'wtd\'?\'<img src="logo-full.png" alt="شعار المجمع" class="alogo lt"><img src="logo-full-w.png" alt="شعار المجمع" class="alogo dkl">\':cb.l?`<img src="${esc(cb.l)}" alt="" class="alogo">`:\'\'}')
R('<div class="phero">${lg?`<img src="${esc(lg)}" alt="">`:\'\'}','<div class="phero">${d.logo?`<img src="${esc(d.logo)}" alt="">`:\'<img src="logo-full.png" alt="" class="lt"><img src="logo-full-w.png" alt="" class="dkl">\'}')
# storage keys + caches separate from Watad
s=s.replace("'watad-","'msh-")
# Firebase project of the complex (null until provided -> stand-in in tests)
s=re.sub(r"const FB=\{[^\n]*?\};","const FB="+FBCFG+";",s,count=1)
# ---------- colours (navy + blue from the logo) ----------
for a,b in [('--dk:#383735','--dk:#22285C'),('--sel:#383735','--sel:#22285C'),('--or:#F6941F','--or:#E39A2D'),('--ye:#FCBE14','--ye:#6FA8E6'),('--te:#2FBFCB','--te:#438BD1'),
            ('--sel:#FCBE14;--selink:#2a2927','--sel:#6FA8E6;--selink:#10163a'),('content="#383735"','content="#22285C"'),("theme_color:'#383735'","theme_color:'#22285C'"),
            ('background:#383735','background:#22285C'),("c.fillStyle='#383735'","c.fillStyle='#22285C'"),("g.fillStyle='#383735'","g.fillStyle='#22285C'"),
            ("c.fillStyle='#FCBE14'","c.fillStyle='#6FA8E6'"),("c.fillStyle='#2FBFCB'","c.fillStyle='#438BD1'"),("c.fillStyle='#F6941F'","c.fillStyle='#22285C'")]:
    s=s.replace(a,b)
s=s.replace("ألوان شعار وتد: فحمي، برتقالي، أصفر، فيروزي","ألوان شعار المجمع: كحلي وأزرق")
s=s.replace("HIDN()==='wtd'?'وتد':'مثلاً: حلقة الفرقان'","HIDN()==='wtd'?'"+TITLE+"':'مثلاً: حلقة الفرقان'").replace("' في منصة تحضير وتد:\\n'","':\\n'").replace("(HIDV==='wtd'?'وتد':HIDV)","(HIDV==='wtd'?'"+TITLE+"':HIDV)")
# ---------- statuses for a Quran halaqa ----------
R(""" {k:'sh',l:'حاضر بشماغ',s:'بشماغ',hex:'#F6941F'},
 {k:'p',l:'حاضر',s:'حاضر',hex:'#2FBFCB'},
 {k:'l',l:'متأخر',s:'متأخر',hex:'#5B7FDB'},
 {k:'e',l:'معتذر',s:'معتذر',hex:'#FCBE14'},
 {k:'m',l:'محروم',s:'محروم',hex:'#8a8580'},
 {k:'a',l:'غائب',s:'غائب',hex:'#E04F3F'}];""",""" {k:'p',l:'حاضر',s:'حاضر',hex:'#2E9E6B'},
 {k:'l',l:'متأخر',s:'متأخر',hex:'#8E7CC3'},
 {k:'e',l:'معتذر',s:'معتذر',hex:'#E3A72D'},
 {k:'a',l:'غائب',s:'غائب',hex:'#E04F3F'}];""")
R("const DEF={points:{sh:8,p:5,l:3,e:0,m:0,a:-5,ty:0,tn:0},","const DEF={points:{sh:0,p:5,l:3,e:0,m:0,a:-5,ty:0,tn:0,g5:5,g4:4,g3:3,g2:1,g1:0,r5:3,r4:2,r3:1,r2:0,r1:0},")
R(" batches:[{id:'b6',name:'دفعة سادس'},{id:'b5',name:'دفعة خامس'},{id:'b4',name:'دفعة رابع'},{id:'b3',name:'دفعة ثالث'}],\n programs:[{id:'halaqa',name:'الحلقة',days:[0,1,2,3],tasmee:true},{id:'tue',name:'برنامج الثلاثاء',days:[2]},{id:'wkend',name:'برنامج نهاية الأسبوع',days:[4]}]};",
  " batches:[{id:'h1',name:'الحلقة الأولى'},{id:'h2',name:'الحلقة الثانية'},{id:'h3',name:'الحلقة الثالثة'}],\n programs:[{id:'jalsa',name:'الجلسة',days:[0,1,2,3,4],tasmee:false}]};")
R("o.programs.forEach(p=>{if(p.tasmee===undefined)p.tasmee=p.id==='halaqa';","o.programs.forEach(p=>{if(p.tasmee===undefined)p.tasmee=false;")
# no Watad seed data
for n in ['SEED','SEED_CFG','SEED_ALL']:
    m=re.search(r"\nconst "+n+r"=.*",s); s=s[:m.start()]+"\nconst "+n+"="+({'SEED':'[]','SEED_CFG':'{}','SEED_ALL':'{}'}[n])+";"+s[m.end():]
# first run: create the default setup directly (no Watad sheet dialog)
R("async function fbInit(){if(HIDV!=='wtd'){","async function fbInit(){if(true){")
R("const tp=TPL[(ACC&&ACC.tpl)||'daily']||TPL.daily;S.cfg=norm({title:(ACC&&ACC.title)||'',programs:clone(tp.programs),batches:clone(tp.batches),terms:","S.cfg=norm({title:(ACC&&ACC.title)||'',terms:")
# single-tenant: no platform features
R("const NEWH=new URLSearchParams(location.search).has('new');","const NEWH=false;")
R("const HIDV=(()=>{","const HIDV='wtd';const HIDV0=(()=>{")
R("const isOwner=()=>isFB()&&HIDN()==='wtd'&&typeof ROLE!=='undefined'&&ROLE==='admin';","const isOwner=()=>false;")
R("async function regSync(){","async function regSync(){return;")
R("""${NEWH?'':`<p class="mut" style="margin:18px 0 0">مشرف حلقة ثانية؟ <a href="${esc(location.pathname)}?new">أنشئ مساحة لحلقتك</a></p>`}""","")
R("""return h+`<p class="mut" style="margin-top:10px">مشرف حلقة ثانية يبي يستخدم الموقع؟ يقدر <a href="${esc(location.pathname)}?new">ينشئ مساحة لحلقته</a> منفصلة تماماً.</p>`}""","return h}")
R("""h+=`<h2>استهلاك Firebase</h2>""","""h+=`<h2 hidden>استهلاك Firebase</h2>""")
# no batch promotion for halaqat
R("""<label class="chk" style="display:flex;gap:8px;align-items:center;margin:4px 0"><input type="checkbox" id="ntPro"> ترقية الدفعات معه وتخريج الدفعة الأعلى (بداية سنة جديدة)</label>""","")
s=re.sub(r'<div class="panel"><b>ترقية الدفعات لسنة جديدة</b>.*?<button class="btn" data-act="promote">ترقية الدفعات</button></div>','',s,count=1,flags=re.S)
# ---------- wording ----------
for a,b in [('المشرف الرئيسي','المدير'),('مشرف رئيسي','مدير'),('مشرفينها','معلميها'),('المشرفين','المعلمين'),('المشرفون','المعلمون'),('مشرفين','معلمين'),('المشرف','المعلم'),('مشرف','معلم'),
            ('الدفعات','الحلقات'),('الدفعة','الحلقة'),('دفعات','حلقات'),('دفعة','حلقة'),('حلقة جديدة','حلقة جديدة')]:
    s=s.replace(a,b)
s=s.replace("'حسب الإضافة'","'حسب الإضافة'")
# teacher's own halaqa first
R("async function accSave(mut,msg){const A={admins:[...(ACC.admins||[])],editors:[...(ACC.editors||[])],viewers:[...(ACC.viewers||[])],names:Object.assign({},ACC.names||{})};",
  "async function accSave(mut,msg){const A={admins:[...(ACC.admins||[])],editors:[...(ACC.editors||[])],viewers:[...(ACC.viewers||[])],names:Object.assign({},ACC.names||{}),hal:Object.assign({},ACC.hal||{}),title:ACC.title||''};")
R("""<select data-accrole="${esc(e)}" aria-label="الصلاحية">""","""<select data-acchal="${esc(e)}" aria-label="حلقته"><option value="">كل الحلقات</option>${S.cfg.batches.map(b=>`<option value="${esc(b.id)}"${((A.hal||{})[e]||[])[0]===b.id?' selected':''}>${esc(b.name)}</option>`).join('')}</select><select data-accrole="${esc(e)}" aria-label="الصلاحية">""")
R(" grouped(act).forEach(g=>{if(!g.items.length)return;\n  h+=`<div class=\"grp\" data-g=\"1\">",""" const mh=myHal();if(mh&&!ui.allH)h+=`<div class="note tip"><span>تشوف حلقتك بس.</span><button class="btn g s" data-allh="1">عرض كل الحلقات</button></div>`;else if(mh)h+=`<div class="note tip"><span>تشوف كل الحلقات.</span><button class="btn g s" data-allh="0">حلقتي بس</button></div>`;
 grouped(act).filter(g=>!mh||ui.allH||mh.includes(g.b.id)).forEach(g=>{if(!g.items.length)return;
  h+=`<div class="grp" data-g="1">""")
R("const p=ptsOf(k,s.pid)+(s.tasmee&&ATT.has(k)?tasPts(tv):0);","const p=ptsOf(k,s.pid)+(s.tasmee&&ATT.has(k)?tasPts(tv):0)+(ATT.has(k)?hzPts(hzOf(n,s.key)[st.id]||{}):0);")
R("if(s.tasmee&&ATT.has(k)){if(tz[st.id]==='y')ty++;if(tz[st.id]==='n')tn++;tot+=tasPts(tz[st.id])}});","if(s.tasmee&&ATT.has(k)){if(tz[st.id]==='y')ty++;if(tz[st.id]==='n')tn++;tot+=tasPts(tz[st.id])}if(ATT.has(k))tot+=hzPts(hzOf(n,s.key)[st.id]||{})});")
# memorization line under each student in the take view
R("""${nt?`<span class="nt">${esc(nt)}</span>`:''}</div>""","""${nt?`<span class="nt">${esc(nt)}</span>`:''}${hzLine(n,s,st,k)}</div>""",1)
# points: hifz grades in stats
R("const per={};S.students.forEach(s=>per[s.id]={sh:0,p:0,l:0,e:0,m:0,a:0,n:0,ty:0,tn:0,ap:0,tp:0,bp:0,pts:0});","const per={};S.students.forEach(s=>per[s.id]={sh:0,p:0,l:0,e:0,m:0,a:0,n:0,ty:0,tn:0,ap:0,tp:0,bp:0,pts:0,hp:0,np:0,rpg:0,gs:0,gn:0,er:0});")
R("    if(s.tasmee&&ATT.has(k)&&tz[sid]){o['t'+tz[sid]]++;o.tp+=tasPts(tz[sid])}}","    if(s.tasmee&&ATT.has(k)&&tz[sid]){o['t'+tz[sid]]++;o.tp+=tasPts(tz[sid])}\n    const hz=hzOf(n,s.key)[sid];if(hz&&ATT.has(k)){o.hp+=hzPts(hz);o.np+=rngPages(hz.n);o.rpg+=rngPages(hz.r);if(hz.ng){o.gs+=+hz.ng;o.gn++}o.er+=(+hz.ne||0)+(+hz.re||0)}}")
R("Object.values(per).forEach(o=>o.pts=o.ap+o.tp+o.bp);","Object.values(per).forEach(o=>o.pts=o.ap+o.tp+o.bp+o.hp);")
# points settings: hifz grades instead of tasmee
R(""" TAS.forEach(x=>{h+=`<label><span><span class="dot" style="--c:${x.hex};display:inline-block"></span> ${x.l} (تُضاف)</span><input type="text" value="${ar(+P()['t'+x.k]||0)}" data-pt="t${x.k}"${d}></label>`});""",
  """ GR.forEach(x=>{h+=`<label><span><span class="dot" style="--c:${x.hex};display:inline-block"></span> حفظ ${x.l}</span><input type="text" value="${ar(+P()['g'+x.k]||0)}" data-pt="g${x.k}"${d}></label>`});
 GR.forEach(x=>{h+=`<label><span><span class="dot" style="--c:${x.hex};display:inline-block"></span> مراجعة ${x.l}</span><input type="text" value="${ar(+P()['r'+x.k]||0)}" data-pt="r${x.k}"${d}></label>`});""")
# merge students moves memorization too
R("['rec','tas','notes'].forEach(f=>{","['rec','tas','notes','hz'].forEach(f=>{")
# profile + portal + stats sections
R("${portalBox(st)}","${hzProfile(st)}${portalBox(st)}")
R(" h+='</tbody></table></div>'+smartBox(X);"," h+='</tbody></table></div>'+hzStats()+smartBox(X);")
R("return {sibs,hid:HIDN(),sid:st.id,name:st.name,","return {hz:hzPortal(st),sibs,hid:HIDN(),sid:st.id,name:st.name,")
R("""<h2>السجل أسبوعاً بأسبوع</h2>`;""","""${d.hz?hzPortalHTML(d.hz):''}<h2>السجل أسبوعاً بأسبوع</h2>`;""")
R(" if(t.dataset.x==='rep'){expStudent(st);return}"," if(t.dataset.x==='rep'){expStudent(st);return}\n if(t.dataset.x==='hzrep'){expHz(st);return}\n if(t.dataset.pre&&!readOnly){const j=+t.dataset.pre;st.pre=(st.pre||[]).filter(x=>x!==j);if(!t.classList.contains('on'))st.pre.push(j);st.pre.sort((a,b)=>a-b);saveSt();drawProfile(true);return}")
R("phone:s.phone?String(s.phone):'',note:s.note?String(s.note):''","pre:Array.isArray(s.pre)?s.pre.filter(x=>x>=1&&x<=30):undefined,phone:s.phone?String(s.phone):'',note:s.note?String(s.note):''")
# help text
R("['تثبيت الموقع كتطبيق',","['تسجيل الحفظ والمراجعة','بعد ما تحضّر الطالب، اضغط «📖 الحفظ» تحت اسمه: اختر السورة ومن آية إلى آية للحفظ الجديد والمراجعة، والتقييم وعدد الأخطاء والتنبيهات. الموقع يقترح بداية الحفظ من آخر موضع وقف عنده.'],\n ['حلقة كل معلم','المدير يحدد لكل معلم حلقته من الإعدادات، ويشوف المعلم حلقته أول ما يفتح التحضير، ويقدر يعرض كل الحلقات.'],\n ['تثبيت الموقع كتطبيق',")

HZ=r"""
/* ================= الحفظ والمراجعة ================= */
const QM=__QURAN__;const QN=QM.n,QC=QM.c,QOFF=[];{let t=0;QC.forEach((c,i)=>{QOFF[i]=t;t+=c})}const QT=6236;
const gix=(s,a)=>QOFF[s-1]+a-1;const PST=QM.p.map(x=>gix(x[0],x[1])),JST=QM.j.map(x=>gix(x[0],x[1]));
const bsr=(A,g)=>{let lo=0,hi=A.length-1;while(lo<hi){const m=(lo+hi+1)>>1;if(A[m]<=g)lo=m;else hi=m-1}return lo};
const pageOf=g=>bsr(PST,g)+1,juzOf=g=>bsr(JST,g)+1;
const PLEN=PST.map((v,i)=>(i<603?PST[i+1]:QT)-v),JLEN=JST.map((v,i)=>(i<29?JST[i+1]:QT)-v);
const GR=[{k:'5',l:'ممتاز',hex:'#2E9E6B'},{k:'4',l:'جيد جداً',hex:'#438BD1'},{k:'3',l:'جيد',hex:'#8E7CC3'},{k:'2',l:'مقبول',hex:'#E3A72D'},{k:'1',l:'يعيد',hex:'#E04F3F'}];
const GRM=Object.fromEntries(GR.map(x=>[x.k,x]));
const hzOf=(n,key)=>((WK(n)||{}).hz||{})[key]||{};
const okR=r=>Array.isArray(r)&&r.length===4&&r[0]>=1&&r[0]<=114&&r[2]>=1&&r[2]<=114&&r[1]>=1&&r[3]>=1;
function rngG(r){if(!okR(r))return null;let a=gix(r[0],Math.min(r[1],QC[r[0]-1])),b=gix(r[2],Math.min(r[3],QC[r[2]-1]));if(a>b){const t=a;a=b;b=t}return [a,b]}
function rngPages(r){const g=rngG(r);if(!g)return 0;let p=0;const p1=pageOf(g[0]),p2=pageOf(g[1]);
 for(let q=p1;q<=p2;q++){const s0=PST[q-1],e0=s0+PLEN[q-1]-1,lo=Math.max(s0,g[0]),hi=Math.min(e0,g[1]);if(hi>=lo)p+=(hi-lo+1)/PLEN[q-1]}return p}
function rngTxt(r){if(!okR(r))return '';const a=ar(r[1]),b=ar(r[3]);return r[0]===r[2]?QN[r[0]-1]+' '+a+(r[1]===r[3]?'':'–'+b):QN[r[0]-1]+' '+a+' ← '+QN[r[2]-1]+' '+b}
const pgT=v=>{const x=Math.round(v*10)/10;return ar(String(x).replace('.','٫'))};
function hzPts(h){return (h.ng?+P()['g'+h.ng]||0:0)+(h.rg?+P()['r'+h.rg]||0:0)}
function hzEntries(sid){const out=[];S.cfg.terms.forEach(t=>{const k0=ui.term;ui.term=t.id;for(let n=1;n<=NW();n++){const w=WK(n);if(!w||!w.hz)continue;
  sessions(n).forEach(s=>{const h=(w.hz[s.key]||{})[sid];if(h)out.push({t:t.id,n,s,h,d:dayDate(n,s.day)})})}ui.term=k0});return out.sort((a,b)=>a.d-b.d)}
function hzCover(st){const m=new Uint8Array(QT);(st.pre||[]).forEach(j=>{const a=JST[j-1];m.fill(1,a,a+JLEN[j-1])});
 hzEntries(st.id).forEach(e=>{const g=rngG(e.h.n);if(g&&e.h.ng!=='1')m.fill(1,g[0],g[1]+1)});return m}
function hzSum(st){const m=hzCover(st);let ay=0,pg=0;const jz=new Array(30).fill(0);
 for(let q=0;q<604;q++){let c=0;const s0=PST[q];for(let i=0;i<PLEN[q];i++)c+=m[s0+i];pg+=c/PLEN[q]}
 for(let j=0;j<30;j++){let c=0;const s0=JST[j];for(let i=0;i<JLEN[j];i++)c+=m[s0+i];jz[j]=c/JLEN[j];ay+=c}return {ay,pg,jz,juz:jz.reduce((a,b)=>a+b,0)}}
function hzLast(sid){const E=hzEntries(sid).filter(e=>okR(e.h.n)&&e.h.ng!=='1');return E.length?E[E.length-1]:null}
function hzNext(sid){const E=hzEntries(sid).filter(e=>okR(e.h.n)&&e.h.ng!=='1');if(!E.length)return null;const L=E[E.length-1].h.n,P0=E.length>1?E[E.length-2].h.n:null;
 const back=P0&&P0[0]>L[0];if(L[3]>=QC[L[2]-1]){const ns=back?L[0]-1:L[2]+1;return ns>=1&&ns<=114?[ns,1]:null}return [L[2],L[3]+1]}
function hzLine(n,s,st,k){if(!ATT.has(k))return '';const h=hzOf(n,s.key)[st.id];const ro=readOnly||isLocked(n);
 let t='';if(h&&okR(h.n))t+=`<span class="hzc"><b>حفظ:</b> ${esc(rngTxt(h.n))}${h.ng?` <i style="--c:${GRM[h.ng].hex}">${GRM[h.ng].l}</i>`:''}${+h.ne?` · ${ar(h.ne)} خطأ`:''}${+h.nt?` · ${ar(h.nt)} تنبيه`:''}</span>`;
 if(h&&okR(h.r))t+=`<span class="hzc"><b>مراجعة:</b> ${esc(rngTxt(h.r))}${h.rg?` <i style="--c:${GRM[h.rg].hex}">${GRM[h.rg].l}</i>`:''}${+h.re?` · ${ar(h.re)} خطأ`:''}</span>`;
 return `<div class="hzl">${t}${ro?'':`<button class="xb hzb" data-hz="${esc(st.id)}">📖 ${h?'تعديل الحفظ':'الحفظ والمراجعة'}</button>`}</div>`}
function surSel(id,v){return `<select id="${id}" aria-label="السورة">${QN.map((x,i)=>`<option value="${i+1}"${+v===i+1?' selected':''}>${ar(i+1)}. ${x}</option>`).join('')}</select>`}
function hzRangeHTML(p,r,lab){r=okR(r)?r:null;return `<div class="hzr"><b>${lab}</b><div class="hzg"><span>من</span>${surSel(p+'s1',r?r[0]:'')}<input type="text" inputmode="numeric" id="${p}a1" value="${r?ar(r[1]):''}" placeholder="آية" aria-label="من آية"><span>إلى</span>${surSel(p+'s2',r?r[2]:'')}<input type="text" inputmode="numeric" id="${p}a2" value="${r?ar(r[3]):''}" placeholder="آية" aria-label="إلى آية"></div>
 <div class="acts hzq"><button class="xb" data-hq="${p}|page">لنهاية الوجه</button><button class="xb" data-hq="${p}|half">نصف وجه</button><button class="xb" data-hq="${p}|two">وجهين</button><button class="xb" data-hq="${p}|sura">لنهاية السورة</button><button class="xb" data-hq="${p}|clr">مسح</button></div><div class="mut hzinfo" id="${p}i"></div></div>`}
function gradeHTML(p,v,e,t){return `<div class="hzgr"><div class="gbtn">${GR.map(x=>`<button class="${v===x.k?'on':''}" style="--c:${x.hex}" data-gr="${p}|${x.k}">${x.l}</button>`).join('')}</div>
 <div class="cnt"><span>أخطاء</span><button data-cn="${p}e|-1">−</button><b id="${p}e">${ar(+e||0)}</b><button data-cn="${p}e|1">+</button>${t==null?'':`<span>تنبيهات</span><button data-cn="${p}t|-1">−</button><b id="${p}t">${ar(+t||0)}</b><button data-cn="${p}t|1">+</button>`}</div></div>`}
function openHz(sid){const n=ui.week,s=sessions(n).find(x=>x.key===ui.sess),st=stu(sid);if(!s||!st)return;if(isLocked(n)){toast('الأسبوع مقفل، اضغط «فتح للتعديل»');return}
 const h=clone(hzOf(n,s.key)[sid]||{});let nr=h.n;if(!okR(nr)){const nx=hzNext(sid);if(nx)nr=[nx[0],nx[1],nx[0],nx[1]]}
 const L=hzLast(sid),o=document.createElement('div');o.className='ov';let G={n:h.ng||'',r:h.rg||''};
 o.innerHTML=`<div class="dlg hzd"><div class="phead"><div><h2 style="margin:0">${esc(st.name)}</h2><div class="mut">${esc(s.pname)} · ${DAYS[s.day]} ${fmt(dayDate(n,s.day))}${L?' · آخر حفظ: '+esc(rngTxt(L.h.n)):''}</div></div><button class="btn g" data-x="close">إغلاق</button></div>
 ${hzRangeHTML('n',nr,'الحفظ الجديد')}${gradeHTML('n',G.n,h.ne,h.nt||0)}<hr>${hzRangeHTML('r',h.r,'المراجعة')}${gradeHTML('r',G.r,h.re,null)}
 <div class="acts" style="margin-top:12px"><button class="btn" data-x="save">حفظ</button>${hzOf(n,s.key)[sid]?'<button class="btn dg" data-x="del">مسح السجل</button>':''}</div></div>`;
 const num=id=>{const v=parseInt(toL(($('#'+id)||{}).value||''),10);return isNaN(v)?null:v};
 const read=p=>{const s1=+$('#'+p+'s1').value,a1=num(p+'a1'),s2=+$('#'+p+'s2').value,a2=num(p+'a2');if(!a1&&!a2)return null;return [s1,a1||1,s2,a2||a1||1]};
 const info=p=>{const r=read(p),el=$('#'+p+'i');if(!el)return;if(!r){el.textContent='';return}const bad=r[1]>QC[r[0]-1]||r[3]>QC[r[2]-1];
  el.textContent=bad?'رقم الآية أكبر من عدد آيات السورة':'تقريباً '+pgT(rngPages(r))+' وجه · الصفحة '+ar(pageOf(gix(r[0],Math.min(r[1],QC[r[0]-1]))))+' · الجزء '+ar(juzOf(gix(r[0],Math.min(r[1],QC[r[0]-1]))));el.style.color=bad?'var(--rd)':''};
 const quick=(p,q)=>{let s1=+$('#'+p+'s1').value,a1=num(p+'a1')||1;a1=Math.min(a1,QC[s1-1]);const g=gix(s1,a1),pg=pageOf(g);let end;
  if(q==='clr'){['a1','a2'].forEach(x=>$('#'+p+x).value='');info(p);return}
  if(q==='sura')end=gix(s1,QC[s1-1]);else if(q==='page')end=PST[pg-1]+PLEN[pg-1]-1;else if(q==='two')end=pg<604?PST[pg]+PLEN[pg]-1:QT-1;else{end=Math.min(PST[pg-1]+PLEN[pg-1]-1,g+Math.max(1,Math.round(PLEN[pg-1]/2))-1)}
  let ss=bsr(QOFF,end)+1;const sa=end-QOFF[ss-1]+1;$('#'+p+'a1').value=ar(a1);$('#'+p+'s2').value=ss;$('#'+p+'a2').value=ar(sa);info(p)};
 o.addEventListener('input',e=>{const p=(e.target.id||'')[0];if(p==='n'||p==='r')info(p)});o.addEventListener('change',e=>{const id=e.target.id||'';if(/^[nr]s1$/.test(id)){const p=id[0];if(!$('#'+p+'a1').value)$('#'+p+'a1').value=ar(1);$('#'+p+'s2').value=e.target.value;info(p)}else if(id[0]==='n'||id[0]==='r')info(id[0])});
 o.addEventListener('click',e=>{const t=e.target;if(t===o||t.dataset.x==='close'){o.remove();return}
  if(t.dataset.hq){const [p,q]=t.dataset.hq.split('|');quick(p,q);return}
  if(t.dataset.gr){const [p,k]=t.dataset.gr.split('|');G[p]=G[p]===k?'':k;t.parentNode.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b===t&&G[p]===k));return}
  if(t.dataset.cn){const [id,d]=t.dataset.cn.split('|'),el=$('#'+id);el.textContent=ar(Math.max(0,(+toL(el.textContent)||0)+(+d)));return}
  if(t.dataset.x==='del'){const w=week(n);if(w.hz&&w.hz[s.key])delete w.hz[s.key][sid];saveWk(n);log('مسح حفظ '+st.name+' — '+sessLabel(n,s));o.remove();render();return}
  if(t.dataset.x==='save'){const nr2=read('n'),rr=read('r');for(const r of [nr2,rr])if(r&&(r[1]>QC[r[0]-1]||r[3]>QC[r[2]-1]||r[1]<1||r[3]<1)){toast('تأكد من أرقام الآيات');return}
   const cnt=id=>+toL(($('#'+id)||{textContent:'0'}).textContent)||0;const v={};if(nr2){v.n=nr2;if(G.n)v.ng=G.n;if(cnt('ne'))v.ne=cnt('ne');if(cnt('nt'))v.nt=cnt('nt')}
   if(rr){v.r=rr;if(G.r)v.rg=G.r;if(cnt('re'))v.re=cnt('re')}
   const w=week(n);w.hz=w.hz||{};w.hz[s.key]=w.hz[s.key]||{};if(Object.keys(v).length)w.hz[s.key][sid]=v;else delete w.hz[s.key][sid];
   saveWk(n);log('حفظ '+st.name+(v.n?': '+rngTxt(v.n):'')+(v.r?' · مراجعة '+rngTxt(v.r):'')+' — '+sessLabel(n,s));o.remove();toast('تم تسجيل الحفظ');render()}});
 document.body.appendChild(o);info('n');info('r')}
function juzGrid(jz,pre,edit){return `<div class="jzg">${jz.map((v,i)=>{const pr=(pre||[]).includes(i+1);return `<${edit?'button':'span'} class="jz${pr?' on':''}" ${edit?`data-pre="${i+1}" title="محفوظ قبل الانضمام"`:''} style="--v:${Math.round(v*100)}%"><b>${ar(i+1)}</b></${edit?'button':'span'}>`}).join('')}</div>`}
function hzProfile(st){const S0=hzSum(st),E=hzEntries(st.id),L=E.slice(-12).reverse();let gs=0,gn=0,er=0,np=0;E.forEach(e=>{if(e.h.ng){gs+=+e.h.ng;gn++}er+=(+e.h.ne||0);np+=rngPages(e.h.n)});
 let h=`<h2>الحفظ والمراجعة</h2><div class="kpis"><div class="kpi"><b>${pgT(S0.juz)}</b>جزء محفوظ</div><div class="kpi"><b>${pgT(S0.pg)}</b>وجه</div><div class="kpi"><b>${pgT(np)}</b>وجه حفظه عندنا</div><div class="kpi"><b>${gn?GRM[String(Math.round(gs/gn))].l:'—'}</b>متوسط التقييم</div></div>`;
 h+=`<p class="mut" style="margin:8px 0 4px">الأجزاء: كل مربع جزء، ولونه حسب المحفوظ منه.${readOnly?'':' اضغط على الجزء اللي كان حافظه قبل ما ينضم للحلقة.'}</p>${juzGrid(S0.jz,st.pre,!readOnly)}`;
 if(L.length)h+='<div class="scroll"><table><thead><tr><th>التاريخ</th><th class="n">الحفظ</th><th>التقييم</th><th>أخطاء</th><th class="n">المراجعة</th></tr></thead><tbody>'+L.map(e=>`<tr><td>${fmt(e.d)}</td><td class="n">${esc(rngTxt(e.h.n))||'—'}</td><td>${e.h.ng?GRM[e.h.ng].l:'—'}</td><td>${ar((+e.h.ne||0)+(+e.h.re||0))}</td><td class="n">${esc(rngTxt(e.h.r))||'—'}${e.h.rg?' · '+GRM[e.h.rg].l:''}</td></tr>`).join('')+'</tbody></table></div>';
 else h+='<p class="mut">ما سُجّل حفظ للحين.</p>';
 return h+'<div class="acts" style="margin-top:8px"><button class="btn g s" data-x="hzrep">تقرير الحفظ (صورة / PDF)</button></div>'}
function expHz(st){const S0=hzSum(st),E=hzEntries(st.id);if(!E.length&&!S0.ay){toast('ما فيه حفظ مسجّل');return}
 const rows=E.slice().reverse().slice(0,40).map(e=>({cells:[fmt(e.d),rngTxt(e.h.n)||'—',e.h.ng?GRM[e.h.ng].l:'—',(+e.h.ne||0)+(+e.h.nt?' / '+e.h.nt:''),rngTxt(e.h.r)||'—',e.h.rg?GRM[e.h.rg].l:'—']}));
 openExport({title:'تقرير الحفظ · '+st.name,sub:hTitle()+' · '+batchName(st.b),summary:[{t:'المحفوظ '+pgT(S0.juz)+' جزء'},{t:pgT(S0.pg)+' وجه'},...(hzLast(st.id)?[{t:'آخر حفظ: '+rngTxt(hzLast(st.id).h.n)}]:[])],
  cols:[{t:'التاريخ',w:110},{t:'الحفظ',w:260,a:'r',b:1},{t:'التقييم',w:100},{t:'أخطاء/تنبيه',w:110},{t:'المراجعة',w:240,a:'r'},{t:'تقييمها',w:100}],rows},'تقرير-الحفظ-'+st.name)}
function hzStats(){const {rows}=calc(ui);const R2=rows.filter(r=>r.np||r.rpg||r.gn);if(!R2.length)return '<h2>الحفظ والمراجعة</h2><p class="mut">ما سُجّل حفظ في هذي الفترة.</p>';
 let tn=0,tr=0,gs=0,gn=0;R2.forEach(r=>{tn+=r.np;tr+=r.rpg;gs+=r.gs;gn+=r.gn});
 let h=`<h2>الحفظ والمراجعة</h2><div class="kpis"><div class="kpi"><b>${pgT(tn)}</b>وجه حفظ جديد</div><div class="kpi"><b>${pgT(tr)}</b>وجه مراجعة</div><div class="kpi"><b>${gn?GRM[String(Math.round(gs/gn))].l:'—'}</b>متوسط التقييم</div></div>`;
 if(ui.stB==='all'&&S.cfg.batches.length>1)h+='<h3 class="sh">حسب الحلقة</h3>'+S.cfg.batches.map(b=>{let a=0,c=0;R2.forEach(r=>{if(r.s.b===b.id){a+=r.np;c+=r.rpg}});return `<div class="hb"><span>${esc(b.name)}</span><span class="tr"><i style="width:${tn?Math.round(a/tn*100):0}%"></i></span><span>${pgT(a)} حفظ · ${pgT(c)} مراجعة</span></div>`}).join('');
 h+='<h3 class="sh">الطلاب</h3><div class="scroll"><table><thead><tr><th class="n">الطالب</th><th>حفظ (وجه)</th><th>مراجعة (وجه)</th><th>متوسط التقييم</th><th>الأخطاء</th></tr></thead><tbody>'+
  R2.slice().sort((a,b)=>b.np-a.np).map(r=>`<tr><td class="n"><button class="lnk" data-prof="${esc(r.s.id)}">${esc(r.s.name)}</button></td><td>${pgT(r.np)}</td><td>${pgT(r.rpg)}</td><td>${r.gn?GRM[String(Math.round(r.gs/r.gn))].l:'—'}</td><td>${ar(r.er)}</td></tr>`).join('')+'</tbody></table></div>';return h}
function hzPortal(st){const S0=hzSum(st),E=hzEntries(st.id).slice(-8).reverse();if(!S0.ay&&!E.length)return null;
 return {juz:S0.juz,pg:S0.pg,jz:S0.jz.map(v=>Math.round(v*100)/100),last:E.map(e=>({d:fmt(e.d),n:rngTxt(e.h.n),g:e.h.ng||'',r:rngTxt(e.h.r),rg:e.h.rg||'',e:(+e.h.ne||0)+(+e.h.re||0)}))}}
function hzPortalHTML(z){return `<h2>الحفظ</h2><div class="kpis"><div class="kpi"><b>${pgT(z.juz)}</b>جزء محفوظ</div><div class="kpi"><b>${pgT(z.pg)}</b>وجه</div></div>${juzGrid(z.jz||[],[],false)}`+
 ((z.last||[]).length?'<div class="scroll"><table><thead><tr><th>التاريخ</th><th class="n">الحفظ</th><th>التقييم</th><th class="n">المراجعة</th></tr></thead><tbody>'+z.last.map(e=>`<tr><td>${esc(e.d)}</td><td class="n">${esc(e.n)||'—'}</td><td>${e.g&&GRM[e.g]?GRM[e.g].l:'—'}</td><td class="n">${esc(e.r)||'—'}${e.rg&&GRM[e.rg]?' · '+GRM[e.rg].l:''}</td></tr>`).join('')+'</tbody></table></div>':'')}
function myHal(){if(!isFB()||ROLE==='admin')return null;const A=(typeof ACC!=='undefined'&&ACC)||{};const v=(A.hal||{})[ME];return v&&v.length?v:null}
main.addEventListener('click',e=>{const t=e.target.closest('[data-hz],[data-allh]');if(!t)return;if(t.dataset.allh){ui.allH=t.dataset.allh==='1';render();return}if(!readOnly)openHz(t.dataset.hz)});
main.addEventListener('change',e=>{const t=e.target;if(!t.dataset.acchal||ROLE!=='admin')return;const em=t.dataset.acchal,v=t.value;accSave(A=>{A.hal=A.hal||{};if(v)A.hal[em]=[v];else delete A.hal[em]},'تحديد حلقة المعلم')});
"""
HZ=HZ.replace('__QURAN__',Q)
R("function vSettings(){",HZ.strip()+"\n\nfunction vSettings(){")
CSS=""".alogo{height:150px!important}.dkl{display:none!important}@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .lt{display:none!important}:root:not([data-theme=light]) .dkl{display:block!important}}:root[data-theme=dark] .lt{display:none!important}:root[data-theme=dark] .dkl{display:block!important}.phero img.lt,.phero img.dkl{height:90px}
.seg{grid-template-columns:repeat(4,minmax(0,1fr))!important;width:min(420px,100%)!important}
.hzl{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;margin-top:4px;font-size:13.5px}.hzc i{font-style:normal;background:var(--c);color:#fff;border-radius:6px;padding:0 6px;font-size:12px}.hzb{font-weight:700}
.hzd{max-width:640px}.hzr{margin-top:10px}.hzg{display:grid;grid-template-columns:auto minmax(0,1fr) 70px;gap:6px;align-items:center;margin-top:6px}.hzg span{font-weight:500}.hzg select,.hzg input{min-height:42px}
.hzq{margin-top:6px}.hzq .xb{font-size:13px}.hzinfo{margin-top:4px;font-size:13px;min-height:18px}
.hzgr{margin-top:8px}.gbtn{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}.gbtn button{min-height:42px;border-radius:10px;border:1.5px solid var(--c);background:var(--bg);color:var(--ink);font:inherit;font-size:14px;font-weight:700;cursor:pointer}.gbtn button.on{background:var(--c);color:#fff}
.cnt{display:flex;align-items:center;gap:6px;margin-top:8px;flex-wrap:wrap}.cnt button{width:38px;height:38px;border-radius:10px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-size:20px;cursor:pointer}.cnt b{min-width:26px;text-align:center;font-size:18px}.cnt span{margin-inline-start:8px}
.hzd hr{border:0;border-top:1px solid var(--line);margin:14px 0 4px}
.jzg{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px;margin:6px 0 10px}.jz{position:relative;aspect-ratio:1;border-radius:8px;border:1.5px solid var(--line);background:linear-gradient(to top,var(--te) var(--v),var(--card) var(--v));display:grid;place-items:center;font-size:13px;color:var(--ink);cursor:default;padding:0;font-family:inherit}
button.jz{cursor:pointer}.jz.on{border-color:var(--dk);box-shadow:inset 0 0 0 2px var(--dk)}.jz b{background:var(--bg);border-radius:5px;padding:0 3px;opacity:.9}
.brand{font-size:26px}@media(max-width:640px){.brand{font-size:clamp(17px,5.2vw,22px)}}
"""
R("</style>",CSS+"</style>")

open(DST,'w',encoding='utf-8').write(s)
print('built',DST,len(s))

# ===================== roles: supervisor + student accounts =====================
s=open(DST,encoding='utf-8').read()
def R2(a,b):
    global s
    if a not in s: raise SystemExit('MISSING2: '+a[:100])
    s=s.replace(a,b,1)
# roles
R2("function vAccount(){if(!isFB())return '';const R={admin:'مدير',editor:'معلم',viewer:'اطلاع فقط'};",
   "function vAccount(){if(!isFB())return '';const R={admin:'مدير',sup:'مشرف',editor:'معلم',viewer:'اطلاع فقط'};const roleOf=(e,r)=>r;")
R2("· ${R[ROLE]||''}</span>","· ${R[roleOf(ME,ROLE)]||''}</span>")
R2("""<select data-accrole="${esc(e)}" aria-label="الصلاحية">${Object.keys(R).map(k=>`<option value="${k}"${k===r?' selected':''}>${R[k]}</option>`).join('')}</select>""",
   """<select data-accrole="${esc(e)}" aria-label="الصلاحية">${Object.keys(R).map(k=>`<option value="${k}"${k===roleOf(e,r)?' selected':''}>${R[k]}</option>`).join('')}</select>""")
R2("if(D.accrole){const e=D.accrole,r=t.value;await accSave(A=>{accRm(A,e);A[r+'s'].push(e)},'تغيّرت صلاحية '+e);return}",
   "if(D.accrole){const e=D.accrole,r0=t.value,r=r0;await accSave(A=>{accRm(A,e);A[r+'s'].push(e);A.hal=A.hal||{};if(r0==='sup')delete A.hal[e];if(r0==='editor'&&!(A.hal[e]||[]).length&&S.cfg.batches[0])A.hal[e]=[S.cfg.batches[0].id]},'تغيّرت صلاحية '+e);return}")
# role help text
s=s.replace("«معلم» يحضّر ويعدّل، و«اطلاع فقط» يشوف بدون تعديل، و«مدير» يضيف ويشيل المعلمين.","«معلم» يحضّر حلقته ويسجّل حفظ طلابها، و«مشرف» يتابع ويعدّل كل الحلقات، و«اطلاع فقط» يشوف بدون تعديل، و«مدير» يضيف ويشيل الحسابات ويغيّر الإعدادات.")
# settings: only the manager changes the setup
R2("function vSettings(){const d=readOnly?' disabled':'',t=TERM();","""function vSettingsLite(){return announceBox()+'<h1>الإعدادات</h1><div class="acts" style="margin:8px 0 0"><a class="btn g s" style="display:inline-flex;align-items:center;text-decoration:none" href="#help">دليل الاستخدام</a></div><h2>المظهر</h2><div class="tseg" role="group" aria-label="المظهر">'+[['auto','تلقائي حسب الجوال'],['light','نهاري'],['dark','ليلي']].map(([k,l])=>`<button class="${(document.documentElement.getAttribute('data-theme')||'auto')===k?'on':''}" data-theme-set="${k}">${l}</button>`).join('')+'</div>'+vAccount()+'<p class="mut" style="margin-top:14px">إعدادات الحلقات والنقاط والفصول يغيّرها المدير.</p>'}
function vSettings(){if(isFB()&&ROLE!=='admin')return vSettingsLite();const d=readOnly?' disabled':'',t=TERM();""")
# remember a signed-in student on this device
R2("(function(){\nconst DAYS=","(function(){\ntry{const t=localStorage.getItem('msh-stu');if(t&&!location.hash)history.replaceState(null,'',location.pathname+'#p-'+t)}catch(e){}\nconst DAYS=")
# student login on the sign-in card
R2("""<p style="margin:14px 0 0"><button class="lnk" data-au="reset">نسيت كلمة المرور؟</button></p>`;""","""<p style="margin:14px 0 0"><button class="lnk" data-au="reset">نسيت كلمة المرور؟</button></p><div class="stuin"><b>طالب؟</b> <button class="btn g s" data-au="stu">دخول الطالب</button></div>`;
 else if(kind==='student')b=`<h1>دخول الطالب</h1><p class="mut">اكتب رقمك والرمز اللي أعطاك إياه معلمك.</p>
  <label class="af">رقم الطالب<input type="text" id="sNum" inputmode="numeric" autocomplete="username" dir="ltr"></label>
  <label class="af">الرمز<input type="password" id="sPin" inputmode="numeric" autocomplete="current-password" dir="ltr"></label>
  <div class="aerr" id="aErr" role="alert"></div><div class="acts"><button class="btn" data-au="stin">دخول</button><button class="btn g" data-au="back">رجوع</button></div>`;""")
R2("  else if(a==='out'){await FBA.signOut()}","""  else if(a==='stu'){authView('student');setTimeout(()=>{const i=$('#sNum');i&&i.focus()},50)}
  else if(a==='back'){authView('login')}
  else if(a==='stin'){const n=toL(($('#sNum')||{}).value||'').replace(/\\D/g,''),p=toL(($('#sPin')||{}).value||'').replace(/\\D/g,'');if(!n||!p)return aMsg('اكتب الرقم والرمز');aMsg('جاري الدخول…',1);
   const tk=await stuTok(n,p);try{const sn=await tmo(FBS.doc('portal/'+tk).get(),15000,'timeout');if(!sn.exists)return aMsg('الرقم أو الرمز غير صحيح. تأكد منه عند معلمك.')}catch(x){return aMsg('تعذّر الاتصال، حاول مرة ثانية')}
   try{localStorage.setItem('msh-stu',tk)}catch(x){}location.replace(location.pathname+'#p-'+tk);location.reload()}
  else if(a==='out'){await FBA.signOut()}""")
R2("main.addEventListener('keydown',e=>{if(e.key==='Enter'&&AUTHV&&(e.target.id==='aPw'||e.target.id==='aEm')){e.preventDefault();authAct('in')}});",
   "main.addEventListener('keydown',e=>{if(e.key==='Enter'&&AUTHV&&(e.target.id==='aPw'||e.target.id==='aEm')){e.preventDefault();authAct('in')}if(e.key==='Enter'&&AUTHV&&(e.target.id==='sPin'||e.target.id==='sNum')){e.preventDefault();authAct('stin')}});")
# student page: wrong code message + sign-out
R2("if(!sn.exists)return pView('<div class=\"empty\"><h2>الرابط غير صالح</h2><p class=\"mut\">يمكن أن المعلم أوقف هذا الرابط. تواصل معه للحصول على رابط جديد.</p></div>');",
   "if(!sn.exists){const me=stuMe();if(me)try{localStorage.removeItem('msh-stu')}catch(x){}return pView('<div class=\"empty\"><h2>'+(me?'تغيّر رمز دخولك':'الرابط غير صالح')+'</h2><p class=\"mut\">'+(me?'اطلب الرمز الجديد من معلمك وادخل مرة ثانية.':'يمكن أن المعلم أوقف هذا الرابط. تواصل معه للحصول على رابط جديد.')+'</p><p><a class=\"btn\" href=\"'+location.pathname+'\" onclick=\"setTimeout(function(){location.reload()},50)\">صفحة الدخول</a></p></div>')}")
R2("""<div class="kpis"><div class="kpi"><b>${pctT(d.pct)}</b>نسبة الحضور</div><div class="kpi"><b>${num(d.pts||0)}</b>مجموع النقاط</div>""",
   """${stuMe()===PTOK?'<div class="acts" style="justify-content:flex-end;margin-bottom:8px"><button class="btn g s" data-stuout="1">تسجيل خروج</button></div>':''}${d.hz&&d.hz.hw?hwHTML(d.hz.hw):''}<div class="kpis"><div class="kpi"><b>${pctT(d.pct)}</b>نسبة الحضور</div><div class="kpi"><b>${num(d.pts||0)}</b>مجموع النقاط</div>${d.rk?`<div class="kpi"><b>${ar(d.rk)} من ${ar(d.rkn)}</b>الترتيب في الحلقة</div>`:''}""")
R2("return {hz:hzPortal(st),sibs,","const peers=rows.filter(x=>x.s.b===st.b&&!x.s.arch).sort((a,b)=>b.pts-a.pts),rk=peers.findIndex(x=>x.s.id===st.id)+1;\n  return {rk:rk||0,rkn:peers.length,hz:hzPortal(st),sibs,")
R2("return {juz:S0.juz,pg:S0.pg,","return {hw:hzHw(st.id),juz:S0.juz,pg:S0.pg,")
R2("function hzPortal(st){const S0=hzSum(st),E=hzEntries(st.id).slice(-8).reverse();if(!S0.ay&&!E.length)return null;","function hzPortal(st){const S0=hzSum(st),E=hzEntries(st.id).slice(-8).reverse();if(!S0.ay&&!E.length&&!hzHw(st.id))return null;")
# staff side: student account box replaces the parent-link box
R2("function portalBox(st){","""function portalBox(st){if(isFB())return stuBox(st);""")
# homework in the memorisation dialog
R2("""${hzRangeHTML('r',h.r,'المراجعة')}${gradeHTML('r',G.r,h.re,null)}""","""${hzRangeHTML('r',h.r,'المراجعة')}${gradeHTML('r',G.r,h.re,null)}<hr>${hwBlock(h,nr)}""")
R2("if(rr){v.r=rr;if(G.r)v.rg=G.r;if(cnt('re'))v.re=cnt('re')}","if(rr){v.r=rr;if(G.r)v.rg=G.r;if(cnt('re'))v.re=cnt('re')}const wn=read('w'),wv=read('v'),wx=(($('#wx')||{}).value||'').trim();if(wn||wv||wx){v.hw={};if(wn)v.hw.n=wn;if(wv)v.hw.r=wv;if(wx)v.hw.x=wx}")
R2("o.addEventListener('input',e=>{const p=(e.target.id||'')[0];if(p==='n'||p==='r')info(p)});","o.addEventListener('input',e=>{const p=(e.target.id||'')[0];if('nrwv'.includes(p)&&/^[nrwv][as]\\d$/.test(e.target.id))info(p)});")
R2("if(/^[nr]s1$/.test(id)){","if(/^[nrwv]s1$/.test(id)){")
R2("document.body.appendChild(o);info('n');info('r')}","document.body.appendChild(o);['n','r','w','v'].forEach(info);o.addEventListener('input',e=>{if(/^w[as]/.test(e.target.id||''))o._wt=1},true);o.addEventListener('change',e=>{if(/^w[as]/.test(e.target.id||''))o._wt=1},true);o._autoW=()=>{if(o._wt||h.hw)return;const r=read('n');if(!r||r[1]>QC[r[0]-1]||r[3]>QC[r[2]-1])return;const g=rngG(r);if(!g||g[1]+1>=QT)return;const st0=g[1]+1,pg=pageOf(st0),en=PST[pg-1]+PLEN[pg-1]-1,ss=bsr(QOFF,st0)+1,es=bsr(QOFF,en)+1;$('#ws1').value=ss;$('#wa1').value=ar(st0-QOFF[ss-1]+1);$('#ws2').value=es;$('#wa2').value=ar(en-QOFF[es-1]+1);info('w')};o._autoW()}")
R2("const info=p=>{const r=read(p),el=$('#'+p+'i');","const info=p=>{if(p==='n'&&o._autoW)setTimeout(o._autoW,0);const r=read(p),el=$('#'+p+'i');")
R2("const h=clone(hzOf(n,s.key)[sid]||{});let nr=h.n;if(!okR(nr)){const nx=hzNext(sid);if(nx)nr=[nx[0],nx[1],nx[0],nx[1]]}",
   "const h=clone(hzOf(n,s.key)[sid]||{});let nr=h.n;if(!okR(nr)){const hw=hzHwBefore(sid,n,s);if(hw&&okR(hw.n))nr=hw.n.slice();else{const nx=hzNext(sid);if(nx)nr=[nx[0],nx[1],nx[0],nx[1]]}}")
# show the pending homework on the teacher's row
R2("return `<div class=\"hzl\">${t}${ro?'':","{const hw=!h?hzHwBefore(st.id,n,s):null;if(hw&&(okR(hw.n)||okR(hw.r)||hw.x))t+=`<span class=\"hzc mut\"><b>الواجب:</b> ${esc([okR(hw.n)?'حفظ '+rngTxt(hw.n):'',okR(hw.r)?'مراجعة '+rngTxt(hw.r):'',hw.x||''].filter(Boolean).join(' · '))}</span>`}\n return `<div class=\"hzl\">${t}${ro?'':")

STU=r"""
/* ================= حسابات الطلاب والواجب ================= */
const stuMe=()=>{try{return localStorage.getItem('msh-stu')}catch(e){return null}};
async function stuTok(n,p){const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('mthani|'+String(+n)+'|'+String(p)));return Array.from(new Uint8Array(b)).slice(0,20).map(x=>x.toString(16).padStart(2,'0')).join('')}
function hzHw(sid){const E=hzEntries(sid).filter(e=>e.h.hw);if(!E.length)return null;const e=E[E.length-1],w=e.h.hw;return {d:fmt(e.d),n:okR(w.n)?rngTxt(w.n):'',r:okR(w.r)?rngTxt(w.r):'',x:w.x||''}}
function hzHwBefore(sid,n,s){const d0=dayDate(n,s.day);const E=hzEntries(sid).filter(e=>e.h.hw&&e.d<d0&&(e.t===TERM().id||true));return E.length?E[E.length-1].h.hw:null}
function hwHTML(w){if(!w||!(w.n||w.r||w.x))return '';return `<div class="note hwn"><div><b>الواجب للجلسة الجاية</b> <span class="mut">(من جلسة ${esc(w.d)})</span></div>${w.n?`<div>الحفظ: <b>${esc(w.n)}</b></div>`:''}${w.r?`<div>المراجعة: <b>${esc(w.r)}</b></div>`:''}${w.x?`<div>${esc(w.x)}</div>`:''}</div>`}
function hwBlock(h,nr){const hw=h.hw||{};let wn=hw.n;if(!okR(wn)&&okR(nr)){const g=rngG(nr);if(g&&g[1]+1<QT){const st0=g[1]+1,pg=pageOf(st0),en=PST[pg-1]+PLEN[pg-1]-1,ss=bsr(QOFF,st0)+1,sa=st0-QOFF[ss-1]+1,es=bsr(QOFF,en)+1,ea=en-QOFF[es-1]+1;wn=[ss,sa,es,ea]}}
 return `<div class="hzr"><b>الواجب للجلسة الجاية</b><p class="mut" style="margin:2px 0 0">يطلع للطالب في حسابه، ويطلع لك في التحضير الجاي، ويبدأ منه الحفظ تلقائياً.</p></div>${hzRangeHTML('w',okR(wn)&&(hw.n||okR(nr))?wn:null,'حفظ')}${hzRangeHTML('v',hw.r,'مراجعة')}<input type="text" id="wx" value="${esc(hw.x||'')}" placeholder="ملاحظة للطالب (اختياري)" style="width:100%;margin-top:8px">`}
function stuMsg(st){return ar('حسابك في مثاني · '+hTitle()+'\nالطالب: '+st.name+'\n')+'الرابط: '+location.origin+location.pathname+'\n'+ar('اضغط «دخول الطالب» واكتب:\nرقم الطالب: '+st.num+'\nالرمز: ')+st.pin}
function stuBox(st){let h='<h2>حساب الطالب</h2><p class="mut">الطالب يدخل برقمه ورمزه ويشوف حفظه وواجبه وحضوره ونقاطه وترتيبه. ونفس الصفحة يشوفها ولي الأمر.</p>';
 if(!st.portal||!st.num)return h+(readOnly?'<p class="mut">ما فيه حساب لهذا الطالب.</p>':'<div class="acts"><button class="btn" data-x="smake">إنشاء حساب للطالب</button></div>');
 const w=waNum(st.phone||'');
 return h+`<div class="stucard"><div><span class="mut">رقم الطالب</span><b class="lat" dir="ltr">${esc(st.num)}</b></div><div><span class="mut">الرمز</span><b class="lat" dir="ltr">${esc(st.pin||'—')}</b></div></div>
 <div class="acts" style="margin-top:8px"><button class="btn g s" data-x="scopy">نسخ بيانات الدخول</button>${w?`<a class="btn g s" style="display:inline-flex;align-items:center;text-decoration:none" href="https://wa.me/${w}?text=${encodeURIComponent(stuMsg(st))}" target="_blank" rel="noopener">إرسال لولي الأمر بالواتساب</a>`:''}${readOnly?'':'<button class="btn g s" data-x="spin">رمز جديد</button><button class="btn dg s" data-x="sstop">إيقاف الحساب</button>'}</div>`}
async function stuMake(st,quiet){if(!st.num){const mx=S.students.reduce((a,x)=>Math.max(a,+x.num||1000),1000);st.num=String(mx+1)}
 st.pin=String(100000+crypto.getRandomValues(new Uint32Array(1))[0]%900000);const old=st.portal,tk=await stuTok(st.num,st.pin);st.portal=tk;
 if(old&&old!==tk){try{await FBS.doc('portal/'+old).delete()}catch(e){}phLoad();delete PH[old]}if(!quiet){saveSt();log('حساب طالب: '+st.name);clearTimeout(pT);await portalSync()}}
function openStuCards(){const L=AS(),o=document.createElement('div');o.className='ov';const miss=()=>L.filter(x=>!x.num||!x.portal).length;
 const draw=()=>{let h=`<div class="dlg wide"><div class="phead"><div><h2 style="margin:0">حسابات الطلاب</h2><div class="mut">كل طالب يدخل برقمه ورمزه من «دخول الطالب»</div></div><button class="btn g" data-x="close">إغلاق</button></div>`;
  if(miss()&&!readOnly)h+=`<div class="note tip"><span>${ar(miss())} طالب بدون حساب.</span><button class="btn s" data-x="mkall">إنشاء الحسابات للكل</button></div>`;
  h+='<div class="acts" style="margin:8px 0"><button class="btn g s" data-x="print">كشف الحسابات (صورة / PDF)</button></div>';
  grouped(L).forEach(g=>{if(!g.items.length)return;h+=`<h3 class="sh">${esc(g.b.name)}</h3>`;g.items.forEach(st=>{h+=`<div class="al"><b style="min-width:9em">${esc(st.name)}</b><span class="lat" dir="ltr">${st.num&&st.portal?esc(st.num)+' · '+esc(st.pin||''):'—'}</span>${st.num&&st.portal?`<button class="xb" data-cp="${esc(st.id)}">نسخ</button>`:''}</div>`})});
  o.innerHTML=h+'</div>'};draw();
 o.addEventListener('click',async e=>{const t=e.target;if(t===o||t.dataset.x==='close'){o.remove();return}
  if(t.dataset.x==='mkall'&&!readOnly){t.disabled=true;t.textContent='جاري الإنشاء…';for(const st of L)if(!st.num||!st.portal)await stuMake(st,true);saveSt();log('إنشاء حسابات الطلاب');clearTimeout(pT);await portalSync();toast('تم إنشاء الحسابات');draw();return}
  if(t.dataset.x==='print'){const rows=[];grouped(L).forEach(g=>{const it=g.items.filter(x=>x.num&&x.portal);if(!it.length)return;rows.push({group:g.b.name});it.forEach(x=>rows.push({cells:[x.name,x.num,x.pin||'']}))});
   if(!rows.length){toast('ما فيه حسابات');return}openExport({title:'حسابات الطلاب',sub:hTitle()+' · الدخول من «دخول الطالب» في '+location.host,summary:[],cols:[{t:'الطالب',w:340,a:'r',b:1},{t:'رقم الطالب',w:160,b:1},{t:'الرمز',w:160,b:1}],rows},'حسابات-الطلاب');return}
  if(t.dataset.cp){const st=stu(t.dataset.cp);try{await navigator.clipboard.writeText(stuMsg(st));toast('نُسخت بيانات '+st.name)}catch(x){toast('تعذّر النسخ')}}});
 document.body.appendChild(o)}
document.addEventListener('click',e=>{if(e.target.closest('[data-stuout]')){try{localStorage.removeItem('msh-stu')}catch(x){}location.replace(location.pathname);setTimeout(()=>location.reload(),50)}});
main.addEventListener('click',e=>{if(e.target.closest('[data-stucards]')){e.preventDefault();openStuCards()}});
"""
R2("function vSettingsLite(){",STU.strip()+"\nfunction vSettingsLite(){")
# profile handlers for the student account
R2(" if(t.dataset.x==='hzrep'){expHz(st);return}",""" if(t.dataset.x==='hzrep'){expHz(st);return}
 if(t.dataset.x==='smake'&&!readOnly){t.disabled=true;await stuMake(st);drawProfile(true);toast('أُنشئ حساب الطالب');return}
 if(t.dataset.x==='spin'&&!readOnly){if(!await ask('رمز جديد لـ'+st.name+'؟ الرمز القديم ما راح يشتغل.','رمز جديد'))return;await stuMake(st);drawProfile(true);toast('تغيّر الرمز');return}
 if(t.dataset.x==='scopy'){try{await navigator.clipboard.writeText(stuMsg(st));toast('نُسخت بيانات الدخول')}catch(x){toast('تعذّر النسخ')}return}
 if(t.dataset.x==='sstop'&&!readOnly){if(!await ask('إيقاف حساب '+st.name+'؟ ما راح يقدر يدخل لين تسوي له حساب جديد.','إيقاف'))return;await portalStop(st);delete st.num;delete st.pin;saveSt();drawProfile(true);toast('أُوقف الحساب');return}""")
# students page button
R2("""let h=`<h1>الطلاب (${act.length})</h1>""","""let h=`<h1>الطلاب (${act.length})</h1>${isFB()?'<div class="acts" style="margin-top:8px"><button class="btn g s" data-stucards="1">حسابات الطلاب</button></div>':''}""")
# keep num/pin through backups
R2("pre:Array.isArray(s.pre)?","num:s.num?String(s.num):undefined,pin:s.pin?String(s.pin):undefined,pre:Array.isArray(s.pre)?")
s=s.replace("</style>",""".stuin{margin-top:16px;padding-top:12px;border-top:1px solid var(--line);display:flex;align-items:center;gap:10px;justify-content:center}
.stucard{display:flex;gap:12px;flex-wrap:wrap}.stucard>div{background:var(--card);border-radius:12px;padding:10px 16px;display:grid}.stucard b{font-size:24px;letter-spacing:2px}
.hwn{display:grid;gap:4px;border-inline-start:4px solid var(--te)}
</style>""",1)
s=s.replace("d.logo||(d.hid==='wtd'?'logo-full.png':''));","d.logo||(d.hid==='wtd'?'logo-w.png':''));").replace("هذي الصفحة خاصة بولي أمر الطالب، تتحدّث تلقائياً مع كل تحضير.","صفحة الطالب وولي أمره، تتحدّث تلقائياً مع كل تحضير.")
open(DST,'w',encoding='utf-8').write(s)
print('roles+students ok')

# ===================== part 3: plans, supervisor role, new identity =====================
s=open(DST,encoding='utf-8').read()
LINES=open('/home/claude/mushaf_lines.json',encoding='utf-8').read()
def R3(a,b,cnt=1):
    global s
    n=s.count(a)
    if n<1: raise SystemExit('MISSING3: '+a[:110])
    s=s.replace(a,b) if cnt==0 else s.replace(a,b,1)

# ---------- supervisor is a real role (sups list) ----------
R3("ROLE=(ACC.admins||[]).includes(em)?'admin':(ACC.editors||[]).includes(em)?'editor':","ROLE=(ACC.admins||[]).includes(em)?'admin':(ACC.sups||[]).includes(em)?'sup':(ACC.editors||[]).includes(em)?'editor':")
R3("if([...(d.admins||[]),...(d.editors||[]),...(d.viewers||[])].includes(e))location.reload()","if([...(d.admins||[]),...(d.sups||[]),...(d.editors||[]),...(d.viewers||[])].includes(e))location.reload()")
R3("const accRm=(A,e)=>{['admins','editors','viewers'].forEach(k=>A[k]=A[k].filter(x=>x!==e))};","const accRm=(A,e)=>{['admins','sups','editors','viewers'].forEach(k=>A[k]=(A[k]||[]).filter(x=>x!==e))};")
R3("names:Object.assign({},ACC.names||{}),hal:Object.assign({},ACC.hal||{}),title:ACC.title||''};","sups:[...(ACC.sups||[])],names:Object.assign({},ACC.names||{}),hal:Object.assign({},ACC.hal||{}),title:ACC.title||''};")
R3("const A=ACC||{},rows=[].concat((A.admins||[]).map(e=>[e,'admin']),(A.editors||[]).map(e=>[e,'editor'])","const A=ACC||{},rows=[].concat((A.admins||[]).map(e=>[e,'admin']),(A.sups||[]).map(e=>[e,'sup']),(A.editors||[]).map(e=>[e,'editor'])")
s=s.replace("const others=[].concat(A.admins||[],A.editors||[],A.viewers||[])","const others=[].concat(A.admins||[],A.sups||[],A.editors||[],A.viewers||[])")
s=s.replace("[].concat(A.admins||[],A.editors||[],A.viewers||[]).forEach(e=>m[e]={n:0,t:0,s:new Set()});","[].concat(A.admins||[],A.sups||[],A.editors||[],A.viewers||[]).forEach(e=>m[e]={n:0,t:0,s:new Set()});")
# role choices in "add member" and "approve request" selects
s=s.replace('<option value="editor">معلم</option>','<option value="sup">مشرف</option><option value="editor">معلم</option>')
# migrate: teachers without a halaqa were the old "supervisors"
R3("function afterLoad(){if(ready)return;if(loaded.cfg&&loaded.st&&loaded.wk&&loaded.bn){ready=true;autoWeeks();render();","function afterLoad(){if(ready)return;if(loaded.cfg&&loaded.st&&loaded.wk&&loaded.bn){ready=true;autoWeeks();render();if(isFB()&&ROLE==='admin')setTimeout(migrateSups,1500);")

# ---------- identity ----------
for a,b in [('#22285C','#0F3D33'),('#6FA8E6','#D9B26A'),('#438BD1','#B8893A'),('#10163a','#0F3D33')]:
    s=s.replace(a,b)
R3("--bg:#ffffff;--ink:#2a2927;--mut:#6f6b66;\n--line:#e8e5e0;--card:#f5f4f1;","--bg:#F4EFE4;--ink:#1E2723;--mut:#66665c;\n--line:#E2D8C4;--card:#FFFCF5;")
s=s.replace("--bg:#1c1b1a;--ink:#f1efe9;--mut:#aaa59d;--line:#363431;--card:#262523;","--bg:#0B1A16;--ink:#F4EFE4;--mut:#B3AD9C;--line:#2A3C35;--card:#13271F;")
s=s.replace("family=Lalezar","family=Aref+Ruqaa:wght@400;700")
s=s.replace("font:30px/1 Lalezar,","font:30px/1 \"Aref Ruqaa\",").replace("Lalezar,sans-serif","\"Aref Ruqaa\",serif").replace("c.font='52px Lalezar,'+F","c.font='bold 52px \"Aref Ruqaa\",'+F")
s=s.replace("Lalezar للعناوين","Aref Ruqaa للعناوين").replace("ألوان شعار المجمع: كحلي وأزرق","ألوان مثاني: أخضر داكن وذهبي على كريمي")
# logos & icons
R3('<link rel="apple-touch-icon" href="icon-192.png">','<link rel="apple-touch-icon" href="mathani-apple-touch-180.png">\n<link rel="icon" type="image/png" sizes="32x32" href="mathani-favicon-32.png">')
s=s.replace("logo-full-w.png","mathani-logo-dark.svg").replace("'logo-w.png'","'mathani-wordmark-light.svg'").replace('"logo-w.png"','"mathani-wordmark-light.svg"')
s=s.replace("const lu=S.cfg.logo||(HIDN()==='wtd'?'logo-full.png':'');","const lu=S.cfg.logo||(HIDN()==='wtd'?'mathani-logo.png':'');")
s=s.replace("logo-full.png","mathani-logo.svg")
s=s.replace("base+'icon-192.png'","base+'mathani-icon-192.png'").replace("base+'icon-512.png'","base+'mathani-icon-512.png'")
# header: wordmark + small complex name under it
R3("b.innerHTML=(logo?`<img src=\"${esc(logo)}\" alt=\"\">`:'')+esc(title);document.title=title;","b.innerHTML=`<img class=\"wm\" src=\"mathani-wordmark-light.svg\" alt=\"مثاني\"><span class=\"bsub\">${esc(title)}</span>`;document.title='مثاني · '+title;")
s=re.sub(r'(<div class="brand">)(.*?)(</div>)',lambda m:m.group(1)+'<img class="wm" src="mathani-wordmark-light.svg" alt="مثاني"><span class="bsub">'+TITLE+'</span>'+m.group(3),s,count=1)
for old in ['logo.png','logo-w.png','icon-192.png','icon-512.png']:
    assert ("'"+old+"'") not in s and ('"'+old+'"') not in s, old

PL=r"""
/* ================= خطة الحفظ بالأسطر (مصحف المدينة ١٥ سطر) ================= */
const MLD=__LINES__,B36='0123456789abcdefghijklmnopqrstuvwxyz';
const TL=(()=>{const n=MLD.ln.length,P=new Uint16Array(n),LN=new Uint8Array(n),G=new Uint16Array(n),W=new Uint16Array(n),S1=new Uint8Array(n),PF=new Int32Array(606);let k=0,g=0;
 for(let p=0;p<604;p++){PF[p+1]=k;const c=B36.indexOf(MLD.pc[p]);for(let j=0;j<c;j++)P[k++]=p+1}PF[605]=n;
 for(let i=0;i<n;i++){LN[i]=B36.indexOf(MLD.ln[i]);g+=B36.indexOf(MLD.lg[3*i]);G[i]=g;W[i]=B36.indexOf(MLD.lg[3*i+1])*36+B36.indexOf(MLD.lg[3*i+2]);S1[i]=bsr(QOFF,g)+1}
 return {n,P,LN,G,W,S:S1,PF}})();
const ORDU=(()=>{const o=[];for(let s=114;s>=1;s--)for(let i=0;i<TL.n;i++)if(TL.S[i]===s)o.push(i);return o})();
const ORDUI=(()=>{const a=new Int32Array(TL.n);ORDU.forEach((x,i)=>a[x]=i);return a})();
function lineAt(p,l){p=Math.max(1,Math.min(604,+p||1));for(let i=TL.PF[p];i<TL.PF[p+1];i++)if(TL.LN[i]>=(+l||1))return i;return p<604?TL.PF[p+1]:TL.n-1}
function lineEnd(i){if(i+1>=TL.n)return {g:QT-1,mid:false};const w=TL.W[i+1];return w===1?{g:TL.G[i+1]-1,mid:false}:{g:TL.G[i+1],mid:true}}
const sa=g=>{const s=bsr(QOFF,g)+1;return [s,g-QOFF[s-1]+1]};
function runsOf(L){const R=[];L.forEach(i=>{const r=R[R.length-1];if(r&&r.b===i-1)r.b=i;else R.push({a:i,b:i})});return R}
function runInfo(r){const [s1,a1]=sa(TL.G[r.a]),e=lineEnd(r.b),[s2,a2]=sa(e.g);return {p1:TL.P[r.a],l1:TL.LN[r.a],p2:TL.P[r.b],l2:TL.LN[r.b],rng:[s1,a1,s2,a2],midS:TL.W[r.a]>1,midE:e.mid,n:r.b-r.a+1}}
function runTxt(r){const x=runInfo(r);const pg=x.p1===x.p2?'ص'+ar(x.p1)+' س'+ar(x.l1)+(x.l1===x.l2?'':'–'+ar(x.l2)):'ص'+ar(x.p1)+' س'+ar(x.l1)+' إلى ص'+ar(x.p2)+' س'+ar(x.l2);
 return {pg,ay:rngTxt(x.rng)+(x.midS?' (يبدأ من وسط الآية '+ar(x.rng[1])+')':'')+(x.midE?' (ينتهي في وسط الآية '+ar(x.rng[3])+')':''),rng:x.rng,n:x.n}}
/* حدود الآيات بالأسطر: AL = سطر بداية الآية، AE = سطر نهايتها */
const AL=new Int32Array(QT),AE=new Int32Array(QT);
(()=>{const n=TL.n;for(let i=0;i<n;i++){const a=TL.W[i]===1?TL.G[i]:TL.G[i]+1,b=i+1<n?(TL.W[i+1]===1?TL.G[i+1]-1:TL.G[i+1]):QT-1;for(let g=a;g<=b&&g<QT;g++)AL[g]=i}
 for(let g=0;g<QT;g++){if(g+1>=QT){AE[g]=n-1;continue}const j=AL[g+1];AE[g]=(TL.W[j]===1&&TL.G[j]===g+1)?j-1:j}})();
const nextA=(g,up)=>{if(!up)return g+1<QT?g+1:-1;const s=bsr(QOFF,g)+1;if(g===QOFF[s-1]+QC[s-1]-1)return s>1?QOFF[s-2]:-1;return g+1};
const sqL=(i,up)=>up?ORDUI[i]:i;
/* مقطع بعدد أسطر k يبدأ من الآية g0 وينتهي عند نهاية آية: إذا السطر الأخير يقطع آية، نرجع لنهاية الآية اللي قبلها أو نكمل الآية، أيهما أقرب لعدد الأسطر */
function snapSeg(g0,k,up){const T=sqL(AL[g0],up)+k-1;let e=-1,g=g0;while(g>=0&&sqL(AE[g],up)<=T){e=g;g=nextA(g,up)}
 let end;if(g<0)end=e;else if(e<0)end=g;else if(sqL(AL[g],up)>T)end=e;else{const d1=T-sqL(AE[e],up),d2=sqL(AE[g],up)-T;end=d2<=d1?g:e}
 return {a:g0,b:end,nx:nextA(end,up)}}
function ayRuns(A,up){const R=[];let g=A[0];for(;;){const r=R[R.length-1];if(r&&r.g2===g-1)r.g2=g;else R.push({g1:g,g2:g});if(g===A[1])break;g=nextA(g,up);if(g<0)break}
 return R.map(r=>{const a=AL[r.g1],b=AE[r.g2],[s1,a1]=sa(r.g1),[s2,a2]=sa(r.g2),rng=[s1,a1,s2,a2];
  const pg=TL.P[a]===TL.P[b]?'ص'+ar(TL.P[a])+' س'+ar(TL.LN[a])+(a===b?'':'–'+ar(TL.LN[b])):'ص'+ar(TL.P[a])+' س'+ar(TL.LN[a])+' إلى ص'+ar(TL.P[b])+' س'+ar(TL.LN[b]);
  return {pg,ay:rngTxt(rng),rng,n:b-a+1}})}
function segTxt(seg){return seg.A?ayRuns(seg.A,seg.up):runsOf(seg.L).map(runTxt)}
let PCACHE={k:'',v:null};
function sessDays(){const key=Object.keys(S.all).map(k=>{const w=S.all[k]||{};return k+(w.holiday?'h':'')+JSON.stringify(w.cancel||{})+JSON.stringify(w.sched||{})}).join(';')+'|'+JSON.stringify(S.cfg.terms)+'|'+JSON.stringify(S.cfg.programs)+'|'+iso(today0())+'|'+(PCACHE.ver||0);if(PCACHE.k===key)return PCACHE.v;
 const out=new Map(),keep=ui.term;
 S.cfg.terms.forEach(t=>{ui.term=t.id;for(let n=1;n<=NW();n++)active(n).forEach(s=>{const d=dayDate(n,s.day),k=iso(d);if(!out.has(k))out.set(k,{iso:k,d,t:t.id,n,keys:[]});out.get(k).keys.push(s.key)})});
 const ct=S.cfg.terms.find(t=>t.id===S.cfg.cur)||S.cfg.terms[0];ui.term=ct.id;const endD=addD(parse(ct.start),7*NW());ui.term=keep;
 const wd=new Set();S.cfg.programs.forEach(p=>(p.days||[]).forEach(d=>wd.add(+d)));
 for(let i=0;i<420;i++){const d=addD(endD,i);if(wd.has(d.getDay())){const k=iso(d);if(!out.has(k))out.set(k,{iso:k,d,proj:1,keys:[]})}}
 const v=[...out.values()].sort((a,b)=>a.d-b.d);PCACHE={k:key,v,ver:PCACHE.ver};return v}
function absentOn(day,sid){if(!day.t)return false;let ab=false,att=false;day.keys.forEach(k=>{const w=S.all[wid(day.n,day.t)];const v=w&&w.rec&&w.rec[k]&&w.rec[k][sid];if(v==='a'||v==='e')ab=true;else if(ATT.has(v))att=true});return ab&&!att}
const plOf=sid=>(S.plans||{})[sid]||null;
const paused=(pl,d)=>(pl.pause||[]).some(x=>d>=x.from&&(!x.to||d<x.to));
const amtAt=(pl,d)=>{let n=+pl.n||5;(pl.amt||[]).slice().sort((a,b)=>a.from<b.from?-1:1).forEach(x=>{if(d>=x.from)n=+x.n||n});return Math.max(1,n)};
function tNof(st,pl){pl=pl||plOf(st.id);if(pl&&pl.tN!=null&&pl.tN!=='')return Math.max(0,+pl.tN);const c=((S.plans||{})._cfg||{}).tN||{};return c[st.b]!=null?Math.max(0,+c[st.b]):3}
function planStartG(pl){const up=pl.dir==='up';if(pl.s){const s=Math.max(1,Math.min(114,+pl.s)),a=Math.max(1,Math.min(QC[s-1],+pl.a||1));return gix(s,a)}
 const s0=lineAt(pl.p,pl.l),g0=TL.G[s0];return (TL.W[s0]===1||s0-AL[g0]<AE[g0]-s0)?g0:nextA(g0,up)}
function planStartTxt(pl){const g=planStartG(pl);if(g<0)return '';const [s,a]=sa(g),i=AL[g];return 'سورة '+QN[s-1]+' آية '+ar(a)+' (ص'+ar(TL.P[i])+' س'+ar(TL.LN[i])+')'}
function planSegs(st,extra){const pl=plOf(st.id);if(!pl||!pl.start)return [];const up=pl.dir==='up',today=iso(today0()),D=sessDays(),out=[];let after=0;
 let cur=planStartG(pl),si=0;const legacyTbl=pl.mode==='tbl'&&(pl.tbl||[]).length;
 for(const day of D){if(day.iso<pl.start||paused(pl,day.iso))continue;if(pl.abs&&day.iso<=today&&absentOn(day,st.id))continue;
  let L;if(legacyTbl){const r=(pl.tbl||[])[out.length];if(!r)break;const a=lineAt(r.p1,r.l1),b=lineAt(r.p2,r.l2);L=[];for(let i=Math.min(a,b);i<=Math.max(a,b);i++)L.push(i)}
  else{if(cur<0)break;const sq=(pl.seq||[]).filter(x=>+x>0),k=pl.mode==='seq'&&sq.length?+sq[si++%sq.length]:amtAt(pl,day.iso);const r=snapSeg(cur,k,up);out.push({iso:day.iso,d:day.d,proj:!!day.proj,A:[r.a,r.b],up});cur=r.nx;if(day.iso>today&&++after>=(extra||1))break;continue}
  out.push({iso:day.iso,d:day.d,proj:!!day.proj,L});if(day.iso>today&&++after>=(extra||1))break}
 return out}
function planAt(st,date){const segs=planSegs(st,16),k=iso(date),i=segs.findIndex(x=>x.iso===k);if(i<0)return null;const N=tNof(st);return {seg:segs[i],prev:segs.slice(Math.max(0,i-N),i),next:segs[i+1]||null,N}}
function planNow(st){const segs=planSegs(st,16),t=iso(today0());let i=segs.findIndex(x=>x.iso===t);const today=i>=0?segs[i]:null,nx=segs.find(x=>x.iso>t)||null,N=tNof(st),ti=today?i:segs.findIndex(x=>x===nx);
 return {segs,today,next:nx,N,th:today?segs.slice(Math.max(0,i-N),i):[],thNext:nx&&ti>=0?segs.slice(Math.max(0,ti-N),ti):[]}}
function segHTML(seg,lab){if(!seg)return '';const R=segTxt(seg);return `<div class="wird"><b>${lab}</b><span class="mut">${esc(fmt(seg.d))}${seg.proj?' (متوقع)':''}</span>${R.map(r=>`<div><b>${esc(r.pg)}</b> · ${esc(r.ay)} <span class="mut">(${ar(r.n)} سطر)</span></div>`).join('')}</div>`}
function thHTML(list,N){if(!N)return '';if(!list.length)return `<div class="wird th"><b>التثبيت</b> <span class="mut">ما فيه مقاطع سابقة للحين.</span></div>`;
 return `<div class="wird th"><b>التثبيت: آخر ${ar(list.length)} مقاطع</b>${list.map(x=>`<div class="mut">${esc(fmt(x.d))}: ${segTxt(x).map(r=>esc(r.pg+' · '+r.ay)).join(' + ')}</div>`).join('')}</div>`}
const canPlan=()=>isFB()&&(ROLE==='admin'||ROLE==='sup');
function planBox(st){const pl=plOf(st.id);let h='<h2>خطة الحفظ</h2>';
 if(!pl)return h+(canPlan()?'<p class="mut">ما فيه خطة لهذا الطالب.</p><div class="acts"><button class="btn" data-x="plnew">إنشاء خطة</button></div>':'<p class="mut">ما فيه خطة لهذا الطالب. ينشئها المشرف أو المدير.</p>');
 const P=planNow(st),ps=paused(pl,iso(today0()));
 h+=`<p class="mut" style="margin:0 0 6px">من ${esc(planStartTxt(pl))} · ${pl.dir==='up'?'من الناس صعوداً':'من الفاتحة نزولاً'} · ${pl.mode==='seq'&&(pl.seq||[]).length?'مقدار لكل جلسة: '+pl.seq.map(ar).join('، ')+' سطر (ويتكرر)':pl.mode==='tbl'?'جدول مخصص':amtTxt(amtAt(pl,iso(today0())),pl.unit)+' يومياً'} · يبدأ ${esc(fmt(parse(pl.start)))}${pl.abs?' · الغياب يؤخّر الخطة':''}${ps?' · <b style="color:var(--rd)">موقوفة مؤقتاً</b>':''}</p>`;
 h+=P.today?segHTML(P.today,'ورد اليوم')+thHTML(P.th,P.N):'<p class="mut">اليوم ما فيه جلسة للخطة.</p>';h+=segHTML(P.next,'ورد الجلسة الجاية');
 const up=P.segs.filter(x=>x.iso>=iso(today0())).slice(0,14);
 if(up.length)h+='<details style="margin-top:8px"><summary>جدول الأيام القادمة</summary><div class="scroll"><table><thead><tr><th>اليوم</th><th class="n">الورد</th></tr></thead><tbody>'+up.map(x=>`<tr><td>${DAYS[x.d.getDay()]} ${esc(fmt(x.d))}</td><td class="n">${segTxt(x).map(r=>esc(r.pg+' · '+r.ay)).join('<br>')}</td></tr>`).join('')+'</tbody></table></div></details>';
 if(canPlan())h+=`<div class="acts" style="margin-top:8px"><button class="btn g s" data-x="pledit">تعديل الخطة</button><button class="btn g s" data-x="plamt">تغيير المقدار من تاريخ</button><button class="btn g s" data-x="plpause">${ps?'استئناف':'إيقاف مؤقت'}</button><button class="btn dg s" data-x="pldel">حذف الخطة</button></div>`;
 return h}
function savePlan(sid,pl){PCACHE.ver=(PCACHE.ver||0)+1;S.plans=S.plans||{};if(pl){pl.by=ME||'';pl.t=Date.now();S.plans[sid]=pl}else delete S.plans[sid];
 const r=db.doc('plans/'+sid);return (pl?r.set(clone(pl)):r.delete()).then(()=>true).catch(e=>{toast(e&&e.code==='permission-denied'?'ما عندك صلاحية تعديل الخطط':'تعذّر الحفظ');return false})}
const FACES=[[4,'ربع وجه'],[5,'ثلث وجه'],[8,'نصف وجه'],[11,'ثلاثة أرباع وجه'],[15,'وجه'],[23,'وجه ونصف'],[30,'وجهان'],[38,'وجهان ونصف'],[45,'ثلاثة أوجه'],[60,'أربعة أوجه']];
const amtTxt=(n,u)=>{const f=u==='p'&&FACES.find(x=>x[0]===+n);return f?f[1]:ar(n)+' '+(+n===1?'سطر':'أسطر')};
const amtOpts=(v,u)=>{v=+v||0;let L=u==='p'?FACES.map(x=>[x[0],x[1]]):Array.from({length:60},(_,i)=>[i+1,ar(i+1)+' '+(i===0?'سطر':'أسطر')]);if(v&&!L.some(x=>x[0]===v))L.push([v,ar(v)+' أسطر']),L.sort((a,b)=>a[0]-b[0]);return L.map(x=>`<option value="${x[0]}"${x[0]===v?' selected':''}>${x[1]}</option>`).join('')};
const ayOpts=(s,a)=>Array.from({length:QC[s-1]||1},(_,i)=>`<option value="${i+1}"${i+1===+a?' selected':''}>${ar(i+1)}</option>`).join('');
const tnOpts=v=>{v=v==null||v===''?'':+v;let o='<option value="">الافتراضي</option>';for(let i=0;i<=Math.max(10,v||0);i++)o+=`<option value="${i}"${i===v?' selected':''}>${ar(i)}</option>`;return o};
function openPlan(st){const pl0=plOf(st.id)||{},pl=clone(pl0),o=document.createElement('div');o.className='ov';let touched=!!pl0.start;
 if(!pl.s){if(pl0.start){const g=planStartG(pl0);if(g>=0){const x=sa(g);pl.s=x[0];pl.a=x[1]}}else{pl.s=pl.dir==='down'?1:114;pl.a=1}}
 let seq=(pl.seq||[]).slice();if(pl.mode==='tbl'){seq=(pl.tbl||[]).map(r=>Math.abs(lineAt(r.p2,r.l2)-lineAt(r.p1,r.l1))+1);pl.mode='seq'}
 const sOpts=()=>QN.map((x,i)=>`<option value="${i+1}"${+pl.s===i+1?' selected':''}>${ar(i+1)}. ${x}</option>`).join('');
 const rowH=(n,i)=>`<div class="tbr" data-i="${i}"><span>الجلسة ${ar(i+1)}</span><select data-k="n">${amtOpts(n||pl.n||5,pl.unit)}</select><span></span><button class="xb" data-rm="${i}">✕</button></div>`;
 const draw=()=>{const mode=pl.mode||'fixed';o.innerHTML=`<div class="dlg hzd"><div class="phead"><div><h2 style="margin:0">خطة حفظ: ${esc(st.name)}</h2><div class="mut">الخطة تمشي لحالها على أيام الجلسات، وتتخطى الإجازات والأيام الملغاة. وكل ورد ينتهي عند نهاية آية.</div></div><button class="btn g" data-x="close">إغلاق</button></div>
  <div class="hzr"><b>الاتجاه</b><div class="tseg"><button class="${pl.dir!=='down'?'on':''}" data-dir="up">من الناس صعوداً</button><button class="${pl.dir==='down'?'on':''}" data-dir="down">من الفاتحة نزولاً</button></div></div>
  <div class="hzr"><b>البداية</b><div class="pgrid" style="grid-template-columns:2fr 1fr"><label>السورة<select id="plS">${sOpts()}</select></label><label>الآية<select id="plAy">${ayOpts(+pl.s||1,pl.a||1)}</select></label></div><div class="mut" id="plI"></div></div>
  <div class="hzr"><b>مقدار التسميع</b><div class="tseg"><button class="${pl.unit!=='p'?'on':''}" data-unit="l">بالأسطر</button><button class="${pl.unit==='p'?'on':''}" data-unit="p">بالأوجه</button></div><div class="tseg" style="margin-top:8px"><button class="${mode!=='seq'?'on':''}" data-mode="fixed">نفس العدد كل جلسة</button><button class="${mode==='seq'?'on':''}" data-mode="seq">عدد مختلف لكل جلسة</button></div>
   ${mode!=='seq'?`<label class="af" style="margin-top:8px">المقدار في كل جلسة<select id="plN">${amtOpts(pl.n||5,pl.unit)}</select></label>`:`<div id="tbl">${seq.map(rowH).join('')}</div><div class="acts" style="margin-top:6px"><button class="btn g s" data-x="addrow">+ جلسة</button></div><p class="mut">الجلسات بالترتيب، ولما يخلص الجدول يرجع يتكرر من أوله.</p>`}
   <p class="mut">الوجه ١٥ سطراً (ربع الوجه ٤ أسطر تقريباً). المقدار يحدد كمية الورد بس، والورد يوقف عند نهاية الآية الأقرب لهذا العدد.</p></div>
  <div class="hzr"><b>تاريخ البدء</b>${hpick('plD',pl.start?parse(pl.start):today0(),'')}</div>
  <label class="chk" style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" id="plA"${pl.abs?' checked':''}> غياب الطالب يؤخّر خطته (الافتراضي: ما تتأخر)</label>
  <label class="af" style="margin-top:8px">عدد مقاطع التثبيت لهذا الطالب (الافتراضي للحلقة: ${ar(tNof(st,{}))})<select id="plT">${tnOpts(pl.tN)}</select></label>
  <div class="aerr" id="plE"></div><div class="acts" style="margin-top:12px"><button class="btn" data-x="save">حفظ الخطة</button></div></div>`;info()};
 const numv=id=>{const v=parseInt(toL(($('#'+id)||{}).value||''),10);return isNaN(v)?null:v};
 const syncSeq=()=>{o.querySelectorAll('.tbr').forEach(r=>{const v=parseInt(toL(r.querySelector('select').value),10);seq[+r.dataset.i]=isNaN(v)?'':v})};
 const info=()=>{const el=$('#plI');if(!el)return;const s=+(($('#plS')||{}).value||0),a=numv('plAy');if(!s)return;if(!a||a<1||a>QC[s-1]){el.textContent='سورة '+QN[s-1]+' آياتها من ١ إلى '+ar(QC[s-1]);return}el.textContent=planStartTxt({s,a})};
 o.addEventListener('input',e=>{if(e.target.id==='plAy'){touched=true;info()}});
 o.addEventListener('change',e=>{if(e.target.id==='plS'){touched=true;$('#plAy').innerHTML=ayOpts(+e.target.value,1);info()}if(e.target.id==='plAy'){touched=true;info()}});
 o.addEventListener('click',async e=>{const t=e.target;if(t===o||t.dataset.x==='close'){o.remove();return}
  const keepF=()=>{pl.s=+(($('#plS')||{}).value||pl.s);pl.a=numv('plAy')||pl.a;if($('#plN'))pl.n=numv('plN')||pl.n;pl.abs=$('#plA').checked;pl.tN=$('#plT').value.trim()===''?null:numv('plT');try{pl.start=iso(readH('plD'))}catch(x){}if($('#tbl'))syncSeq()};
  if(t.dataset.unit){keepF();pl.unit=t.dataset.unit;if(pl.unit==='p'){const near=n=>FACES.reduce((a,x)=>Math.abs(x[0]-n)<Math.abs(a[0]-n)?x:a)[0];pl.n=near(pl.n||5);seq=seq.map(n=>n?near(+n):n)}draw();return}
  if(t.dataset.dir){keepF();pl.dir=t.dataset.dir;if(!touched){pl.s=pl.dir==='down'?1:114;pl.a=1}draw();return}
  if(t.dataset.mode){keepF();pl.mode=t.dataset.mode;if(pl.mode==='seq'&&!seq.length)seq.push(pl.n||5,pl.n||5);draw();return}
  if(t.dataset.x==='addrow'){keepF();seq.push(seq[seq.length-1]||pl.n||5);draw();return}
  if(t.dataset.rm!=null){keepF();seq.splice(+t.dataset.rm,1);draw();return}
  if(t.dataset.x==='save'){keepF();const err=m=>{$('#plE').textContent=m};if(!pl.s||pl.s<1||pl.s>114)return err('اختر السورة');if(!pl.a||pl.a<1||pl.a>QC[pl.s-1])return err('رقم الآية من ١ إلى '+ar(QC[pl.s-1]));
   if((pl.mode||'fixed')!=='seq'&&(!pl.n||pl.n<1||pl.n>60))return err('عدد الأسطر من ١ إلى ٦٠');
   if(pl.mode==='seq'){const ok=seq.filter(n=>+n>0);if(!ok.length)return err('أضف جلسة واحدة على الأقل');if(ok.some(n=>n>60))return err('عدد الأسطر من ١ إلى ٦٠');pl.seq=ok}else{delete pl.seq;pl.mode='fixed'}
   delete pl.tbl;const g=gix(pl.s,pl.a);pl.p=TL.P[AL[g]];pl.l=TL.LN[AL[g]];
   if(!pl.start)return err('حدد تاريخ البدء');pl.dir=pl.dir||'up';pl.sid=st.id;if(pl.tN==null)delete pl.tN;
   t.disabled=true;if(await savePlan(st.id,pl)){log((pl0.start?'تعديل':'إنشاء')+' خطة حفظ للطالب '+st.name);toast('تم حفظ الخطة');o.remove();drawProfile(true);render()}else t.disabled=false}});
 draw();document.body.appendChild(o);info()}
function openPlanAmt(st){const pl=clone(plOf(st.id)||{});if(!pl.start)return;const o=document.createElement('div');o.className='ov';
 o.innerHTML=`<div class="dlg"><div class="phead"><h2 style="margin:0">تغيير المقدار من تاريخ</h2><button class="btn g" data-x="close">إغلاق</button></div><p class="mut">الأيام اللي قبل التاريخ تبقى مثل ما هي.</p>
  <label class="af">من تاريخ${hpick('paD',today0(),'')}</label><div class="tseg" style="margin-bottom:8px"><button class="${pl.unit!=='p'?'on':''}" data-unit="l">بالأسطر</button><button class="${pl.unit==='p'?'on':''}" data-unit="p">بالأوجه</button></div><label class="af">المقدار يومياً<select id="paN">${amtOpts(amtAt(pl,iso(today0())),pl.unit)}</select></label>
  ${(pl.amt||[]).length?'<p class="mut">تغييرات سابقة: '+pl.amt.map(x=>esc(fmt(parse(x.from)))+' ← '+amtTxt(x.n,pl.unit)).join('، ')+'</p>':''}<div class="acts"><button class="btn" data-x="save">حفظ</button></div></div>`;
 o.addEventListener('click',async e=>{const t=e.target;if(t===o||t.dataset.x==='close'){o.remove();return}if(t.dataset.unit){pl.unit=t.dataset.unit;o.querySelectorAll('[data-unit]').forEach(b=>b.classList.toggle('on',b.dataset.unit===pl.unit));$('#paN').innerHTML=amtOpts(parseInt($('#paN').value,10)||5,pl.unit);if(pl.unit==='p'){const v=parseInt($('#paN').value,10);$('#paN').value=String(FACES.reduce((a,x)=>Math.abs(x[0]-v)<Math.abs(a[0]-v)?x:a)[0])}return}if(t.dataset.x!=='save')return;const n=parseInt(toL($('#paN').value),10);if(!n||n<1||n>60){toast('اختر المقدار');return}
  const f=iso(readH('paD'));if(pl.mode==='tbl'||pl.mode==='seq'){toast('الخطة فيها مقدار مختلف لكل جلسة، عدّل الجدول من «تعديل الخطة»');return}pl.amt=(pl.amt||[]).filter(x=>x.from!==f).concat({from:f,n});if(await savePlan(st.id,pl)){log('تغيير مقدار خطة '+st.name+' إلى '+amtTxt(n,pl.unit)+' من '+f);o.remove();drawProfile(true);render()}});
 document.body.appendChild(o)}
async function migrateSups(){if(ROLE!=='admin'||!ACC||migrateSups.done)return;migrateSups.done=1;const hal=ACC.hal||{},mv=(ACC.editors||[]).filter(e=>!(hal[e]||[]).length);if(!mv.length)return;
 await accSave(A=>{mv.forEach(e=>{accRm(A,e);A.sups.push(e)})},'تحويل '+mv.length+' إلى صلاحية مشرف')}
function tNBox(){if(!canPlan())return '';const c=((S.plans||{})._cfg||{}).tN||{};
 return `<details class="edit" style="margin-top:10px"><summary>مقاطع التثبيت الافتراضية لكل حلقة</summary><p class="mut">التثبيت يُحسب من آخر عدد من مقاطع الحفظ في الخطة. تقدر تغيّره لطالب معيّن من خطته.</p>${S.cfg.batches.map(b=>`<div class="srow trow"><span>${esc(b.name)}</span><input type="text" inputmode="numeric" data-tn="${esc(b.id)}" value="${ar(c[b.id]!=null?c[b.id]:3)}" style="max-width:90px"><span></span></div>`).join('')}</details>`}
main.addEventListener('change',async e=>{const t=e.target;if(!t.dataset.tn||!canPlan())return;const v=parseInt(toL(t.value),10);if(isNaN(v)||v<0||v>30){toast('من ٠ إلى ٣٠');return}
 const c=clone((S.plans||{})._cfg||{});c.tN=c.tN||{};c.tN[t.dataset.tn]=v;PCACHE.ver=(PCACHE.ver||0)+1;S.plans._cfg=c;try{await db.doc('plans/_cfg').set(c);toast('تم')}catch(x){toast('ما عندك صلاحية')}});
function planPortal(st){const pl=plOf(st.id);if(!pl)return null;const segs=planSegs(st,15),t=iso(today0()),N=tNof(st);let i0=segs.findIndex(x=>x.iso>=t);if(i0<0)return {rows:[]};
 return {rows:segs.slice(i0,i0+15).map((x,k)=>{const i=i0+k,th=segs.slice(Math.max(0,i-N),i);return {iso:x.iso,d:fmt(x.d),dw:DAYS[x.d.getDay()],w:segTxt(x).map(r=>r.pg+' · '+r.ay),th:th.map(y=>segTxt(y).map(r=>r.pg+' · '+r.ay).join(' + '))}}),paused:paused(pl,t)}}
function planPortalHTML(z){if(!z||!(z.rows||[]).length)return '';const t=iso(today0()),R=z.rows.filter(x=>x.iso>=t);if(!R.length)return '';const td=R[0].iso===t?R[0]:null,nx=td?R[1]:R[0];
 const box=(x,lab)=>x?`<div class="wird"><b>${lab}</b><span class="mut">${esc(x.dw)} ${esc(x.d)}</span>${x.w.map(w=>`<div><b>${esc(w)}</b></div>`).join('')}</div>`:'';
 let h='<h2>خطة الحفظ</h2>'+(z.paused?'<p class="mut">الخطة موقوفة مؤقتاً.</p>':'')+box(td,'ورد اليوم')+(td&&td.th.length?`<div class="wird th"><b>التثبيت: آخر ${ar(td.th.length)} مقاطع</b>${td.th.map(x=>`<div class="mut">${esc(x)}</div>`).join('')}</div>`:'')+box(nx,'ورد الجلسة الجاية');
 return h+'<details><summary>جدول الأيام القادمة</summary><div class="scroll"><table><tbody>'+R.map(x=>`<tr><td>${esc(x.dw)} ${esc(x.d)}</td><td class="n">${x.w.map(esc).join('<br>')}</td></tr>`).join('')+'</tbody></table></div></details>'}
function hzTxt(h,k){return [h[k]].concat(h[k+'2']||[]).filter(okR).map(rngTxt).join(' + ')}
"""
PL=PL.replace('__LINES__',LINES)
R3("function vSettingsLite(){",PL.strip()+"\nfunction vSettingsLite(){")
# plans: data subscription + backups
R3(" db.doc('app/trash').onSnapshot("," db.collection('plans').onSnapshot(q=>{const o={};q.docs.forEach(d=>o[d.id]=d.data());S.plans=o;PCACHE.ver=(PCACHE.ver||0)+1;if(ready)render()},()=>{});\n db.doc('app/trash').onSnapshot(")
R3("const data=JSON.stringify({cfg:S.cfg,students:S.students,all:S.all,bonus:S.bonus,cases:S.cases||{}})","const data=JSON.stringify({cfg:S.cfg,students:S.students,all:S.all,bonus:S.bonus,cases:S.cases||{},plans:S.plans||{}})")
R3("function applyRestore(v){","function applyRestore(v){if(v.plans&&typeof v.plans==='object'&&isFB()&&canPlan()){Object.keys(v.plans).forEach(k=>{db.doc('plans/'+k).set(v.plans[k]).catch(()=>{})});S.plans=v.plans}")
# multi-range memorisation (n2/r2) in stats, coverage, display
R3("o.np+=rngPages(hz.n);o.rpg+=rngPages(hz.r);","o.np+=rngPages(hz.n)+(hz.n2||[]).reduce((a,r)=>a+rngPages(r),0);o.rpg+=rngPages(hz.r)+(hz.r2||[]).reduce((a,r)=>a+rngPages(r),0);")
R3("hzEntries(st.id).forEach(e=>{const g=rngG(e.h.n);if(g&&e.h.ng!=='1')m.fill(1,g[0],g[1]+1)});","hzEntries(st.id).forEach(e=>{if(e.h.ng==='1')return;[e.h.n].concat(e.h.n2||[]).forEach(r=>{const g=rngG(r);if(g)m.fill(1,g[0],g[1]+1)})});")
R3("<b>حفظ:</b> ${esc(rngTxt(h.n))}","<b>حفظ:</b> ${esc(hzTxt(h,'n'))}")
R3("<b>مراجعة:</b> ${esc(rngTxt(h.r))}","<b>مراجعة:</b> ${esc(hzTxt(h,'r'))}")
R3("<td class=\"n\">${esc(rngTxt(e.h.n))||'—'}</td>","<td class=\"n\">${esc(hzTxt(e.h,'n'))||'—'}</td>")
R3("<td class=\"n\">${esc(rngTxt(e.h.r))||'—'}${e.h.rg?","<td class=\"n\">${esc(hzTxt(e.h,'r'))||'—'}${e.h.rg?")
R3("last:E.map(e=>({d:fmt(e.d),n:rngTxt(e.h.n),g:e.h.ng||'',r:rngTxt(e.h.r),","last:E.map(e=>({d:fmt(e.d),n:hzTxt(e.h,'n'),g:e.h.ng||'',r:hzTxt(e.h,'r'),")
# take view: show the plan's wird under the student
R3("function hzLine(n,s,st,k){if(!ATT.has(k))return '';const h=hzOf(n,s.key)[st.id];const ro=readOnly||isLocked(n);\n let t='';",
   "function hzLine(n,s,st,k){if(!ATT.has(k))return '';const h=hzOf(n,s.key)[st.id];const ro=readOnly||isLocked(n);\n let t='';if(!h&&plOf(st.id)){const P=planAt(st,dayDate(n,s.day));if(P)t+=`<span class=\"hzc\"><b>ورد الخطة:</b> ${esc(segTxt(P.seg).map(r=>r.pg+' · '+r.ay).join(' + '))}${P.prev.length?' · <span class=\"mut\">تثبيت '+ar(P.prev.length)+' مقاطع</span>':''}</span>`}")
# memorisation dialog: prefill from the plan, keep extra runs, show the plan
R3("const h=clone(hzOf(n,s.key)[sid]||{});let nr=h.n;if(!okR(nr)){const hw=hzHwBefore(sid,n,s);",
   "const h=clone(hzOf(n,s.key)[sid]||{});const PA=plOf(sid)?planAt(st,dayDate(n,s.day)):null;let n2=h.n2||null,r2=h.r2||null,rPre=null;\n if(PA&&!okR(h.n)){const R=segTxt(PA.seg);h.n=R[0].rng;if(R.length>1)n2=R.slice(1).map(r=>r.rng)}\n if(PA&&!okR(h.r)&&PA.prev.length){const RR=[];PA.prev.forEach(x=>segTxt(x).forEach(r=>RR.push(r.rng)));h.r=RR[0];if(RR.length>1)r2=RR.slice(1)}\n let nr=h.n;if(!okR(nr)){const hw=hzHwBefore(sid,n,s);")
R3("${hzRangeHTML('n',nr,'الحفظ الجديد')}","${PA?segHTML(PA.seg,'ورد الخطة اليوم')+thHTML(PA.prev,PA.N):''}${hzRangeHTML('n',nr,'الحفظ الجديد')}<div class=\"mut\" id=\"n2i\">${n2?'ويشمل أيضاً: '+esc(n2.map(rngTxt).join(' + ')):''}</div>")
R3("${hzRangeHTML('r',h.r,'المراجعة')}","${hzRangeHTML('r',h.r,'المراجعة')}<div class=\"mut\">${r2?'ويشمل أيضاً: '+esc(r2.map(rngTxt).join(' + ')):''}</div>")
R3("if(rr){v.r=rr;if(G.r)v.rg=G.r;if(cnt('re'))v.re=cnt('re')}","if(nr2&&n2)v.n2=n2;if(rr){v.r=rr;if(G.r)v.rg=G.r;if(cnt('re'))v.re=cnt('re')}if(rr&&r2)v.r2=r2;")
# homework defaults from the plan's next day
R3("function hwBlock(h,nr){const hw=h.hw||{};let wn=hw.n;","function hwBlock(h,nr,PA){const hw=h.hw||{};let wn=hw.n;if(!okR(wn)&&PA&&PA.next){wn=segTxt(PA.next)[0].rng;return `<div class=\"hzr\"><b>الواجب للجلسة الجاية</b><p class=\"mut\" style=\"margin:2px 0 0\">من الخطة تلقائياً: ${esc(segTxt(PA.next).map(r=>r.pg+' · '+r.ay).join(' + '))}</p></div>${hzRangeHTML('w',wn,'حفظ')}${hzRangeHTML('v',hw.r,'مراجعة')}<input type=\"text\" id=\"wx\" value=\"${esc(hw.x||'')}\" placeholder=\"ملاحظة للطالب (اختياري)\" style=\"width:100%;margin-top:8px\">`}")
R3("<hr>${hwBlock(h,nr)}","<hr>${hwBlock(h,nr,PA)}")
R3("o._autoW=()=>{if(o._wt||h.hw)return;","o._autoW=()=>{if(o._wt||h.hw||(PA&&PA.next))return;")
# profile, portal, students page
R3("${hzProfile(st)}${portalBox(st)}","${planBox(st)}${hzProfile(st)}${portalBox(st)}")
R3(" if(t.dataset.x==='hzrep'){expHz(st);return}",""" if(t.dataset.x==='hzrep'){expHz(st);return}
 if((t.dataset.x==='plnew'||t.dataset.x==='pledit')&&canPlan()){openPlan(st);return}
 if(t.dataset.x==='plamt'&&canPlan()){openPlanAmt(st);return}
 if(t.dataset.x==='plpause'&&canPlan()){const pl=clone(plOf(st.id)),d=iso(today0());pl.pause=pl.pause||[];const op=pl.pause.find(x=>!x.to||x.to>d&&x.from<=d);if(op){op.to=d;if(op.to<=op.from)pl.pause=pl.pause.filter(x=>x!==op)}else pl.pause.push({from:d});if(await savePlan(st.id,pl)){log((op?'استئناف':'إيقاف مؤقت')+' خطة '+st.name);drawProfile(true);render()}return}
 if(t.dataset.x==='pldel'&&canPlan()){if(!await ask('حذف خطة '+st.name+'؟ الحفظ المسجّل ما يتأثر.','حذف'))return;if(await savePlan(st.id,null)){log('حذف خطة '+st.name);drawProfile(true);render()}return}""")
R3("return {rk:rk||0,rkn:peers.length,hz:hzPortal(st),","return {pl:planPortal(st),rk:rk||0,rkn:peers.length,hz:hzPortal(st),")
R3("${d.hz?hzPortalHTML(d.hz):''}","${d.pl?planPortalHTML(d.pl):''}${d.hz?hzPortalHTML(d.hz):''}")
R3("""${isFB()?'<div class="acts" style="margin-top:8px"><button class="btn g s" data-stucards="1">حسابات الطلاب</button></div>':''}""","""${isFB()?'<div class="acts" style="margin-top:8px"><button class="btn g s" data-stucards="1">حسابات الطلاب</button></div>':''}${tNBox()}""")
# help
R3("['حلقة كل معلم',","['خطة الحفظ','المشرف أو المدير يفتح ملف الطالب ثم «إنشاء خطة»: نقطة البداية بالصفحة والسطر، والاتجاه، وعدد الأسطر أو جدول، وتاريخ البدء. الخطة تمشي لحالها على أيام الجلسات وتتخطى الإجازات، ويطلع ورد اليوم والتثبيت معبّأ في نافذة الحفظ.'],\n ['حلقة كل معلم',")
s=s.replace("</style>",""".brand{flex-direction:column;align-items:flex-start!important;gap:2px!important}.brand .wm{height:46px;width:auto}.brand .bsub{font:500 12.5px/1.2 "IBM Plex Sans Arabic",sans-serif;color:#E9DCC0;opacity:.95}
h1,.qname{font-family:"Aref Ruqaa","IBM Plex Sans Arabic",serif!important;font-weight:700}
.alogo{height:170px!important}
.wird{background:var(--card);border:1px solid var(--line);border-inline-start:4px solid var(--te);border-radius:12px;padding:8px 12px;margin:8px 0;display:grid;gap:3px}.wird.th{border-inline-start-color:var(--ye)}
.pgrid{display:grid;grid-template-columns:90px 90px minmax(0,1fr);gap:8px;margin-top:6px}.pgrid label{display:grid;gap:3px;font-size:13px}
.tbr{display:grid;grid-template-columns:auto 90px auto auto;justify-content:start;gap:4px;align-items:center;margin-top:4px}.tbr input{min-height:38px!important;text-align:center}
.btn{--btnbg:var(--sel)}
</style>""",1)
R3("async function flush(path){","function flushAll(){Object.keys(Q).forEach(p=>{const q=Q[p];if(q&&q.dirty){clearTimeout(q.t);flush(p)}})}\nwindow.addEventListener('pagehide',()=>{try{flushAll()}catch(e){}});document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')try{flushAll()}catch(e){}});\nasync function flush(path){")
# مسمى «الجلسة» -> أسماء الأيام
R("function sessions(n){","const GENP=p=>/^(ال)?جلسة$/.test(String(p.name||'').trim());\nfunction sessions(n){")
R("pname:p.name,","pname:GENP(p)?DAYS[d]:p.name,gen:GENP(p),")
R("const sessLabel=(n,s)=>s.pname+' '+DAYS[s.day]+' '","const sessLabel=(n,s)=>(s.gen?'':s.pname+' ')+DAYS[s.day]+' '")
R("<small>${DAYS[s.day]} ${fmt(dayDate(n,s.day))} ·","<small>${s.gen?'':DAYS[s.day]+' '}${fmt(dayDate(n,s.day))} ·")
R("${esc(s.pname)} · ${DAYS[s.day]}","${s.gen?'':esc(s.pname)+' · '}${DAYS[s.day]}",0)
R("l:s.pname+' · '+DAYS[s.day]","l:(s.gen?'':s.pname+' · ')+DAYS[s.day]")
R("it.push([s.pname,s.day,","it.push([s.gen?'':s.pname,s.day,")
R("${esc(x.s.pname)} ${DAYS[x.s.day]} ${fmt(x.d)}","${x.s.gen?'':esc(x.s.pname)+' '}${DAYS[x.s.day]} ${fmt(x.d)}")
R("${esc(s.pname)} ${DAYS[s.day]}: ${s.cx","${s.gen?'':esc(s.pname)+' '}${DAYS[s.day]}: ${s.cx")
R("'- '+x.s.pname+' يوم '+DAYS[x.s.day]","'- '+(x.s.gen?'':x.s.pname+' ')+'يوم '+DAYS[x.s.day]")
R("عن '+s.pname+' يوم '+DAYS[s.day]","عن '+(s.gen?'':s.pname+' ')+'يوم '+DAYS[s.day]")
R("${esc(p)} ${DAYS[dy]||''}","${p?esc(p)+' ':''}${DAYS[dy]||''}")
R("segHTML(P.next,'ورد الجلسة الجاية')","segHTML(P.next,P.next?'ورد يوم '+DAYS[P.next.d.getDay()]:'')")
R("box(nx,'ورد الجلسة الجاية')","box(nx,nx?'ورد يوم '+nx.dw:'')")
for a,b in [("ثم جلسات ثم الحلقات","ثم أيام ثم الحلقات"),("</b>جلسة مسجّلة</div>","</b>يوم مسجّل</div>"),("meet:'جلسة مع الطالب'","meet:'لقاء مع الطالب'"),
 ("حضّر أول جلسة من","حضّر أول يوم من"),("<div>جلسة اليوم ما تحضّرت للحين:","<div>تحضير اليوم ما تسجّل للحين:"),("جلسات فاتت بدون تحضير:","أيام فاتت بدون تحضير:"),
 ("ثم الجلسة، واضغط","ثم اليوم، واضغط"),("لجلسة وحدة","ليوم واحد"),("أيام الجلسات","أيام الحضور"),("ملاحظة الجلسة","ملاحظة اليوم"),("ملاحظة جلسة: ","ملاحظة يوم: "),
 ("+' جلسة'","+' يوم'"),("جلسات حضّرها","أيام حضّرها"),("الواجب للجلسة الجاية","الواجب لليوم الجاي"),("(من جلسة ","(من يوم "),("مقدار لكل جلسة","مقدار لكل يوم"),
 ("اليوم ما فيه جلسة للخطة","اليوم ما فيه ورد للخطة"),("<span>الجلسة ${ar(i+1)}</span>","<span>اليوم ${ar(i+1)}</span>"),("نفس العدد كل جلسة","نفس العدد كل يوم"),
 ("عدد مختلف لكل جلسة","عدد مختلف لكل يوم"),("في كل جلسة<","في كل يوم<"),("+ جلسة</button>","+ يوم</button>"),('<p class="mut">الجلسات بالترتيب','<p class="mut">الأيام بالترتيب'),
 ("أضف جلسة واحدة على الأقل","أضف يوماً واحداً على الأقل"),("لكل جلسة، عدّل","لكل يوم، عدّل"),("٣ جلسات مسجّلة","٣ أيام مسجّلة"),("لا جلسات<","لا أيام<"),
 ("ملاحظة على هذه الجلسة","ملاحظة على هذا اليوم"),("نقاط إضافية لهذه الجلسة","نقاط إضافية لهذا اليوم"),("غائبون في هذه الجلسة","غائبون في هذا اليوم"),
 ("لا توجد جلسات في هذا الأسبوع","لا توجد أيام حضور في هذا الأسبوع"),("{t:'الجلسات '+ss.length}","{t:'الأيام '+ss.length}"),("مسح تحضير هذه الجلسة؟","مسح تحضير هذا اليوم؟")]:
    R(a,b,0)
# حجم الخط: سلّم واحد أكبر في كل الموقع
_FS={11:16,12:16,12.5:16,13:16,13.5:16,14:16,14.5:16,15:17,16:18,17:19,18:20,19:21,20:22,24:26,26:28,30:32}
def _fs(m):
    v=float(m.group(2));v=int(v) if v==int(v) else v
    return m.group(1)+str(_FS.get(v,v))+'px'
s=re.sub(r'(font-size:\s*)([\d.]+)px',_fs,s)
s=re.sub(r'((?<![-\w.])font:(?:\d{3}\s+|bold\s+)?)([\d.]+)px',_fs,s)
# الخط: رقعة (Aref Ruqaa) للعناوين والشعار فقط. النصوص والأزرار والجداول بـ IBM Plex Sans Arabic لأن الرقعة
# تطلّع الكلمات فوق وتحت في الجمل الطويلة وتقل وضوحاً في الأحجام الصغيرة.
s=s.replace("document.fonts.load('52px Lalezar')","document.fonts.load('700 52px \"Aref Ruqaa\"')")
s=s.replace("Lalezar,","\"Aref Ruqaa\",")
s=s.replace("وللنص","وIBM Plex Sans Arabic للنص")
s=s.replace("--mut:#66665c","--mut:#4d4e45")
assert 'Lalezar' not in s and 'family=IBM+Plex+Sans+Arabic' in s and 'family=Aref+Ruqaa' in s
# إصلاح «الالأولى»: حذف كلمة «حلقة» مع «ال» التعريف إن وُجدت
R("batchName(r.s.b).replace('حلقة ','')","batchName(r.s.b).replace(/^(ال)?حلقة /,'')")
# تدقيق: النسخة الاحتياطية المحلية كانت تنسى خطط الحفظ
R("JSON.stringify({cfg:S.cfg,students:S.students,all:S.all,bonus:S.bonus,cases:S.cases||{}},null,1)","JSON.stringify({cfg:S.cfg,students:S.students,all:S.all,bonus:S.bonus,cases:S.cases||{},plans:S.plans||{}},null,1)")
# تدقيق: رمز دخول الطالب ٨ أرقام بدل ٦ (يصعّب التخمين المباشر على بوابة الطالب)
R("st.pin=String(100000+crypto.getRandomValues(new Uint32Array(1))[0]%900000)","st.pin=String(10000000+crypto.getRandomValues(new Uint32Array(1))[0]%90000000)")
# تدقيق إملائي ونحوي بسيط
R("المحذوفة تبقى هنا ٣٠ يوم.","المحذوفة تبقى هنا ٣٠ يوماً.")
R("«المحذوفات» ٣٠ يوم تقدر ترجعه منها","«المحذوفات» ٣٠ يوماً تقدر ترجعه منها")
R("نشاط المعلمين (آخر ١٤ يوم)","نشاط المعلمين (آخر ١٤ يوماً)")
R("ترسلها للإدارة أو الجهة المعلمة.","ترسلها للإدارة أو الجهة المعنية.")
R("يمكن أن المعلم أوقف هذا الرابط.","ربما أوقف المعلم هذا الرابط.")
# قرارات التدقيق: SRI للمكتبات الخارجية، انتهاء الدعوات بعد ٧ أيام، وأهداف لمس أكبر للروابط النصية
R("s.src=src;s.onload=res;","s.src=src;const _I={'https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js':'sha384-vtjasyidUo0kW94K5MXDXntzOJpQgBKXmE7e2Ga4LG0skTTLeBi97eFAXsqewJjw','https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js':'sha384-JcnsjUPPylna1s1fvi1u12X5qjY5OL56iySh75FdtrwhO/SWXgMjoVqcKyIIWOLk'};if(_I[src]){s.integrity=_I[src];s.crossOrigin='anonymous'}s.onload=res;")
R("set({role,by:ME,t:Date.now()})","set({role,by:ME,t:Date.now(),exp:Date.now()+7*864e5})")
R("if(iv.exists){INVD=iv.data();return authView('invite')}","if(iv.exists&&!(iv.data().exp&&iv.data().exp<Date.now())){INVD=iv.data();return authView('invite')}")
R("احذف الرابط إذا ما عاد تحتاجه.","احذف الرابط إذا ما عاد تحتاجه، وينتهي تلقائياً بعد ٧ أيام.")
R(".lnk{background:none;border:0;padding:0;",".lnk{background:none;border:0;padding:5px 0;margin:-5px 0;")
# زر تثبيت التطبيق: أيقونة ظاهرة دائماً (تختفي إذا كان الموقع مثبّتاً)، وتعليمات عند عدم توفّر نافذة التثبيت
R("<button id=\"inst\" hidden>تثبيت كتطبيق</button>","<button id=\"inst\" type=\"button\" onclick=\"instClick()\" aria-label=\"تثبيت التطبيق\" title=\"تثبيت التطبيق\"><svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 3v12\"/><path d=\"m7 10 5 5 5-5\"/><path d=\"M5 21h14\"/></svg><span>تثبيت</span></button>")
R("/* ---------- start ---------- */","/* ---------- start ---------- */\nwindow.instClick=async()=>{const p=window.__dp;if(p){window.__dp=null;try{await p.prompt()}catch(x){}return}const ios=/iPhone|iPad|iPod/i.test(navigator.userAgent);toast(ios?'على آيفون: اضغط زر المشاركة ثم «إضافة إلى الشاشة الرئيسية»':'من قائمة المتصفح اختر «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية»')};")
R("dp=e;const b=$('#inst');b.hidden=false;b.onclick=async()=>{b.hidden=true;try{await dp.prompt()}catch(x){}dp=null}});","window.__dp=e;dp=e;});if(matchMedia('(display-mode: standalone)').matches||navigator.standalone)$('#inst').hidden=true;")
R("#inst{background:var(--ye);color:var(--dk);border:0;border-radius:10px;min-height:40px;padding:6px 12px;font-weight:700;cursor:pointer}","#inst{background:var(--ye);color:var(--dk);border:0;border-radius:10px;min-height:40px;min-width:40px;padding:6px 10px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:6px;justify-content:center}#inst[hidden]{display:none}")
# التقاط حدث التثبيت مبكراً في رأس الصفحة (قبل أي كود آخر)
R("<head>","<head><script>window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();window.__dp=e;var b=document.getElementById('inst');if(b)b.hidden=false});window.addEventListener('appinstalled',function(){window.__dp=null;var b=document.getElementById('inst');if(b)b.hidden=true})</script>")
# ---------- التسجيل اليومي: عدد الآيات من قائمة ----------
R("""function hzRangeHTML(p,r,lab){r=okR(r)?r:null;""","""const aSel=(id,sn,v)=>`<select id="${id}" data-s="${sn}" aria-label="رقم الآية"><option value="">آية</option>${Array.from({length:QC[sn-1]||1},(_,i)=>`<option value="${ar(i+1)}"${+v===i+1?' selected':''}>${ar(i+1)}</option>`).join('')}</select>`;
function hzRangeHTML(p,r,lab){r=okR(r)?r:null;""")
R("""<input type="text" inputmode="numeric" id="${p}a1" value="${r?ar(r[1]):''}" placeholder="آية" aria-label="من آية">""","""${aSel(p+'a1',r?r[0]:1,r?r[1]:'')}""")
R("""<input type="text" inputmode="numeric" id="${p}a2" value="${r?ar(r[3]):''}" placeholder="آية" aria-label="إلى آية">""","""${aSel(p+'a2',r?r[2]:1,r?r[3]:'')}""")
R("""const read=p=>{const s1=+$('#'+p+'s1').value""","""const fillA=(id,sn,v)=>{const el=$('#'+id);if(!el)return;sn=+sn||1;if(+el.dataset.s!==sn){el.innerHTML='<option value="">آية</option>'+Array.from({length:QC[sn-1]||1},(_,i)=>`<option value="${ar(i+1)}">${ar(i+1)}</option>`).join('');el.dataset.s=sn}el.value=v==null?'':v;if(el.value!==(v==null?'':v))el.value=''};
 const read=p=>{const s1=+$('#'+p+'s1').value""")
R("""$('#'+p+'a1').value=ar(a1);$('#'+p+'s2').value=ss;$('#'+p+'a2').value=ar(sa);info(p)};""","""fillA(p+'a1',s1,ar(a1));$('#'+p+'s2').value=ss;fillA(p+'a2',ss,ar(sa));info(p)};""")
R("""$('#ws1').value=ss;$('#wa1').value=ar(st0-QOFF[ss-1]+1);$('#ws2').value=es;$('#wa2').value=ar(en-QOFF[es-1]+1);info('w')""","""$('#ws1').value=ss;fillA('wa1',ss,ar(st0-QOFF[ss-1]+1));$('#ws2').value=es;fillA('wa2',es,ar(en-QOFF[es-1]+1));info('w')""")
R("""document.body.appendChild(o);['n','r','w','v'].forEach(info);""","""document.body.appendChild(o);o.addEventListener('change',e=>{const m=/^([nrwv])s[12]$/.exec(e.target.id||'');if(!m)return;const p=m[1];['1','2'].forEach(k=>{const a=$('#'+p+'a'+k);if(a)fillA(p+'a'+k,$('#'+p+'s'+k).value,a.value)});info(p)});['n','r','w','v'].forEach(info);""")

# ---------- الدخول برقم الجوال ----------
R("async function authAct(a){","""const PHD='@phone.mthani.app';
const phNorm=v=>{let d=toL(v||'').replace(/\\D/g,'');if(/^05\\d{8}$/.test(d))d='966'+d.slice(1);else if(/^5\\d{8}$/.test(d))d='966'+d;else if(/^00/.test(d))d=d.slice(2);return d};
const loginId=v=>{v=(v||'').trim().toLowerCase();if(v.includes('@'))return v;const d=phNorm(v);return /^\\d{10,15}$/.test(d)?d+PHD:''};
const isPhId=e=>/^\\d{10,15}@phone\\.mthani\\.app$/.test(e||'');
const idTxt=e=>{const m=/^(\\d+)@phone\\.mthani\\.app$/.exec(e||'');return m?(m[1].startsWith('966')?'0'+m[1].slice(3):m[1]):e};
async function authAct(a){""")
R("""<label class="af">الإيميل<input type="email" id="aEm" autocomplete="username" inputmode="email" dir="ltr"></label>""","""<label class="af">رقم الجوال<input type="text" id="aEm" autocomplete="username" inputmode="tel" dir="ltr" placeholder="05xxxxxxxx"></label>""")
R("""'كل معلم يدخل بإيميله.'""","""'كل معلم يدخل برقم جواله وكلمة مروره.'""")
R("""if(a==='in'){if(!em)return aMsg('اكتب الإيميل');aMsg('جاري الدخول…',1);await FBA.signInWithEmailAndPassword(em.trim(),pw||'')}""","""if(a==='in'){const id=loginId(em);if(!id)return aMsg('اكتب رقم جوالك مثل ٠٥٠١٢٣٤٥٦٧');aMsg('جاري الدخول…',1);await FBA.signInWithEmailAndPassword(id,pw||'')}""")
R("""else if(a==='up'){if(!em)return aMsg('اكتب الإيميل');""","""else if(a==='up'){const id=loginId(em);if(!id||!isPhId(id))return aMsg('اكتب رقم جوالك مثل ٠٥٠١٢٣٤٥٦٧');""")
R("""const c=await FBA.createUserWithEmailAndPassword(em.trim(),pw);await c.user.sendEmailVerification();authUser=c.user;authView('verify')}""","""const c=await FBA.createUserWithEmailAndPassword(id,pw);authUser=c.user;fbRoute()}""")
R("""else if(a==='reset'){if(!em)return aMsg('اكتب إيميلك فوق، ثم اضغط «نسيت كلمة المرور» مرة ثانية');await FBA.sendPasswordResetEmail(em.trim());""","""else if(a==='reset'){if(!em)return aMsg('اكتب رقم جوالك فوق، ثم اضغط «نسيت كلمة المرور» مرة ثانية');if(!em.includes('@'))return aMsg('الدخول برقم الجوال: إذا نسيت كلمة المرور كلّم مدير الحلقة');await FBA.sendPasswordResetEmail(em.trim());""")
R("""if(!u.emailVerified)return authView('verify');""","""if(!u.emailVerified&&!isPhId((u.email||'').toLowerCase()))return authView('verify');""")
R("""function authView(kind,extra){const u=authUser,em=u&&u.email?esc(u.email):'';""","""function authView(kind,extra){const u=authUser,em=u&&u.email?esc(idTxt(u.email)):'';""")
R("""بـ <b dir="ltr">${esc(ME)}</b>""","""بـ <b dir="ltr">${esc(idTxt(ME))}</b>""")
R("""<span class="mut" dir="ltr">${esc(q.email)}</span>""","""<span class="mut" dir="ltr">${esc(idTxt(q.email))}</span>""")
R("""<span dir="ltr" class="mut" style="font-size:16px">${esc(e)}${e===ME""","""<span dir="ltr" class="mut" style="font-size:16px">${esc(idTxt(e))}${e===ME""")
R("""${esc((A.names||{})[e]||e)}</option>`).join('')}</select><button class""","""${esc((A.names||{})[e]||idTxt(e))}</option>`).join('')}</select><button class""")
R("""<input type="email" id="accEm" placeholder="إيميل المعلم الجديد" dir="ltr" autocomplete="off">""","""<input type="text" id="accEm" inputmode="tel" placeholder="جوال المعلم الجديد (٠٥…)" dir="ltr" autocomplete="off">""")
R("""const e=($('#accEm').value||'').trim().toLowerCase(),r=$('#accR').value;if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(e)){toast('اكتب إيميل صحيح');return}await accSave(A=>{accRm(A,e);A[r+'s'].push(e)},'أُضيف '+e);return}""","""const e=loginId($('#accEm').value),r=$('#accR').value;if(!e||(!isPhId(e)&&!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(e))){toast('اكتب رقم جوال صحيح');return}await accSave(A=>{accRm(A,e);A[r+'s'].push(e)},'أُضيف '+idTxt(e));return}""")
R("""أضف إيميل كل معلم، ويسوي هو حساب بنفس الإيميل من صفحة الدخول.""","""أضف رقم جوال كل معلم، ويسوي هو حساب بنفس الرقم من صفحة الدخول.""")
R("""يسوي حساب بإيميله ويرسل طلب انضمام""","""يسوي حساب برقم جواله ويرسل طلب انضمام""")
R("""'auth/invalid-email':'الإيميل غير صحيح','auth/user-not-found':'ما فيه حساب بهذا الإيميل'""","""'auth/invalid-email':'الرقم غير صحيح','auth/user-not-found':'ما فيه حساب بهذا الرقم'""")
R("""'auth/invalid-credential':'الإيميل أو كلمة المرور غلط','auth/invalid-login-credentials':'الإيميل أو كلمة المرور غلط','auth/email-already-in-use':'فيه حساب بهذا الإيميل، سجّل دخول'""","""'auth/invalid-credential':'الجوال أو كلمة المرور غلط','auth/invalid-login-credentials':'الجوال أو كلمة المرور غلط','auth/email-already-in-use':'فيه حساب بهذا الرقم، سجّل دخول'""")

# اتجاه الأرقام: عزل التواريخ والعدّادات (LTR) في عناصر الواجهة فقط (لا النصوص المصدَّرة)
import re as _re
_fm=r"fmt\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)"
s=_re.sub(r"\$\{"+_fm+r"\}",lambda m:"${bdi(fmt("+m.group(1)+"))}",s)
s=_re.sub(r"\$\{esc\("+_fm+r"\)\}",lambda m:"${esc(bdi(fmt("+m.group(1)+")))}",s)
R("const num=v=>'\\u2066'+v+'\\u2069'","const num=v=>'\\u2066'+v+'\\u2069';const bdi=v=>'\\u2066'+v+'\\u2069'")
R("${isHol(i)?'إجازة':fmt(a)+' – '+fmt(b)}","${isHol(i)?'إجازة':bdi(fmt(a)+' – '+fmt(b))}")
R("${s.cx?'إجازة':d+'/'+act.length}","${s.cx?'إجازة':bdi(d+'/'+act.length)}")
open(DST,'w',encoding='utf-8').write(s)
print('part3 ok',len(s))
