"""t83: حالات الخطة: الإجازة والأيام الملغاة والأيام اللي ما فيها حلقة، ونهاية المصحف، والتثبيت في أول الأيام، والإيقاف، والغياب."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:500])); ok = ok and bool(c)
SETUP = r"""(pl)=>{const S=__mt.S();const st=S.students[0];S.plans={};S.plans[st.id]=Object.assign({sid:st.id},pl);__mt.PC();
 const segs=__mt.planSegs(st,40);return segs.map(x=>({iso:x.iso,dow:x.d.getDay(),proj:x.proj,t:__mt.segTxt(x).map(r=>r.ay).join('+')}))}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900}, timezone_id='Asia/Riyadh')
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.fill('#stName', 'طالب'); await A.press('#stName', 'Enter'); await A.wait_for_timeout(900)
        # فصل يبدأ قبل أسبوعين، والحلقة أحد إلى الأربعاء
        cfg = await A.evaluate("""()=>{const S=__mt.S(),d=new Date();d.setHours(12,0,0,0);d.setDate(d.getDate()-d.getDay()-14);
          const iso=x=>new Date(x.getTime()-x.getTimezoneOffset()*6e4).toISOString().slice(0,10);
          S.cfg.terms=[{id:'t1',name:'ف',start:iso(d),weeks:4}];S.cfg.cur='t1';S.cfg.programs=[{id:'halaqa',name:'الحلقة',days:[0,1,2,3],tasmee:true}];return {start:iso(d),prog:S.cfg.programs}}""")
        start = cfg['start']
        base = {'start': start, 's': 1, 'a': 1, 'n': 5, 'dir': 'down', 'mode': 'fixed'}
        segs = await A.evaluate(SETUP, base)
        chk('only halaqa days (sun-wed)', all(x['dow'] in (0, 1, 2, 3) for x in segs), segs[:6])
        chk('no repeated days', len({x['iso'] for x in segs}) == len(segs))
        # الأسبوع الثاني إجازة، والإثنين من الأسبوع الأول ملغى
        await A.evaluate("""()=>{const S=__mt.S();S.all['w2']=Object.assign(S.all['w2']||{},{term:'t1',holiday:true});S.all['w1']=Object.assign(S.all['w1']||{},{term:'t1',cancel:{'halaqa@1':true}});}""")
        segs2 = await A.evaluate(SETUP, base)
        import datetime
        d0 = datetime.date.fromisoformat(start)
        w2 = {(d0 + datetime.timedelta(days=7 + i)).isoformat() for i in range(7)}
        mon1 = (d0 + datetime.timedelta(days=1)).isoformat()
        chk('holiday week skipped', not any(x['iso'] in w2 for x in segs2), [x['iso'] for x in segs2[:8]])
        chk('cancelled day skipped', mon1 not in [x['iso'] for x in segs2])
        chk('wird continues after holiday without gap', segs2[0]['t'] == segs[0]['t'] and segs2[3]['t'] == segs[3]['t'], (segs[:4], segs2[:4]))
        # نهاية المصحف: من الفاتحة نزولاً تبدأ من الناس
        end = await A.evaluate(SETUP, dict(base, s=114, a=1))
        chk('end of mushaf stops after last ayah', len(end) == 1 and 'الناس' in end[0]['t'], end)
        up_end = await A.evaluate(SETUP, dict(base, s=1, a=1, dir='up'))
        chk('up direction ends at fatiha', len(up_end) == 2 and up_end[-1]['t'] == 'الفاتحة ٧', up_end)
        await A.goto(U + '#students'); await A.wait_for_timeout(400)
        await A.evaluate(SETUP, dict(base, s=114, a=1, start=start))
        await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
        t = await A.inner_text('.ov')
        chk('finished plan says it is finished', 'نهاية المصحف' in t, t[t.find('خطة الحفظ'):][:300])
        await A.click('.ov [data-x="close"]')
        # التثبيت: ٥ مقاطع مطلوبة وفي أول الأيام ما فيه إلا القليل
        P = await A.evaluate("""(st)=>{const S=__mt.S(),s=S.students[0];const x=__mt.planNow(s);return {N:x.N,th:x.th.length,today:!!x.today,idx:x.segs.findIndex(y=>y===x.today)}}""", None)
        await A.evaluate(SETUP, dict(base, tN=5))
        P = await A.evaluate("""()=>{const s=__mt.S().students[0];const x=__mt.planNow(s);return {N:x.N,th:x.th.length,today:!!x.today,idx:x.segs.indexOf(x.today)}}""")
        chk('tathbeet never more than past days', P['th'] == min(P['N'], max(0, P['idx'])), P)
        # الإيقاف من أمس لبكرة: أيام الإيقاف ما فيها ورد، والورد يكمل بعدها من نفس المكان
        segs_p = await A.evaluate(SETUP, dict(base, pause=[{'from': start, 'to': (d0 + datetime.timedelta(days=3)).isoformat()}]))
        chk('paused days skipped', all(x['iso'] >= (d0 + datetime.timedelta(days=3)).isoformat() for x in segs_p) and segs_p[0]['t'] == segs[0]['t'], segs_p[:3])
        open_p = await A.evaluate(SETUP, dict(base, pause=[{'from': start}]))
        chk('open pause: no wird at all', open_p == [], open_p[:2])
        # الغياب يؤخر الخطة: لو غاب أول يوم، ورده ينتقل لليوم اللي بعده
        sid = await A.evaluate("__mt.S().students[0].id")
        await A.evaluate(f"""()=>{{const S=__mt.S();S.all['w1']=Object.assign(S.all['w1']||{{}},{{term:'t1',cancel:{{}},rec:{{'halaqa@0':{{'{sid}':'a'}}}}}});S.all['w2'].holiday=false;}}""")
        ab = await A.evaluate(SETUP, dict(base, abs=True))
        nab = await A.evaluate(SETUP, base)
        chk('absence delays plan', ab[0]['iso'] != start and ab[0]['t'] == nab[0]['t'] and nab[0]['iso'] == start, (ab[:2], nab[:2]))
        chk('no js errors', not errs, errs)
        print('errs', errs); await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
