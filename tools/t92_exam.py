"""t92: صفحة اختبار الطلاب /exam/: إضافة الأسماء، الحساب (الخطأ بدرجة وكل ثلاث ترددات بدرجة)، الرسالة، والحفظ على الجهاز."""
import asyncio, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/exam/'
ok = True
SHOT = os.environ.get('SHOT')
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:400])); ok = ok and bool(c)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        await c.route('https://wa.me/**', lambda r: r.fulfill(body='wa', content_type='text/plain'))
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(U); await A.evaluate('localStorage.clear()'); await A.reload(); await A.wait_for_timeout(400)
        if SHOT: await A.screenshot(path=SHOT + '1.png', full_page=True)
        await A.fill('#tch', 'أبو محمد'); await A.fill('#hal', 'حلقة الفرقان')
        await A.fill('#names', '١. عبدالله سالم\n٢. فهد ناصر\nيوسف خالد\nفهد ناصر'); await A.click('[data-act="add"]'); await A.wait_for_timeout(300)
        chk('three students added (duplicate skipped)', await A.locator('[data-open]').count() == 3)
        await A.click('[data-open] >> nth=0'); await A.wait_for_timeout(300)
        S = A.locator('[data-seg]')
        chk('five passages', await S.count() == 5)
        # المقطع ١: خطآن وأربع ترددات = ١٠-٢-١ = ٧
        for _ in range(2): await S.nth(0).locator('[data-inc="e"]').click()
        for _ in range(4): await S.nth(0).locator('[data-inc="h"]').click()
        # المقطع ٢: ترددان = ١٠، ثم خطأ وإلغاؤه
        for _ in range(2): await S.nth(1).locator('[data-inc="h"]').click()
        await S.nth(1).locator('[data-inc="e"]').click(); await S.nth(1).locator('[data-dec="e"]').click()
        await S.nth(0).locator('select').select_option('حفظ')
        g = await A.evaluate("()=>{const st=__exam.D().students[0];return st.segs.map(__exam.segGrade)}")
        chk('grades per passage', g == [7, 10, 10, 10, 10], g)
        chk('total shown 47', (await A.inner_text('#tot')).strip() == '٤٧')
        if SHOT: await A.screenshot(path=SHOT + '2.png', full_page=True)
        await A.click('[data-act="fin"]'); await A.wait_for_timeout(300)
        chk('moves to next student', 'فهد ناصر' in await A.inner_text('h1'))
        await S.nth(2).locator('[data-inc="e"]').click()
        await A.click('[data-act="fin"]'); await A.wait_for_timeout(300)
        await A.click('[data-act="back"]'); await A.wait_for_timeout(300)
        m = await A.inner_text('#msg')
        chk('message lines', 'حلقة الفرقان' in m and 'المعلم: أبو محمد' in m and '١. عبدالله سالم: ٤٧ من ٥٠' in m and '٢. فهد ناصر: ٤٩ من ٥٠' in m and '٣. يوسف خالد: لم يُختبر' in m and 'المتوسط: ٤٨ من ٥٠' in m, m)
        if SHOT: await A.screenshot(path=SHOT + '3.png', full_page=True)
        chk('halaqa word not doubled', 'اختبار حلقة الفرقان' in m and 'حلقة حلقة' not in m, m)
        # تعديل طالب منتهٍ يبقيه منتهياً بالدرجة الجديدة
        await A.click('[data-open] >> nth=1'); await S.nth(2).locator('[data-inc="e"]').click(); await A.click('[data-act="back"]')
        chk('edited finished student stays finished', '٢. فهد ناصر: ٤٨ من ٥٠' in await A.inner_text('#msg'))
        # إنهاء طالب ما سُجّل له شي يطلب تأكيداً
        await A.click('[data-open] >> nth=2'); await A.click('[data-act="fin"]'); await A.wait_for_timeout(200)
        chk('empty exam asks first', await A.locator('.ov').count() == 1)
        await A.click('.ov [data-a="n"]'); await A.click('[data-act="back"]')
        chk('cancel keeps student not examined', '٣. يوسف خالد: لم يُختبر' in await A.inner_text('#msg'))
        # يبقى بعد إعادة الفتح
        await A.reload(); await A.wait_for_timeout(400)
        chk('kept after reload', await A.locator('[data-open]').count() == 3 and await A.input_value('#hal') == 'حلقة الفرقان')
        # الواتساب
        async with c.expect_page() as pg: await A.click('[data-act="wa"]')
        np = await pg.value; u = np.url
        from urllib.parse import unquote
        chk('whatsapp link has the message', u.startswith('https://wa.me/?text=') and 'عبدالله سالم: ٤٧ من ٥٠' in unquote(u), u[:120])
        await np.close()
        # مسح
        await A.click('[data-act="reset"]'); await A.click('.ov [data-a="y"]'); await A.wait_for_timeout(300)
        chk('reset keeps teacher', await A.locator('[data-open]').count() == 0 and await A.input_value('#tch') == 'أبو محمد')
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
