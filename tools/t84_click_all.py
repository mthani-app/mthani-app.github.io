"""t84: يضغط كل زر في كل صفحة وكل نافذة (كمدير)، ويتأكد إن ما فيه خطأ يوقف الصفحة.
يتخطى تسجيل الخروج والروابط الخارجية. نوافذ التأكيد يوافق عليها عشان يجرّب الحذف كمان."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
SEL = 'button:visible, summary:visible, [data-prof]:visible, [data-week]:visible, [data-sess]:visible, [data-tab]:visible, a[href^="#"]:visible'
SKIP = ['data-au="out"', 'logout', 'data-x="close"', 'href="#"']
errs, clicked, deep = [], 0, []

async def seed(A):
    await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
    await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
    await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
    await A.goto(U + '#students'); await A.wait_for_timeout(500)
    for n in ['أحمد', 'خالد', 'سعد']:
        await A.fill('#stName', n); await A.press('#stName', 'Enter'); await A.wait_for_timeout(400)
    await A.evaluate("""()=>{const S=__mt.S(),t=new Date();const iso=new Date(t.getTime()-t.getTimezoneOffset()*6e4).toISOString().slice(0,10);
      const s=S.students[0];S.plans[s.id]={sid:s.id,start:iso,s:114,a:1,n:5,dir:'up',mode:'fixed',rv:{s:1,a:1,n:15,dir:'down',mode:'fixed',start:iso}};}""")
    await A.goto(U + '#take'); await A.wait_for_timeout(600)
    if await A.locator('[data-act="fillall"]').count(): await A.click('[data-act="fillall"]'); await A.wait_for_timeout(500)

async def close_ovs(A):
    for _ in range(4):
        n = await A.locator('.ov').count()
        if not n: return
        b = A.locator('.ov').last.locator('[data-x="close"], [data-a="0"]')
        if await b.count(): await b.first.click(timeout=1500)
        else: await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
        await A.wait_for_timeout(150)

async def crawl(A, view, scope='body', depth=0):
    global clicked
    els = await A.locator(scope).locator(SEL).evaluate_all("els=>els.map((e,i)=>e.outerHTML.slice(0,160))")
    for i, html in enumerate(els):
        if any(s in html for s in SKIP): continue
        try:
            loc = A.locator(scope).locator(SEL).nth(i)
            if not await loc.count(): continue
            before = len(errs)
            await loc.click(timeout=1500); clicked += 1
            await A.wait_for_timeout(120)
            # نافذة تأكيد من الموقع: وافق
            ok = A.locator('.ov [data-a="1"]')
            if await ok.count(): await ok.first.click(timeout=1500); await A.wait_for_timeout(120)
            if depth == 0 and await A.locator('.ov').count():
                await crawl(A, view, '.ov >> nth=-1', 1)
            if len(errs) > before: deep.append((view, html, errs[before:]))
            await close_ovs(A)
            if depth == 0 and not (await A.evaluate("location.hash") or '').startswith('#' + view):
                await A.goto(U + '#' + view); await A.wait_for_timeout(300)
        except Exception as e:
            await close_ovs(A)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        c = await b.new_context(viewport={'width': 1100, 'height': 900}, accept_downloads=True)
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        await c.route('https://wa.me/**', lambda r: r.abort())
        A = await c.new_page()
        A.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        A.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'net::' not in m.text and 'fonts' not in m.text else None)
        A.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await A.add_init_script("window.print=()=>{};")
        await seed(A)
        n_portal = 0
        for v in ['take', 'stats', 'cases', 'exam', 'students', 'settings', 'help']:
            await A.goto(U + '#' + v); await A.wait_for_timeout(500)
            await crawl(A, v)
            # جولة ثانية على صفحة الطلاب بعد فتح ملف طالب
        n_admin = clicked
        # معلم على حلقة الطالب الأول
        await A.evaluate("""()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));const b=Object.keys(d).find(k=>k.endsWith('/app/students')&&d[k].list.length).split('/')[1];
          d['meta/access'].editors=['t@x.com'];d['meta/access'].hal={'t@x.com':[b]};const a=JSON.parse(localStorage.getItem('MOCKAUTH'));a['t@x.com']={pw:'123456',verified:true};
          localStorage.setItem('MOCKAUTH',JSON.stringify(a));localStorage.setItem('MOCKFS',JSON.stringify(d));sessionStorage.setItem('MOCKCUR','t@x.com')}""")
        await A.goto(U + '#take'); await A.reload(); await A.wait_for_timeout(3500)
        for v in ['take', 'stats', 'cases', 'exam', 'students', 'settings', 'help']:
            await A.goto(U + '#' + v); await A.wait_for_timeout(500)
            await crawl(A, v)
        n_teacher = clicked - n_admin
        print('clicked admin', n_admin, 'teacher', n_teacher)
        print('errors', len(errs))
        for v, h, e in deep[:30]: print(' ', v, '|', h[:110].replace('\n', ' '), '=>', e[:2])
        if errs and not deep: print(errs[:10])
        await b.close()
    sys.exit(1 if errs else 0)
asyncio.run(main())
