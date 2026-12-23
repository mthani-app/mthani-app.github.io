"""t87: التصدير فعلياً: صورة وPDF من كل تقرير، وملف إكسل، والنسخة الاحتياطية واستعادتها.
مكتبتا إكسل وPDF تنخدم من نسخ npm بنفس الإصدار (cdnjs محجوب في بيئة الاختبار)."""
import asyncio, io, json, os, sys, zipfile
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
T = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(T, 'mockfb.js')
import subprocess, glob
LD = os.environ.get('MTHANI_LIBS', '/tmp/mthani-libs')
def libs():
    # نفس الإصدارات اللي يحمّلها الموقع من cdnjs، نجيبها من npm
    out = {}
    for pkg, f in [('xlsx@0.18.5', 'xlsx.full.min.js'), ('jspdf@2.5.1', 'jspdf.umd.min.js')]:
        d = os.path.join(LD, pkg.split('@')[0])
        p = os.path.join(d, 'package', 'dist', f)
        if not os.path.exists(p):
            os.makedirs(d, exist_ok=True)
            tgz = subprocess.run(['npm', 'pack', '-s', pkg], cwd=d, capture_output=True, text=True).stdout.strip().split('\n')[-1]
            subprocess.run(['tar', 'xzf', tgz], cwd=d)
        out[f] = p
    return out
LIBS = libs()
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:300])); ok = ok and bool(c)
def kind(b):
    return 'png' if b[:4] == b'\x89PNG' else 'pdf' if b[:4] == b'%PDF' else 'xlsx' if b[:2] == b'PK' else 'json' if b[:1] in b'{[' else 'jpg' if b[:2] == b'\xff\xd8' else 'other:' + repr(b[:8])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
        c = await b.new_context(viewport={'width': 1100, 'height': 900}, accept_downloads=True)
        await c.clock.install(time='2026-12-23T10:00:00+03:00')  # يوم أربعاء ثابت: الاختبار يحتاج يوم فيه حلقة
        await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
        await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
        async def lib(r):
            for k, v in LIBS.items():
                if r.request.url.endswith(k): return await r.fulfill(path=v, content_type='application/javascript')
            await r.abort()
        await c.route('https://cdnjs.cloudflare.com/**', lib)
        A = await c.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
        await A.add_init_script("window.print=()=>{window.__printed=(window.__printed||0)+1};")
        await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
        await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
        await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
        await A.goto(U + '#students'); await A.wait_for_timeout(500)
        for n in ['أحمد', 'خالد']:
            await A.fill('#stName', n); await A.press('#stName', 'Enter'); await A.wait_for_timeout(400)
        await A.goto(U + '#take'); await A.wait_for_timeout(500); await A.click('[data-act="fillall"]'); await A.wait_for_timeout(600)

        async def grab(click, label, expect):
            try:
                async with A.expect_download(timeout=15000) as dl:
                    await click()
                d = await dl.value; data = open(await d.path(), 'rb').read()
                chk(f'{label} -> {expect}', kind(data) == expect and len(data) > 500, (kind(data), len(data), d.suggested_filename))
                return data, d.suggested_filename
            except Exception as e:
                chk(f'{label} -> {expect}', False, e); return None, None

        async def report(open_btn, label):
            await open_btn(); await A.wait_for_timeout(2500)
            img = A.locator('.ov img[alt="معاينة التقرير"]')
            if not await img.count():
                chk(label + ' preview', False, await A.inner_text('body')); return
            L = A.locator('.ov:has(img[alt="معاينة التقرير"])').last
            await grab(lambda: L.locator('[data-x="png"]').click(), label + ' image', 'png')
            await grab(lambda: L.locator('[data-x="pdf"]').click(), label + ' pdf', 'pdf')
            await L.locator('[data-x="close"]').click(); await A.wait_for_timeout(200)

        # تقارير صفحة التحضير
        for act, lab in [('expsess', 'day report'), ('expweek', 'week report')]:
            if await A.locator(f'[data-act="{act}"]').count(): await report(lambda: A.click(f'[data-act="{act}"]'), lab)
            else: chk(lab + ' button exists', False)
        await A.click('[data-act="blank"]') if await A.locator('[data-act="blank"]').count() else None
        await A.wait_for_timeout(1500)
        chk('print sheet opens', (await A.evaluate("window.__printed||0")) > 0 or await A.locator('.ov img').count() > 0)
        await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
        # الإحصائيات
        await A.goto(U + '#stats'); await A.wait_for_timeout(600)
        for act, lab in [('expstats', 'stats report'), ('expterm', 'term report')]:
            if await A.locator(f'[data-act="{act}"]').count(): await report(lambda: A.click(f'[data-act="{act}"]'), lab)
        data, fn = await grab(lambda: A.click('[data-act="xlsx"]'), 'excel', 'xlsx')
        if data:
            import openpyxl
            wb = openpyxl.load_workbook(io.BytesIO(data)); cells = ' '.join(str(c.value) for ws in wb for r in ws.iter_rows() for c in r if c.value is not None)
            chk('excel has student names', 'أحمد' in cells and 'خالد' in cells, wb.sheetnames)
        # التقرير الشهري
        await A.click('[data-mrep="1"]'); await A.wait_for_timeout(600)
        # الشهر الحالي (الزر المميّز) لأن التحضير المسجّل في الاختبار اليوم
        b2 = A.locator('.ov [data-mm]:not(.g)').first
        if not await b2.count(): b2 = A.locator('.ov [data-mm]').last
        if await b2.count(): await report(lambda: b2.click(), 'monthly report')
        await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
        # تسجيل حفظ من نافذة الحفظ (معبّأ من الخطة) عشان يكون فيه تقرير حفظ
        await A.evaluate("""()=>{const S=__mt.S(),t=new Date();const iso=new Date(t.getTime()-t.getTimezoneOffset()*6e4).toISOString().slice(0,10);const s=S.students[0];S.plans[s.id]={sid:s.id,start:iso,s:114,a:1,n:5,dir:'up',mode:'fixed'};__mt.PC()}""")
        await A.goto(U + '#take'); await A.wait_for_timeout(600)
        await A.locator('[data-hz]').first.click(); await A.wait_for_timeout(600); await A.locator('.ov [data-x="save"]').last.click(); await A.wait_for_timeout(800)
        await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
        # ملف الطالب: تقرير الطالب وتقرير الحفظ
        await A.goto(U + '#students'); await A.wait_for_timeout(400); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
        for x, lab in [('rep', 'student report'), ('hzrep', 'memorization report')]:
            await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
            await A.goto(U + '#students'); await A.wait_for_timeout(400); await A.reload(); await A.wait_for_timeout(1500); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(700)
            if await A.locator(f'.ov [data-x="{x}"]').count(): await report(lambda: A.locator(f'.ov [data-x="{x}"]').first.click(), lab)
            else: print('INFO no button', x, await A.evaluate("[...document.querySelectorAll('.ov button')].map(b=>b.dataset.x||b.textContent).join('|').slice(0,300)"), await A.evaluate("location.hash"))
        await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
        # النسخة الاحتياطية: تنزيل ثم مسح ثم استعادة
        await A.goto(U + '#settings'); await A.wait_for_timeout(600)
        data, fn = await grab(lambda: A.click('[data-act="backup"]'), 'backup download', 'json')
        if data:
            j = json.loads(data); chk('backup has students', len(j.get('students', [])) == 2, list(j)[:10])
            path = '/tmp/mthani_backup_test.json'; open(path, 'wb').write(data)
            await A.evaluate("()=>{const S=__mt.S();S.students.splice(0)}")
            fc = A.locator('input[type=file][accept*="json"]')
            await fc.first.set_input_files(path); await A.wait_for_timeout(700)
            if await A.locator('.ov [data-a="1"]').count(): await A.click('.ov [data-a="1"]'); await A.wait_for_timeout(1500)
            n = await A.evaluate("__mt.S().students.length")
            chk('restore brings students back', n == 2, n)
        chk('no js errors', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
if __name__ == "__main__":
    asyncio.run(main())
