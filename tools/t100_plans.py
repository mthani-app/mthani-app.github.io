"""القوالب، والخطة التي تتبع التسميع، والتثبيت المستقل، وصفحة الطالب، والتقرير، ورسائل أولياء الأمور، والأقسام المطوية."""
from tlib import *
AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
TD = (datetime.date.today().weekday() + 1) % 7
async def follow(b):
    # خطة بخمسة أسطر من الناس، سمّع في اليوم الأول فقط، وغاب التسميع بعده
    d = base(sun(-1), 2, len=10); d['wks/w1'] = {'term': 't1'}
    P = {'sid': 's1', 's': 78, 'a': 1, 'dir': 'up', 'n': 5, 'mode': 'fixed', 'start': sun(-1), 'fl': 1}
    d['bt/h1/plans/s1'] = P; d['bt/h1/plans/s2'] = {**P, 'sid': 's2'}; del d['bt/h1/plans/s2']['fl']
    d['bt/h1/weeks/w1'] = {'rec': {'jalsa@0': {'s1': 'p', 's2': 'p'}}, 'hz': {'jalsa@0': {'s1': {'n': [78, 1, 78, 9], 'ng': '5'}, 's2': {'n': [78, 1, 78, 9], 'ng': '5'}}}}
    c = await ctx(b, d); T = await login(c, 't1@x.com')
    pos = lambda s: T.evaluate(f"(()=>{{const st=__mt.stu('{s}');const z=__mt.stopOf(st);return z.g}})()")
    ok('position after last recitation', await pos('s1') == await pos('s2'))
    await mark(T, 's1', 'p'); await T.wait_for_timeout(300); await T.evaluate("document.querySelector('[data-hz=s1]').click()"); await T.wait_for_timeout(300)
    v = await T.evaluate("['ns1','na1','ts1','ta1'].map(i=>(document.getElementById(i)||{}).value)")
    ok('ward waits for the student', v[0] == '78' and v[1].translate(AR) == '10', v); ok('tathbeet prefilled', v[2] == '78' and v[3].translate(AR) == '1', v)
    await T.click('.hzd [data-gr="t|4"]'); await T.click('.hzd [data-x="save"]'); await T.wait_for_timeout(1300)
    h = (await dbs(T))['bt/h1/weeks/w2']['hz'][KD]['s1']; ok('tathbeet saved alone', h.get('t', [0])[0] == 78 and h.get('tg') == '4' and 'r' not in h, h)
async def templates(b):
    d = rich(); c = await ctx(b, d); A = await login(c, 'a@x.com', 'students')
    await A.click('[data-tpls]'); await A.click('[data-cp="r2"]'); await A.fill('#tpNm', 'طلاب الابتدائي'); await A.select_option('#plN', '15'); await A.click('.ov:last-child [data-x="save"]'); await A.wait_for_timeout(1000)
    C = (await dbs(A))['app/config']['ptpl']; ok('template saved', len(C) == 1 and C[0]['name'] == 'طلاب الابتدائي' and C[0]['pl']['n'] == 15 and C[0]['pl']['rv']['n'] == 15, C)
    z = await A.evaluate("(()=>{const o={};['s1','s2','s6'].forEach(i=>{const x=__mt.stopOf(__mt.stu(i));o[i]=x&&x.g});return o})()")
    await A.click(f'[data-use="{C[0]["id"]}"]'); await A.click('[data-hl="h1"]'); await A.locator('[data-pk="s3"]').uncheck(); await A.wait_for_timeout(200)
    ok('count on button', 'تطبيق على ٥ طلاب' in await A.inner_text('.ov .dlg')); await A.click('.ov [data-x="go"]'); await A.wait_for_timeout(1800)
    D = await dbs(A); p1 = D['bt/h1/plans/s1']; g = await A.evaluate("(()=>__mt.gix?__mt.gix(%d,%d):null)()" % (p1['s'], p1['a']))
    ok('continues from position', (g is None or g == z['s1']) and p1['n'] == 15 and p1['s'] <= 78 and p1['rv']['n'] == 15, (g, z, p1)); ok('old plan kept', len(p1['old']) == 1 and p1['old'][0]['n'] == 8)
    ok('unchecked untouched', D['bt/h1/plans/s3']['n'] == 8 and 'old' not in D['bt/h1/plans/s3']); ok('student with no plan starts at template', D['bt/h1/plans/s6']['s'] == 114)
    ok('other halaqa untouched', D['bt/h2/plans/s7']['n'] == 8)
    await A.click('.stn[data-prof="s1"]'); await A.wait_for_timeout(500); t = await A.inner_text('.dlg.wide')
    ok('student page', all(x in t for x in ('التسميع القادم', 'أسابيع', 'حضور الفصل', 'التثبيت')) and await A.locator('.amap i').count() > 30)
async def report(b):
    d = rich(); c = await ctx(b, d); A = await login(c, 's@x.com', 'stats'); t = await A.inner_text('#main'); ok('report shown', 'وصل إلى' in t and 'NaN' not in t and 'undefined' not in t)
    n = await A.evaluate("(()=>{let k=0;Object.values(__mt.S().all).forEach(w=>Object.values(w.hz||{}).forEach(x=>Object.values(x).forEach(h=>{if(h.n&&h.ng!=='1')k++})));return k})()"); ok('has data', n > 100, n)
    await A.evaluate("document.querySelector('[data-hzr]').click()"); await A.wait_for_selector('.dlg img'); ok('report picture', True)
async def messages(b):
    c = await ctx(b, rich()); A = await login(c, 'a@x.com', 'settings')
    await A.fill('[data-msgt="week"]', 'أهلاً [الاسم] [الحضور]\nالحفظ: [الحفظ]\nالصفحة:\n[الرابط]\n[الجهة]'); await A.press('[data-msgt="week"]', 'Tab'); await A.wait_for_timeout(1000)
    ok('text saved', (await dbs(A))['app/config']['msgs']['week'].startswith('أهلاً'))
    await A.evaluate("location.hash='students'"); await A.wait_for_timeout(400); await A.evaluate("navigator.clipboard.writeText=async t=>{window.__c=t}"); await A.click('[data-pmsgs]'); await A.click('[data-copy="s6"]'); await A.wait_for_timeout(200)
    m = await A.evaluate("window.__c"); ok('filled, empty lines dropped', m.startswith('أهلاً ياسر حمد') and '[' not in m and 'الصفحة' not in m and 'الحفظ:' not in m, m); ok('marked sent', 'أُرسلت ١ من ١٢' in await A.inner_text('.ov .dlg'))
    await A.click('[data-md="term"]'); await A.click('[data-copy="s1"]'); await A.wait_for_timeout(200); m = await A.evaluate("window.__c"); ok('term summary', 'وصل إلى' in m and 'المراجعة' in m and '#p-tk0' in m, m)
    await A.wait_for_timeout(4500); P = await c.new_page(); await P.goto(U + '#p-tk0'); await P.wait_for_timeout(1500); PT = await P.inner_text('#main'); ok('student page: plan, achievement, attendance only', 'إنجاز مقرر' in PT and 'نسبة الحضور' in PT and not any(x in PT for x in ['ملخص الفصل', 'الترتيب', 'نقاط']), PT[:400])
    await A.evaluate("document.querySelector('.ov').remove();location.hash='settings'"); await A.wait_for_timeout(400)
    await A.fill('[data-pt="g5"]', '9'); await A.press('[data-pt="g5"]', 'Tab'); await A.wait_for_timeout(300); await yes(A); await A.wait_for_timeout(1000); ok('hifz points change', (await dbs(A))['app/config']['points']['g5'] == 9)
async def foldsT(b):
    c = await ctx(b, rich()); p = await c.new_page(); await p.goto(U); await p.evaluate("localStorage.setItem('KEEPFOLDS','1')"); await p.close()
    A = await login(c, 'a@x.com', 'settings'); ok('settings start closed', await A.locator('.setw .fold[open]').count() == 0 and await A.locator('.setw .fold').count() > 12)
    await A.click('.fold[data-fold="set-التنبيهات"]>summary'); await A.wait_for_timeout(500); await A.goto(U + '?r=1#settings'); await A.wait_for_timeout(2600)
    ok('open state stays', await A.locator('.fold[data-fold="set-التنبيهات"][open]').count() == 1)
    await A.evaluate("location.hash='students'"); await A.wait_for_timeout(400); ok('halaqat closed', await A.locator('.stl:visible').count() == 0); await A.fill('#stQ', 'فيصل'); await A.wait_for_timeout(500); ok('search opens the right one', await A.locator('.stl:visible').count() == 1)
    await A.fill('#stQ', ''); await A.wait_for_timeout(500); ok('clear closes again', await A.locator('.stl:visible').count() == 0)
run(follow, templates, report, messages, foldsT)
