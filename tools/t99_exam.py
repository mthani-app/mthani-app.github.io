"""الاختبار النهائي: يفتحه المشرف ويقفله، ويختبر المعلم طلاب حلقته فقط، وتبقى الدرجات بعد القفل والتحديث."""
from tlib import *
SH = os.environ.get('SHOT')
async def shot(p, n, full=True):
    if SH: await p.wait_for_timeout(500); await p.screenshot(path=f'{SH}/{n}.png', full_page=full)
async def exam(b):
    d = base(sun(-3), 4, len=4); d['app/config']['batches'][0]['t'] = 'أبو سعد'
    c = await ctx(b, d); T = await login(c, 't1@x.com', 'exam')
    vis = lambda p: p.evaluate("!document.querySelector('#nav [data-v=exam]').hidden")
    ok('locked: teacher cannot start', await T.locator('[data-xs]:not([disabled])').count() == 0 and 'مقفل' in await T.inner_text('#main'))
    await T.goto(U + '#take'); await T.wait_for_timeout(400); ok('locked: hidden for teacher', not await vis(T))
    A = await login(c, 's@x.com', 'exam'); ok('supervisor sees page', await vis(A)); await shot(A, 'ex_sup0')
    await A.click('[data-xset="h1|1"]'); await A.wait_for_timeout(1500); await T.wait_for_timeout(600)
    ok('open saved', (await dbs(A))['app/config']['exam'] == {'t1': {'h1': 1}}); ok('teacher sees it', await vis(T) and 'الاختبار النهائي مفتوح' in await T.inner_text('#main'))
    await shot(T, 'ex_note', False)
    await T.click('.note a[href="#exam"]'); await T.wait_for_timeout(700); ok('only own halaqa', await T.locator('[data-xs]').count() == 2)
    await T.click('[data-xs="s1"]'); await T.wait_for_timeout(300)
    for k, f, n in ((0, 'e', 2), (1, 'h', 4), (2, 'e', 1)):
        for _ in range(n): await T.click(f'[data-xk="{k}"] [data-xi="{f}"]')
    await T.click('[data-xk="2"] [data-xd="e"]'); await T.select_option('[data-xk="0"] [data-xf="t"]', 'حفظ'); await T.fill('[data-xk="0"] [data-xf="w"]', 'النبأ ١–١٠')
    await T.wait_for_timeout(300); await shot(T, 'ex_one')
    ok('grade 50-2-1', 'بدرجة ٤٧' in await T.inner_text('.xend'), await T.inner_text('.xend'))
    await T.click('[data-xfin]'); await T.wait_for_timeout(1500); await shot(T, 'ex_done')
    r = (await dbs(T))['bt/h1/app/exam']['m']['t1_s1']; ok('saved in own halaqa', r['d'] == 1 and r['s'][0] == {'t': 'حفظ', 'w': 'النبأ ١–١٠', 'e': 2, 'h': 0}, r)
    await T.click('.xend [data-xs="s2"]'); await T.wait_for_timeout(200); await T.click('[data-xk="0"] [data-xi="e"]'); await T.wait_for_timeout(1200)
    await A.wait_for_timeout(400); ok('supervisor sees progress', 'اختُبر ١ من ٢' in await A.inner_text('#main'), await A.inner_text('.xl')); await shot(A, 'ex_sup1')
    await A.click('[data-xset="h1|0"]'); await A.locator('.dlg [data-a="1"]').click(); await A.wait_for_timeout(1500)
    await T.wait_for_timeout(500); ok('closed: buttons off', await T.locator('[data-xi]:not([disabled])').count() == 0)
    await T.evaluate("document.querySelector('[data-xk=\"0\"] [data-xi=e]').disabled=false;document.querySelector('[data-xk=\"0\"] [data-xi=e]').click()"); await T.wait_for_timeout(1200)
    ok('closed: no change saved', (await dbs(T))['bt/h1/app/exam']['m']['t1_s2']['s'][0]['e'] == 1)
    await T.goto(U + '?r=1#exam'); await T.wait_for_timeout(2600); ok('grades stay after reload', '٤٧' in await T.inner_text('#main')); await shot(T, 'ex_closed')
    O = await login(c, 't2@x.com', 'exam'); ok('other teacher sees nothing of h1', 'سالم' not in await O.inner_text('#main') and not (await O.evaluate(S)).get('exam'))
    A2 = A; await A2.click('[data-xb="h1"]'); await A2.wait_for_timeout(300); await A2.click('[data-xrep]'); await A2.wait_for_selector('.dlg img'); await shot(A2, 'ex_rep', False)
async def moved(b):
    d = base(sun(-1), 2); d['bt/h2/app/exam'] = {'m': {'t1_s3': {'sid': 's3', 't': 't1', 'd': 1, 's': [{'t': '', 'w': '', 'e': 1, 'h': 0}] * 5}}}
    c = await ctx(b, d); A = await login(c, 'a@x.com', 'students'); await A.select_option('[data-mv="s3"]', 'h1'); await A.wait_for_timeout(1600)
    ok('grade moves with student', 't1_s3' in (await dbs(A)).get('bt/h1/app/exam', {}).get('m', {}))
run(exam, moved)
