"""t80: فصل الحلقات (الترحيل، وما يقرأه كل معلم، والكتابة في مستندات حلقته فقط).
يشغَّل على جذر المستودع بخادم محلي على 8769، مع tools/mockfb.js بدل مكتبة Firebase."""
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
def chk(name, cond, extra=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + str(extra) if extra and not cond else ''))
    ok = ok and bool(cond)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900})
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.evaluate('()=>{localStorage.clear();sessionStorage.clear()}'); await pg.evaluate(SEED)
        DB = lambda: pg.evaluate("()=>JSON.parse(localStorage.getItem('MOCKFS')||'{}')")
        async def login(em, wait=3500):
            await pg.evaluate(f"()=>{{sessionStorage.setItem('MOCKCUR','{em}')}}"); await pg.goto(U + '#take'); await pg.reload(); await pg.wait_for_timeout(wait)

        # 1) المدير يفتح: يتم الترحيل ثم إعادة التحميل بالوضع المفصول
        await login(A, 9000)
        d = await DB()
        chk('flag app/shard created', 'app/shard' in d, list(d)[:40])
        chk('cloud backup written first', any(k.startswith('backups/') and k != 'backups/_index' for k in d))
        chk('legacy docs untouched', d.get('app/students', {}).get('list', [{}])[0].get('id') == 's1' and 'rec' in d.get('weeks/w1', {}))
        chk('h1 students only s1', [x['id'] for x in d.get('bt/h1/app/students', {}).get('list', [])] == ['s1'])
        chk('h2 students only s2', [x['id'] for x in d.get('bt/h2/app/students', {}).get('list', [])] == ['s2'])
        chk('orphan batch to _x', [x['id'] for x in d.get('bt/_x/app/students', {}).get('list', [])] == ['s9'])
        chk('shared week has no student data', not any(k in d.get('wks/w1', {}) for k in ['rec', 'tas', 'notes', 'hz']) and d.get('wks/w1', {}).get('snote'))
        chk('h1 week rec only s1', d.get('bt/h1/weeks/w1', {}).get('rec') == {'halaqa@0': {'s1': 'p'}})
        chk('h2 week notes only s2', d.get('bt/h2/weeks/w1', {}).get('notes') == {'halaqa@0': {'s2': 'سري خالد'}})
        chk('plans split', 'bt/h1/plans/s1' in d and 'bt/h2/plans/s2' in d and 'bt/h2/plans/s2_rv' in d and 'bt/h1/plans/s2' not in d)
        chk('cases/bonus split', list(d.get('bt/h1/app/cases', {}).get('m', {})) == ['c1'] and [x['id'] for x in d.get('bt/h2/app/bonus', {}).get('list', [])] == ['b2'])
        st = await pg.evaluate("()=>{const {SHD,S,week,saveWk,saveBn,saveSt,saveCs,saveTr,stu,movePl,persist}=__shd();return ({shd:SHD,n:S.students.length,rec:S.all.w1&&S.all.w1.rec['halaqa@0'],pl:Object.keys(S.plans).sort()})}")
        chk('admin sees all after split', st['shd'] and st['n'] == 3 and st['rec'] == {'s1': 'p', 's2': 'a', 's9': 'p'} and st['pl'] == ['s1', 's2', 's2_rv'], st)

        # 2) المعلم الأول: يشوف حلقته فقط
        await login(T1)
        st = await pg.evaluate("()=>{const {SHD,S,week,saveWk,saveBn,saveSt,saveCs,saveTr,stu,movePl,persist}=__shd();return ({shd:SHD,ids:S.students.map(x=>x.id),all:JSON.stringify(S.all),pl:Object.keys(S.plans),bn:S.bonus.map(x=>x.id),cs:Object.keys(S.cases||{})})}")
        chk('teacher1 split mode', st['shd'])
        chk('teacher1 students only s1', st['ids'] == ['s1'], st['ids'])
        chk('teacher1 no other halaqa records', 's2' not in st['all'] and 's9' not in st['all'] and 'سري' not in st['all'], st['all'])
        chk('teacher1 plans only s1', st['pl'] == ['s1'], st['pl'])
        chk('teacher1 bonus/cases only own', st['bn'] == ['b1'] and st['cs'] == ['c1'], st)
        txt = await pg.inner_text('main')
        chk('teacher1 UI hides s2', 'خالد' not in txt and 'أحمد' in txt)
        # تسجيل حضور: يكتب في حلقته فقط
        before = await DB()
        await pg.evaluate("()=>{const {S,week,saveWk,saveBn,log}=__shd();log('اختبار');const w=week(1);w.rec['halaqa@1']={s1:'l'};saveWk(1);S.bonus.push({id:'b3',sid:'s1',pts:1,term:'t1',week:1});saveBn()}"); await pg.wait_for_timeout(1500)
        d = await DB()
        chk('teacher1 write lands in h1', d['bt/h1/weeks/w1']['rec'].get('halaqa@1') == {'s1': 'l'})
        chk('teacher1 did not touch h2/_x/legacy', all(json.dumps(d.get(k)) == json.dumps(before.get(k)) for k in before if k.startswith('bt/h2') or k.startswith('bt/_x') or k in ('app/students', 'weeks/w1', 'app/bonus')))
        chk('shared week still clean', not any(k in d['wks/w1'] for k in ['rec', 'tas', 'notes', 'hz']))
        chk('teacher1 bonus in h1', [x['id'] for x in d['bt/h1/app/bonus']['list']] == ['b1', 'b3'])
        chk('teacher log is per-user', any(k.startswith('log/') and k.endswith('_' + T1) for k in d))

        # 2ب) المعلم ما يغيّر الإعدادات العامة
        txt = await pg.inner_text('main')
        chk('teacher1 no week/holiday controls', await pg.locator('[data-act="addweek"],[data-act="holiday"],[data-act="cancelsess"],[data-wday]').count() == 0)
        await pg.goto(U + '#students'); await pg.wait_for_timeout(700)
        chk('teacher1 no halaqa management', await pg.locator('#addB,[data-bdel]').count() == 0)
        cfg0 = (await DB())['app/config']
        await pg.evaluate("()=>{const {S}=__shd();S.cfg.batches.push({id:'hx',name:'x'});}"); await pg.evaluate("()=>{window.dispatchEvent(new Event('pagehide'))}"); await pg.wait_for_timeout(800)
        chk('teacher1 cannot save config', (await DB())['app/config'] == cfg0)

        # 2ج) معلم بدون حلقة ما يشوف شي، وما يترقى لمشرف
        await login(T0)
        st = await pg.evaluate("()=>{const {S}=__shd();return {ids:S.students.map(x=>x.id),all:JSON.stringify(S.all)}}")
        chk('teacher without halaqa sees nothing', st['ids'] == [] and 's1' not in st['all'] and 's2' not in st['all'], st)
        chk('teacher without halaqa gets a note', 'يحدد المدير حلقتك' in await pg.inner_text('main'))

        # 3) المعلم الثاني
        await login(T2)
        st = await pg.evaluate("()=>{const {SHD,S,week,saveWk,saveBn,saveSt,saveCs,saveTr,stu,movePl,persist}=__shd();return ({ids:S.students.map(x=>x.id),all:JSON.stringify(S.all),pl:Object.keys(S.plans).sort()})}")
        chk('teacher2 students only s2', st['ids'] == ['s2'], st['ids'])
        chk('teacher2 sees no s1 records', 's1' not in st['all'], st['all'])
        chk('teacher2 plans s2 + review', st['pl'] == ['s2', 's2_rv'], st['pl'])

        # 4) المدير ينقل s1 إلى h2: السجلات والخطة تنتقل
        await login(A, 4000)
        st = await pg.evaluate("()=>__shd().S.all.w1.rec['halaqa@1']")
        chk('admin sees teacher1 write', st == {'s1': 'l'}, st)
        await pg.evaluate("()=>{const {S,stu,saveSt,movePl,persist,saveBn,saveCs,saveTr}=__shd();const s=stu('s1');s.b='h2';saveSt();movePl(s);Object.keys(S.all).forEach(id=>persist('weeks/'+id,()=>S.all[id]));saveBn();saveCs();saveTr()}"); await pg.wait_for_timeout(2500)
        d = await DB()
        chk('moved student doc', [x['id'] for x in d['bt/h2/app/students']['list']] == ['s2', 's1'] or sorted(x['id'] for x in d['bt/h2/app/students']['list']) == ['s1', 's2'], d['bt/h2/app/students'])
        chk('h1 students empty', d['bt/h1/app/students']['list'] == [])
        chk('records moved to h2', d['bt/h2/weeks/w1']['rec'].get('halaqa@0', {}).get('s1') == 'p' and 's1' not in json.dumps(d['bt/h1/weeks/w1'].get('rec', {})), [d['bt/h1/weeks/w1'], d['bt/h2/weeks/w1']])
        chk('plan moved to h2', 'bt/h2/plans/s1' in d and 'bt/h1/plans/s1' not in d)
        st = await pg.evaluate("()=>{const {SHD,S,week,saveWk,saveBn,saveSt,saveCs,saveTr,stu,movePl,persist}=__shd();return ({n:S.students.length,ids:S.students.map(x=>x.id).sort()})}")
        chk('admin no duplicates after move', st['ids'] == ['s1', 's2', 's9'], st)

        acc = (await DB())['meta/access']
        chk('admin load does not promote teachers', T0 in acc['editors'] and T0 not in acc.get('sups', []))
        # دعوة بحلقة: المعلم الجديد يدخل على حلقته مباشرة
        await pg.goto(U + '#settings'); await pg.wait_for_timeout(900)
        await pg.select_option('#invR', 'editors'); await pg.select_option('#invB', 'h2'); await pg.click('[data-inv="new"]'); await pg.wait_for_timeout(900)
        inv = [k.split('/')[1] for k, v in (await DB()).items() if k.startswith('invites/') and v.get('b') == 'h2']
        chk('invite stores halaqa', len(inv) == 1, inv)
        await pg.evaluate(f"()=>{{sessionStorage.setItem('MOCKCUR','{T3}')}}"); await pg.goto(U + '?inv=' + (inv or ['x'])[0]); await pg.wait_for_timeout(3000)
        await pg.fill('#aNm', 'معلم جديد'); await pg.click('[data-au="join"]'); await pg.wait_for_timeout(4000)
        acc = (await DB())['meta/access']
        chk('joined with halaqa from invite', T3 in acc['editors'] and acc.get('hal', {}).get(T3) == ['h2'], acc.get('hal'))
        await login(T3)
        st = await pg.evaluate("()=>{const {S}=__shd();return S.students.map(x=>x.id).sort()}")
        chk('invited teacher sees only h2', st == ['s1', 's2'], st)
        await pg.goto(U); await pg.evaluate("()=>history.replaceState(null,'',location.pathname)")

        # 5) المعلم الأول بعد النقل: ما عاد يشوف s1
        await login(T1)
        st = await pg.evaluate("()=>{const {SHD,S,week,saveWk,saveBn,saveSt,saveCs,saveTr,stu,movePl,persist}=__shd();return ({ids:S.students.map(x=>x.id),all:JSON.stringify(S.all)})}")
        chk('teacher1 lost moved student', st['ids'] == [] and 's1' not in st['all'], st)
        # 6) حذف البيانات القديمة: ما يظهر قبل أسبوعين، وبعدها يحذف القديم بس
        await login(A, 4000); await pg.goto(U + '#settings'); await pg.wait_for_timeout(900)
        chk('legacy delete locked before 14 days', await pg.locator('[data-act="dellegacy"]').count() == 0 and 'البيانات القديمة' in await pg.inner_text('main'))
        await pg.evaluate("()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));d['app/shard'].t=Date.now()-15*864e5;localStorage.setItem('MOCKFS',JSON.stringify(d))}")
        await login(A, 4000); await pg.goto(U + '#settings'); await pg.wait_for_timeout(900)
        await pg.click('[data-act="dellegacy"]'); await pg.wait_for_timeout(300); await pg.click('.ov [data-a="1"]'); await pg.wait_for_timeout(3000)
        d = await DB()
        chk('legacy docs deleted', not any(k in d for k in ['app/students', 'app/bonus', 'app/cases', 'weeks/w1', 'plans/s1']), [k for k in d if not k.startswith('bt/')])
        chk('halaqa docs kept', 'bt/h2/app/students' in d and 'wks/w1' in d and d['app/shard'].get('legacyDel'))
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
