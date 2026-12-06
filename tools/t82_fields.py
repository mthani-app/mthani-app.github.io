"""t82: خانات الطلاب الإضافية: كتابة أو خيارات (مثل: مسجّل بالباص؟ نعم/لا)."""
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
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e))); A.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.fill('#stName', 'طالب'); await A.press('#stName', 'Enter'); await A.wait_for_timeout(900)
        await A.goto(U + '#settings'); await A.wait_for_timeout(700)
        # خانة كتابة + خانة خيارات بدون خيارات (تصير نعم/لا) + خانة خيارات مخصصة
        await A.fill('#fNew', 'الحي'); await A.select_option('#fType', 't'); await A.click('[data-fadd]'); await A.wait_for_timeout(500)
        await A.fill('#fNew', 'مسجّل بالباص'); await A.select_option('#fType', 'c'); await A.fill('#fOpts', ''); await A.click('[data-fadd]'); await A.wait_for_timeout(500)
        await A.fill('#fNew', 'المرحلة'); await A.select_option('#fType', 'c'); await A.fill('#fOpts', 'ابتدائي، متوسط, ثانوي، متوسط'); await A.click('[data-fadd]'); await A.wait_for_timeout(700)
        F = await A.evaluate("__mt.S().cfg.fields")
        chk('text field has no options', F[0]['name'] == 'الحي' and 'opts' not in F[0], F)
        chk('choice defaults to yes/no', F[1].get('opts') == ['نعم', 'لا'], F)
        chk('custom options split and deduped', F[2].get('opts') == ['ابتدائي', 'متوسط', 'ثانوي'], F)
        # تعديل الخيارات من الإعدادات
        await A.fill(f'[data-fopt="{F[2]["id"]}"]', 'ابتدائي، متوسط، ثانوي، جامعي'); await A.press(f'[data-fopt="{F[2]["id"]}"]', 'Tab'); await A.wait_for_timeout(500)
        chk('options editable', (await A.evaluate("__mt.S().cfg.fields"))[2]['opts'][-1] == 'جامعي')
        # ملف الطالب: قائمة للخيارات، وكتابة للنص
        await A.goto(U + '#students'); await A.wait_for_timeout(500); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(600)
        tags = await A.evaluate(f"[...document.querySelectorAll('.ov [data-fld]')].map(e=>e.tagName)")
        chk('profile: input for text, select for choices', tags == ['INPUT', 'SELECT', 'SELECT'], tags)
        await A.fill(f'.ov [data-fld="{F[0]["id"]}"]', 'النرجس'); await A.select_option(f'.ov [data-fld="{F[1]["id"]}"]', 'نعم'); await A.select_option(f'.ov [data-fld="{F[2]["id"]}"]', 'متوسط')
        await A.click('.ov [data-x="saveinfo"]'); await A.wait_for_timeout(1200)
        f = await A.evaluate("__mt.S().students[0].f")
        chk('values saved', f == {F[0]['id']: 'النرجس', F[1]['id']: 'نعم', F[2]['id']: 'متوسط'}, f)
        # قيمة قديمة مو من الخيارات ما تضيع
        await A.evaluate(f"()=>{{__mt.S().students[0].f['{F[1]['id']}']='أحياناً'}}")
        await A.click('.ov [data-x="close"]'); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(600)
        v = await A.evaluate(f"document.querySelector('.ov [data-fld=\"{F[1]['id']}\"]').value")
        chk('old value outside options kept', v == 'أحياناً', v)
        chk('no js errors', not errs, errs)
        print('errs', errs); await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
