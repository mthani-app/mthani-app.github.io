"""t93: رابط ولي الأمر يبقى شغال بعد نقل الطالب لحلقة ثانية ولو فتح معلمه السابق الموقع،
والإخوان في الحلقات الثانية يبقون في الصفحة بعد حفظ المعلم، وحذف المعلم لطالبه يحذف رابطه."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
A, T1, T2 = ('966500000001@phone.mthani.app', '966500000002@phone.mthani.app', '966500000003@phone.mthani.app')
T0, T3 = '966500000004@phone.mthani.app', '966500000005@phone.mthani.app'
SEED = r"""(()=>{const iso=d=>d.toISOString().slice(0,10);const n=new Date();n.setHours(12);n.setDate(n.getDate()-n.getDay()-7);
const db={};
db['meta/access']={admins:['%A'],sups:[],editors:['%T1','%T2','%T0'],viewers:[],names:{},hal:{'%T1':['h1'],'%T2':['h2']}};
db['app/config']={title:'اختبار',batches:[{id:'h1',name:'الحلقة الأولى'},{id:'h2',name:'الحلقة الثانية'}],programs:[{id:'halaqa',name:'الحلقة',days:[0,1,2,3,4],tasmee:true}],terms:[{id:'t1',name:'ف',start:iso(n),weeks:2}],cur:'t1'};
db['app/students']={list:[{id:'s1',name:'أحمد',b:'h1'},{id:'s2',name:'خالد',b:'h2'},{id:'s9',name:'يتيم',b:'zz'}]};
db['app/bonus']={list:[{id:'b1',sid:'s1',pts:3,term:'t1',week:1},{id:'b2',sid:'s2',pts:5,term:'t1',week:1}]};
db['app/cases']={m:{c1:{sid:'s1',st:'o',t:1,acts:{}},c2:{sid:'s2',st:'o',t:1,acts:{}}}};
db['app/trash']={list:[]};
db['weeks/w1']={term:'t1',holiday:false,snote:{'halaqa@0':'عام'},rec:{'halaqa@0':{s1:'p',s2:'a',s9:'p'}},tas:{'halaqa@0':{s1:'y'}},notes:{'halaqa@0':{s2:'سري خالد'}},hz:{}};
db['plans/s1']={start:iso(n),s:1,a:1,n:5,dir:'down',sid:'s1'};db['plans/s2']={start:iso(n),s:114,a:1,n:5,dir:'up',sid:'s2'};db['plans/s2_rv']={start:iso(n),s:1,a:1,n:15,dir:'down',sid:'s2'};
localStorage.setItem('MOCKFS',JSON.stringify(db));
const au={};['%A','%T1','%T2','%T0','%T3'].forEach(e=>au[e]={pw:'123456',verified:true});localStorage.setItem('MOCKAUTH',JSON.stringify(au))})()""".replace('%A', A).replace('%T1', T1).replace('%T2', T2).replace('%T0', T0).replace('%T3', T3)

ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:400])); ok = ok and bool(c)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900})
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate('()=>{localStorage.clear();sessionStorage.clear()}'); await pg.evaluate(SEED)
        PH, cur, KEY = {}, [None], 'msh-ph2-wtd'
        # كل حساب له جهازه: نبدّل ذاكرة الروابط المحفوظة مع كل دخول
        async def login(em, wait=3500):
            if cur[0]: PH[cur[0]] = await pg.evaluate("k=>localStorage.getItem(k)", KEY)
            cur[0] = em
            await pg.evaluate("([e,k,v])=>{sessionStorage.setItem('MOCKCUR',e);if(v)localStorage.setItem(k,v);else localStorage.removeItem(k)}", [em, KEY, PH.get(em)])
            await pg.goto(U + '#take'); await pg.reload(); await pg.wait_for_timeout(wait)
        async def portals():
            d = await pg.evaluate("()=>JSON.parse(localStorage.getItem('MOCKFS'))")
            return {k[7:]: (v.get('batch'), sorted(x['t'] for x in v.get('sibs', []))) for k, v in d.items() if k.startswith('portal/')}
        await login(A, 9000)
        await pg.evaluate("()=>{const {S,saveSt}=__shd();S.students.forEach(s=>{s.phone='0500000009';s.portal='tok_'+s.id;if(s.id==='s9')s.b='h1'});saveSt()}"); await pg.wait_for_timeout(5500)
        P = await portals(); chk('admin made three links with siblings', len(P) == 3 and P['tok_s1'][1] == ['tok_s2', 'tok_s9'], P)
        await login(T1)
        await pg.evaluate("()=>{const {stu,saveSt}=__shd();stu('s1').name='أحمد١';saveSt()}"); await pg.wait_for_timeout(5500)
        P = await portals(); chk('siblings in other halaqa stay after teacher saves', P['tok_s1'][1] == ['tok_s2', 'tok_s9'], P)
        await login(A)
        await pg.evaluate("()=>{const {stu,saveSt,movePl}=__shd();const s=stu('s1');s.b='h2';saveSt();movePl(s)}"); await pg.wait_for_timeout(5500)
        await login(T1); await pg.wait_for_timeout(2500)
        P = await portals(); chk('link survives after old teacher opens', P.get('tok_s1', [''])[0] == 'الحلقة الثانية', P)
        # المعلم يحذف طالباً من حلقته: ينحذف رابطه
        await pg.goto(U + '#students'); await pg.wait_for_timeout(600); await pg.click('[data-del="s9"]'); await pg.click('.ov [data-a="1"]'); await pg.wait_for_timeout(500)
        await pg.evaluate("()=>{const {S,saveSt}=__shd();S.students.push({id:'s20',name:'جديد',b:'h1',portal:'tok_s20'});saveSt()}"); await pg.wait_for_timeout(5500)
        P = await portals(); chk('deleted student link removed, others kept', sorted(P) == ['tok_s1', 'tok_s2', 'tok_s20'], P)
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
if __name__ == "__main__":
    asyncio.run(main())
