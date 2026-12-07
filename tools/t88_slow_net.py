"""t88: لما يكون النت بطيء جداً، الموقع المثبت يفتح من النسخة المحفوظة خلال ثواني بدل ما يعلق، وبعدها يجيب أحدث نسخة."""
import asyncio, os, sys, time
from playwright.async_api import async_playwright
U = 'http://localhost:8770/'
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)), flush=True); ok = ok and bool(c)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--unsafely-treat-insecure-origin-as-secure=http://localhost:8770'])
        c = await b.new_context()
        A = await c.new_page()
        await c.route('https://**/*', lambda r: r.abort())
        await A.goto(U + 'manifest.json')
        await A.evaluate("async()=>{await navigator.serviceWorker.register('sw.js');await navigator.serviceWorker.ready;return 1}")
        await A.goto(U); await A.wait_for_timeout(2500)
        await A.reload(); await A.wait_for_timeout(1500)
        ctl = await A.evaluate("!!navigator.serviceWorker.controller")
        chk('service worker active', ctl)
        # نخلي السيرفر يتأخر ١٠ ثواني بالصفحة (حتى طلبات الـ service worker تمر من هنا)
        async def slow(r):
            await asyncio.sleep(10); await r.continue_()
        await c.route(lambda u: u.rstrip('/') == U.rstrip('/') or u.endswith('/index.html'), slow)
        t0 = time.time()
        await A.goto(U, wait_until='domcontentloaded', timeout=30000)
        dt = time.time() - t0
        chk(f'opens from saved copy fast on slow network ({dt:.1f}s)', dt < 7 and 'مثاني' in await A.title(), dt)
        await c.unroute(lambda u: True)
        cdp = await c.new_cdp_session(A)
        await c.set_offline(True)
        t0 = time.time(); await A.goto(U, wait_until='domcontentloaded', timeout=30000); dt = time.time() - t0
        chk(f'opens offline ({dt:.1f}s)', dt < 5 and 'مثاني' in await A.title(), dt)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
