"""t85: لما يفشل الحفظ مؤقتاً (اتصال ضعيف)، الموقع يعيد المحاولة لين يحفظ، وما يضيع التحضير."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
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
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.fill('#stName', 'طالب'); await A.press('#stName', 'Enter'); await A.wait_for_timeout(1200)
        await A.goto(U + '#take'); await A.wait_for_timeout(600)
        recs = lambda d: [v.get('rec') for k, v in d.items() if '/weeks/' in k and k.startswith('bt/')]
        for code, n in [('unavailable', 3), ('deadline-exceeded', 2)]:
            await A.evaluate(f"()=>localStorage.setItem('MOCKFAIL','{code}:{n}')")
            await A.click('[data-act="fillall"]') if await A.locator('[data-act="fillall"]').count() else None
            await A.wait_for_timeout(200)
            if code == 'deadline-exceeded':
                await A.locator('[data-st]').first.click(); await A.wait_for_timeout(200)
            await A.wait_for_timeout(9000)
            d = json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"))
            left = await A.evaluate("localStorage.getItem('MOCKFAIL')")
            chk(f'attendance saved after {n} x {code}', left.endswith(':0') and any(recs(d)), (left, recs(d)))
        t = await A.inner_text('body')
        chk('no scary error shown for temporary failure', 'تعذّر' not in t)
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
