"""t89: نقل صلاحية المدير: المدير الجديد يصير مدير، والقديم يصير مشرف ويكمل يشوف كل الحلقات (مو معلم بدون حلقة)."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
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
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true},'t@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500)
        for n in ['أحمد', 'خالد']:
            await A.fill('#stName', n); await A.press('#stName', 'Enter'); await A.wait_for_timeout(400)
        await A.evaluate("()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));d['meta/access'].editors=['t@x.com'];d['meta/access'].hal={'t@x.com':['h1']};localStorage.setItem('MOCKFS',JSON.stringify(d))}")
        await A.reload(); await A.wait_for_timeout(2500)
        await A.goto(U + '#settings'); await A.wait_for_timeout(700)
        await A.select_option('#trTo', 't@x.com'); await A.click('[data-xfer]'); await A.wait_for_timeout(300); await A.click('.ov [data-a="1"]'); await A.wait_for_timeout(3500)
        acc = json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"))['meta/access']
        chk('new admin set', acc['admins'] == ['t@x.com'], acc)
        chk('old admin becomes supervisor', 'a@x.com' in acc.get('sups', []) and 'a@x.com' not in acc.get('editors', []), acc)
        chk('no halaqa limits on admin or supervisor', 'a@x.com' not in acc.get('hal', {}) and 't@x.com' not in acc.get('hal', {}), acc.get('hal'))
        await A.goto(U + '#students'); await A.wait_for_timeout(1500)
        n = await A.evaluate("__mt.S().students.length")
        chk('old admin still sees all students', n == 2, n)
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
