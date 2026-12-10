"""t90: شهادة الطالب: تنفتح من ملف الطالب، وتطلع صورة وPDF، والعنوان المخصص والتوقيعات تنحفظ للمرة الجاية."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
T = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(T, 'mockfb.js')
sys.path.insert(0, T)
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:300])); ok = ok and bool(c)
async def main():
    from t87_exports import LIBS
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900}, accept_downloads=True)
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        async def lib(r):
            for k, v in LIBS.items():
                if r.request.url.endswith(k): return await r.fulfill(path=v, content_type='application/javascript')
            await r.abort()
        await c.route('https://cdnjs.cloudflare.com/**', lib)
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.fill('#stName', 'عبدالرحمن بن محمد الشهري'); await A.press('#stName', 'Enter'); await A.wait_for_timeout(800)
        await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
        await A.click('.ov [data-x="cert"]'); await A.wait_for_timeout(400)
        D = A.locator('.ov').last
        await D.locator('#cT').select_option('1'); await A.wait_for_timeout(200)
        await D.locator('#cR').fill('لإتمامه حفظ جزء عمّ كاملاً بإتقان')
        await D.locator('#cS1').fill('أبو سعود'); await D.locator('#cS2').fill('أحمد العتيبي')
        await D.locator('[data-x="mk"]').click(); await A.wait_for_timeout(2500)
        L = A.locator('.ov:has(img[alt="معاينة التقرير"])').last
        chk('certificate preview shows', await L.count() == 1)
        for x, k in [('png', b'\x89PNG'), ('pdf', b'%PDF')]:
            async with A.expect_download() as dl: await L.locator(f'[data-x="{x}"]').click()
            d = await dl.value; data = open(await d.path(), 'rb').read()
            chk(f'certificate {x}', data[:4] == k and len(data) > 5000 and d.suggested_filename.startswith('شهادة'), (data[:8], d.suggested_filename))
            if x == 'png': open('/tmp/cert.png', 'wb').write(data)
        await L.locator('[data-x="close"]').click()
        # الاختيارات تنحفظ للمرة الجاية، والعنوان المخصص
        await D.locator('[data-x="close"]').click(); await A.click('.ov [data-x="cert"]'); await A.wait_for_timeout(300)
        D = A.locator('.ov').last
        chk('signatures remembered', await D.locator('#cS1').input_value() == 'أبو سعود' and await D.locator('#cS2').input_value() == 'أحمد العتيبي')
        await D.locator('#cT').select_option('-1'); await A.wait_for_timeout(200)
        chk('custom title field', await D.locator('#cTT').count() == 1)
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
