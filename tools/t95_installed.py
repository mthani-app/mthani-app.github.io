"""t95: زر التثبيت: يختفي إذا التطبيق مثبّت، ويبقى إذا مو مثبّت أو المتصفح يسمح بالتثبيت، والرسالة توضّح الحالتين."""
import asyncio, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x))); ok = ok and bool(c)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def page(js):
            c = await b.new_context(viewport={'width': 1280, 'height': 860}); errs = []
            await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
            await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
            await c.add_init_script(js)
            A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
            await A.goto(U + '#take'); await A.wait_for_timeout(1500)
            return A, errs
        A, e1 = await page("navigator.getInstalledRelatedApps=async()=>[{platform:'webapp'}]")
        chk('hidden when already installed', not await A.is_visible('#inst'))
        B, e2 = await page("navigator.getInstalledRelatedApps=async()=>[]")
        chk('visible when not installed', await B.is_visible('#inst'))
        await B.click('#inst'); await B.wait_for_timeout(300)
        t = await B.inner_text('#toast')
        chk('message explains both cases', 'فتح في التطبيق' in t and 'قائمة المتصفح' in t, t)
        C, e3 = await page("navigator.getInstalledRelatedApps=undefined")
        chk('visible when browser cannot tell', await C.is_visible('#inst'))
        D, e4 = await page("navigator.getInstalledRelatedApps=async()=>{throw new Error('x')}")
        chk('visible when check fails', await D.is_visible('#inst'))
        chk('no errors', not (e1 + e2 + e3 + e4), e1 + e2 + e3 + e4)
        await b.close()
asyncio.run(main())
sys.exit(0 if ok else 1)
