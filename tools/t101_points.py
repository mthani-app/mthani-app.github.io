"""t101: نقاط الحضور منفصلة عن نقاط التسميع في التحضير والملف والإحصائيات، وصفحة الطالب بلا إحصائيات."""
from tlib import *
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        d = base(sun(0)); d['app/config']['points'] = {'p': 3, 'a': -2, 'g5': 7}
        d['bt/h1/app/students']['list'][0]['portal'] = 'tok1'
        c = await ctx(b, d)
        hz = {KD: {'s1': {'n': [114, 1, 114, 6], 'ng': '5'}}}
        p0 = await c.new_page(); await p0.goto(U)
        await p0.evaluate("([h])=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));d['wks/w1']={term:'t1'};d['bt/h1/weeks/w1']={term:'t1',rec:{[Object.keys(h)[0]]:{s1:'p',s2:'a'}},hz:h};localStorage.setItem('MOCKFS',JSON.stringify(d))}", [hz]); await p0.close()
        A, T = await asyncio.gather(login(c, 's@x.com'), login(c, 't1@x.com'))
        # المشرف: النقاط منفصلة
        row = await A.inner_text('.row[data-n="سالم أحمد"] .nm')
        ok('day row splits', 'حضور' in row and 'تسميع' in row and '٣' in row and '٧' in row and '١٠' not in row, row)
        ok('absent has no recitation points', 'تسميع' not in await A.inner_text('.row[data-n="سعد علي"] .nm'))
        z = await A.inner_text('#main .tk .sum'); ok('day totals', 'نقاط الحضور: ١' in z and 'نقاط التسميع: ٧' in z, z)
        await A.evaluate("location.hash='stats'"); await A.wait_for_timeout(600)
        t = await A.evaluate("[...document.querySelectorAll('#main table')][0].innerText"); ok('sup stats split', 'نقاط الحضور' in t and 'نقاط التسميع' in t and 'سالم' in t, t)
        await A.click('[data-prof=s1] >> nth=0'); await A.wait_for_timeout(300)
        k = await A.inner_text('.ov .kpis >> nth=0'); ok('sup profile split', 'نقاط الحضور' in k and 'نقاط التسميع' in k, k)
        # المعلم: بلا نقاط ولا إحصائيات، ويرى إنجاز طلابه وحضورهم
        m = await T.inner_text('#main'); ok('teacher day: no points', 'نقاط' not in m and await T.locator('.pts').count() == 0, m)
        await T.click('[data-note=s1]'); m = await T.inner_text('.ov'); ok('note without points', 'ملاحظة' in m and 'نقاط' not in m, m)
        await T.fill('#nNote', 'جيد'); await T.click('.ov [data-x=save]'); await T.wait_for_timeout(300); ok('note saved', 'جيد' in await T.inner_text('#main'))
        await T.click('[data-act=expsess]'); await T.wait_for_timeout(1200); ok('export opens', await T.locator('.ov img').count() == 1); await T.click('.ov [data-x=close]')
        ok('nav label', await T.inner_text('#nav [data-v=stats]') == 'الإنجاز')
        await T.evaluate("location.hash='stats'"); await T.wait_for_timeout(700); m = await T.inner_text('#main')
        ok('teacher page', 'سالم' in m and 'سعد' in m and 'نسبة الحضور' in m and 'فهد' not in m and not any(x in m for x in ['نقاط', 'إحصائيات', 'الأعلى']), m)
        await T.click('[data-prof=s1]'); await T.wait_for_timeout(300); ok('teacher profile: no points', 'نقاط' not in await T.evaluate("document.querySelector('.ov').textContent"))
        await T.wait_for_timeout(4800)
        doc = json.dumps((await dbs(T)).get('portal/tok1'), ensure_ascii=False)
        ok('portal written', doc != 'null'); D = json.loads(doc) or {}
        ok('portal data has no points', D.get('pct') == 1 and not [x for x in ('rk', 'rkn', 'ts', 'ap', 'tp', 'bp', 'pts') if x in D], list(D))
        P = await c.new_page(); P.on('pageerror', lambda e: ERR.append(str(e))); await P.goto(U + '#p-tok1'); await P.wait_for_timeout(1500); m = await P.inner_text('#main')
        bad = ['نقاط', 'الترتيب', 'ملخص الفصل', 'undefined', 'NaN']
        ok('student page', 'نسبة الحضور' in m and 'السجل' in m and not any(x in m for x in bad), m)
        # صفحة محفوظة بالشكل القديم قبل التحديث: لا تظهر فيها الإحصائيات
        await P.evaluate("()=>{const d=JSON.parse(localStorage.getItem('MOCKFS')),x=d['portal/tok1'];Object.assign(x,{pct:.5,pts:9,rk:1,rkn:2,c:{p:1},ty:1,tn:1,ts:{a:1,of:2}});localStorage.setItem('MOCKFS',JSON.stringify(d))}"); await P.reload(); await P.wait_for_timeout(1500); m = await P.inner_text('#main')
        ok('old saved page hides stats', 'سالم' in m and not any(x in m for x in bad), m)
        print('errs', ERR); await b.close()
asyncio.run(main()); sys.exit(1 if BAD or ERR else 0)
