"""t91: نسبة إنجاز المقرر: تظهر في ملف الطالب والإحصائيات وتقرير الطالب، وتزيد لما يسمّع من خطته."""
import asyncio, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
T = os.path.dirname(os.path.abspath(__file__)); MOCK = os.path.join(T, 'mockfb.js')
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:300])); ok = ok and bool(c)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900})
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500)
        for n in ['أحمد', 'خالد']:
            await A.fill('#stName', n); await A.press('#stName', 'Enter'); await A.wait_for_timeout(400)
        # خطة للطالب الأول تبدأ من أول الفصل: من الناس صعوداً، ٥ أسطر يومياً
        c0 = await A.evaluate("""()=>{const S=__mt.S();const ct=S.cfg.terms.find(t=>t.id===S.cfg.cur)||S.cfg.terms[0];const s=S.students[0];
            S.plans[s.id]={sid:s.id,start:ct.start,s:114,a:1,n:5,dir:'up',mode:'fixed'};__mt.PC();const c=__mt.courseOf(s);return c&&{T:c.T,D:c.D,dT:c.dT,p:c.p,pd:c.pd}}""")
        chk('course computed', c0 and c0['T'] > 0 and c0['D'] == 0 and c0['p'] == 0, c0)
        chk('no plan -> no course', await A.evaluate("()=>__mt.courseOf(__mt.S().students[1])===null"))
        # تسجيل حفظ اليوم من نافذة الحفظ (معبّأ من الخطة)
        await A.goto(U + '#take'); await A.wait_for_timeout(600)
        await A.click('[data-act="fillall"]'); await A.wait_for_timeout(500)
        hz = A.locator('[data-hz]').first
        if await hz.count():
            await hz.click(); await A.wait_for_timeout(600); await A.locator('.ov [data-x="save"]').last.click(); await A.wait_for_timeout(800)
        c1 = await A.evaluate("()=>{const c=__mt.courseOf(__mt.S().students[0]);return c&&{T:c.T,D:c.D,p:c.p,pd:c.pd}}")
        chk('recitation raises completion', c1 and c1['D'] > 0 and 0 < c1['p'] <= 1, c1)
        # تحديد طول الفصل يكبّر المقرر (يدخل فيه الأيام الجاية)
        await A.goto(U + '#settings'); await A.wait_for_timeout(600)
        await A.fill('#tLen', '18'); await A.dispatch_event('#tLen', 'change'); await A.wait_for_timeout(600)
        c2 = await A.evaluate("()=>{const S=__mt.S();const t=S.cfg.terms.find(t=>t.id===S.cfg.cur)||S.cfg.terms[0];const c=__mt.courseOf(S.students[0]);return {len:t.len,T:c.T,full:c.full}}")
        chk('term length widens course', c2['len'] == 18 and c2['full'] and c2['T'] > c1['T'] * 3, (c2, c1))
        # ملف الطالب
        await A.goto(U + '#students'); await A.wait_for_timeout(500)
        await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(600)
        crs = A.locator('.ov .crs')
        chk('profile shows course bar', await crs.count() == 1 and 'إنجاز مقرر الفصل' in await crs.inner_text(), await A.locator('.ov').last.inner_text())
        await A.keyboard.press('Escape'); await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
        # الإحصائيات
        await A.goto(U + '#stats'); await A.wait_for_timeout(800)
        body = await A.inner_text('#main')
        chk('stats has course section', 'إنجاز المقرر' in body and 'أحمد' in body, body[:300])
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
