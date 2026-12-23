"""t81: خطة المراجعة تظهر في التحضير، وتعبّي خانة المراجعة في نافذة الحفظ، وتظهر لولي الأمر."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x))); ok = ok and bool(c)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900})
        await c.clock.install(time='2026-12-23T10:00:00+03:00')  # يوم أربعاء ثابت: الاختبار يحتاج يوم فيه حلقة
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.fill('#stName', 'طالب'); await A.press('#stName', 'Enter'); await A.wait_for_timeout(900)
        sid = await A.evaluate("__mt.S().students[0].id")
        # إنشاء الخطة من نافذتها: الحفظ ثم تبويب المراجعة، وحفظ واحد
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
        t = await A.inner_text('.ov')
        chk('no separate review block before plan', 'إضافة مراجعة' not in t and 'ما فيه مراجعة' not in t and t.count('إنشاء خطة') == 1, t[:300])
        await A.click('.ov [data-x="plnew"]'); await A.wait_for_timeout(500)
        dl = A.locator('.ov').last
        await dl.locator('[data-dir="up"]').click(); await A.wait_for_timeout(200)
        await dl.locator('[data-tab="r"]').click(); await A.wait_for_timeout(300)
        await dl.locator('[data-x="rvon"]').click(); await A.wait_for_timeout(300)
        chk('review tab has no tathbeet', await dl.locator('#plT').count() == 0 and await dl.locator('#plS').count() == 1)
        await dl.locator('[data-dir="down"]').click(); await A.wait_for_timeout(200)
        await dl.locator('#plN').select_option('15'); await A.wait_for_timeout(100)
        await dl.locator('[data-tab="m"]').click(); await A.wait_for_timeout(300)
        chk('memorization tab keeps tathbeet', await dl.locator('#plT').count() == 1)
        await dl.locator('[data-x="save"]').click(); await A.wait_for_timeout(1200)
        P = await A.evaluate("JSON.parse(JSON.stringify(__mt.S().plans))")
        chk('one plan doc with review inside', sid in P and (P[sid].get('rv') or {}).get('s') == 1 and P[sid]['rv'].get('dir') == 'down' and P[sid]['rv'].get('n') == 15 and P[sid].get('dir') == 'up' and sid + '_rv' not in P, P)
        await A.click('.ov [data-x="close"]')
        # خطة مراجعة قديمة منفصلة: تنعرض داخل الخطة، وتندمج فيها أول ما تنحفظ الخطة
        await A.evaluate(f"""()=>{{const S=__mt.S();delete S.plans['{sid}'].rv;S.plans['{sid}_rv']=Object.assign({{}},S.plans['{sid}'],{{s:2,a:1,dir:'down',n:10}});}}""")
        await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
        t = await A.inner_text('.ov')
        chk('legacy review shown inside plan', 'المراجعة' in t and 'مراجعة اليوم' in t)
        await A.click('.ov [data-x="pledit"]'); await A.wait_for_timeout(500)
        await A.locator('.ov').last.locator('[data-x="save"]').click(); await A.wait_for_timeout(1200)
        P = await A.evaluate("JSON.parse(JSON.stringify(__mt.S().plans))")
        chk('legacy review merged into plan', (P[sid].get('rv') or {}).get('s') == 2 and sid + '_rv' not in P, P)
        await A.click('.ov [data-x="close"]')
        await A.goto(U + '#take'); await A.wait_for_timeout(700)
        if await A.locator('[data-act="fillall"]').count(): await A.click('[data-act="fillall"]'); await A.wait_for_timeout(700)
        t = await A.inner_text('main')
        chk('attendance shows review wird', 'ورد المراجعة' in t and 'البقرة' in t, t[:300])
        if await A.locator('[data-hz]').count():
            await A.click('[data-hz] >> nth=0'); await A.wait_for_timeout(700)
            d = await A.inner_text('.ov')
            chk('dialog shows review wird', 'ورد المراجعة اليوم' in d, d[:300])
            await A.click('.ov [data-x="close"]')
        else:
            chk('memorization button present', False)
        # البوابة
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
        t = await A.inner_text('.ov')
        chk('review inside memorization plan', 'خطة الحفظ' in t and 'المراجعة' in t and 'خطة المراجعة' not in t and t.index('خطة الحفظ') < t.index('مراجعة اليوم') < t.index('تعديل الخطة'), t[:600])
        chk('one set of plan buttons', await A.locator('.ov [data-x="pledit"]').count() == 1 and await A.locator('.ov [data-rv]').count() == 0)
        chk('review has no tathbeet', t.count('التثبيت') <= 1, t.count('التثبيت'))
        await A.click('.ov [data-x="smake"]'); await A.wait_for_timeout(2500)
        d = json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"))
        tok = [x.get('portal') for k in d if k.endswith('/app/students') for x in d[k]['list'] if x.get('portal')]
        chk('portal token', len(tok) == 1, tok)
        if tok:
            Q = await c.new_page(); Q.on('pageerror', lambda e: errs.append('Q ' + str(e)))
            await Q.goto(U + '#p-' + tok[0]); await Q.wait_for_timeout(2500)
            t = await Q.inner_text('body')
            chk('portal: review inside plan', 'خطة الحفظ' in t and 'مراجعة اليوم' in t and 'خطة المراجعة' not in t, t[:400])
        chk('no js errors', not errs, errs)
        print('errs', errs); await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
