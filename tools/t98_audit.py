"""فحص الأخطاء التي وُجدت في المراجعة: التراجع، والانقطاع، والنقل، والترقية، والمسح، وحذف حلقة، والتزامن، والأسبوع، والفصل القادم، وكل الأسماء خيالية."""
from tlib import *

async def undo(b):
    c = await ctx(b, base(sun())); A = await login(c, 'a@x.com'); T = await login(c, 't2@x.com')
    await mark(A, 's1', 'p'); await A.wait_for_timeout(1200)
    await mark(T, 's3', 'p'); await T.wait_for_timeout(300); await mark(T, 's4', 'a'); await T.wait_for_timeout(1500)
    await A.evaluate("document.querySelector('#undo').click()"); await A.wait_for_timeout(1500)
    D = await dbs(A)
    ok('undo keeps others', rec(D, 'h2') == {'s3': 'p', 's4': 'a'}, D); ok('undo removes own', 's1' not in rec(D, 'h1'), rec(D, 'h1'))
async def undoterm(b):
    c = await ctx(b, base(sun(-3), 4, len=10)); A = await login(c, 'a@x.com'); await mark(A, 's1', 'p'); await A.wait_for_timeout(900)
    await A.evaluate("location.hash='settings'"); await A.wait_for_timeout(700)
    await A.evaluate("document.querySelector('[data-act=newterm]').click()"); await A.fill('#ntName', 'ثان'); await A.click('[data-x="go"]'); await yes(A); await A.wait_for_timeout(1500)
    await A.evaluate("document.querySelector('#undo').click()"); await A.wait_for_timeout(1200)
    ok('undo keeps new term', len((await dbs(A))['app/config']['terms']) == 2)
async def offline(b):
    c = await ctx(b, base(sun())); T = await login(c, 't1@x.com')
    # الخادم لا يرد: الحفظ يصل إلى الجهاز ولا ينتهي الوعد
    await T.evaluate("window.__off=1")
    await mark(T, 's1', 'p'); await T.wait_for_timeout(2500); await mark(T, 's2', 'a'); await T.wait_for_timeout(2500)
    ok('offline second mark queued', rec(await dbs(T), 'h1') == {'s1': 'p', 's2': 'a'}, rec(await dbs(T), 'h1'))
async def move(b):
    d = base(sun(-1), 2); d['app/config']['lock'] = False; d['wks/w1'] = {'term': 't1'}; H = {'n': [78, 1, 78, 40], 'ng': '5'}
    d['bt/h1/weeks/w1'] = {'rec': {'jalsa@0': {'s1': 'p'}}}
    d['bt/h2/weeks/w1'] = {'rec': {'jalsa@0': {'s3': 'p', 's4': 'p'}}, 'hz': {'jalsa@0': {'s3': H}}}
    c = await ctx(b, d); A = await login(c, 'a@x.com', 'students')
    await A.select_option('[data-mv="s3"]', 'h1'); await A.wait_for_timeout(1500)
    await A.goto(U + '?r=1#take'); await A.wait_for_timeout(2800)
    ok('move keeps hifz', (await A.evaluate(S))['all']['w1'].get('hz', {}).get('jalsa@0', {}).get('s3', {}).get('n') == H['n'])
    await A.evaluate("()=>{const x=__shd();x.S.all.w1.rec['jalsa@0'].s2='p';x.persist('weeks/w1',()=>x.S.all.w1)}"); await A.wait_for_timeout(1300)
    ok('move keeps hifz on server', ((await dbs(A))['bt/h1/weeks/w1'].get('hz') or {}).get('jalsa@0', {}).get('s3', {}).get('ng') == '5')
async def promote(b):
    d = base(sun(-3), 4, len=10)
    for w in ('w1', 'w2'):
        d['wks/' + w] = {'term': 't1'}
        for h, L in (('h1', ['s1', 's2']), ('h2', ['s3', 's4'])):
            d[f'bt/{h}/weeks/{w}'] = {'rec': {'jalsa@0': {s: 'p' for s in L}}, 'hz': {'jalsa@0': {s: {'n': [78, 1, 78, 40], 'ng': '5'} for s in L}}}
    c = await ctx(b, d); A = await login(c, 'a@x.com', 'settings')
    await A.evaluate("document.querySelector('[data-act=newterm]').click()"); await A.fill('#ntName', 'ثان'); await A.check('#ntPro'); await A.click('[data-x="go"]'); await yes(A); await A.wait_for_timeout(2500)
    D = await dbs(A); where = {x['id']: h for h in ('h1', 'h2') for x in D[f'bt/{h}/app/students']['list'] if not x.get('arch')}
    ok('promotion moves someone', any(where.get(s) != h for s, h in (('s1', 'h1'), ('s3', 'h2')) if s in where), where)
    ok('promotion moves history', where and all(rec(D, h).get(s) == 'p' for s, h in where.items()), where)
async def delhal(b):
    d = base(sun(-1), 2); d['bt/h2/weeks/w1'] = {'rec': {'jalsa@0': {'s3': 'p', 's4': 'p'}}}; d['wks/w1'] = {'term': 't1'}
    c = await ctx(b, d); A = await login(c, 'a@x.com', 'students')
    for s in ('s3', 's4'): await A.evaluate(f"document.querySelector('[data-arch={s}]').click()"); await A.wait_for_timeout(300)
    await A.evaluate("document.querySelector('[data-bdel=h2]').click()"); await yes(A); await A.wait_for_timeout(1500)
    await A.goto(U + '?r=1#students'); await A.wait_for_timeout(2800); Z = await A.evaluate(S)
    ok('archived survive halaqa delete', len(Z['students']) == 4 and Z['all']['w1']['rec']['jalsa@0'].get('s3') == 'p')
async def cut(b):
    d = base(sun(0), 1); d['bt/h1/plans/s1'] = {'sid': 's1', 's': 114, 'a': 1, 'dir': 'up', 'n': 15, 'mode': 'fixed', 'start': sun(0)}
    c = await ctx(b, d); T = await login(c, 't1@x.com'); await mark(T, 's1', 'p'); await T.wait_for_timeout(300)
    await T.evaluate("document.querySelector('[data-hz=s1]').click()"); await T.select_option('#ns1', '114'); await T.select_option('#ns2', '114'); await T.evaluate("(()=>{const e=document.getElementById('na2');e.value=[...e.options].find(o=>o.index===3)?.value||e.options[3].value;e.dispatchEvent(new Event('change',{bubbles:true}))})()")
    await T.click('.hzd [data-x="save"]'); await T.wait_for_timeout(1200)
    h = [v for d in ((await dbs(T))['bt/h1/weeks/w1'].get('hz') or {}).values() for v in d.values()]
    ok('shorter range drops extra suras', h and 'n2' not in h[0], h)
async def clear(b):
    d = base(sun(0), 1); d['wks/w1'] = {'term': 't1'}; d['bt/h1/weeks/w1'] = {'rec': {KD: {'s1': 'p', 's2': 'p'}}}; d['bt/h2/weeks/w1'] = {'rec': {KD: {'s3': 'p', 's4': 'a'}}}
    c = await ctx(b, d); A = await login(c, 's@x.com'); await A.click('[data-tv="ring"]'); await A.wait_for_timeout(400); await A.click('[data-hb="h1"]'); await A.wait_for_timeout(400)
    await A.evaluate("document.querySelector('[data-act=clearsess]').click()"); q = await A.evaluate("document.querySelector('.ov .dlg p').textContent"); await yes(A); await A.wait_for_timeout(1200)
    D = await dbs(A); ok('clear one halaqa', not rec(D, 'h1') and rec(D, 'h2') == {'s3': 'p', 's4': 'a'}); ok('clear names it', 'الأولى' in q, q)
async def together(b):
    c = await ctx(b, base(sun(0), 1)); T = await login(c, 't1@x.com'); A = await login(c, 's@x.com')
    await mark(T, 's1', 'p'); await T.wait_for_timeout(250); await mark(A, 's2', 'a'); await T.wait_for_timeout(2500)
    ok('two at once', rec(await dbs(T), 'h1') == {'s1': 'p', 's2': 'a'}, rec(await dbs(T), 'h1'))
async def newweek(b):
    d = base(sun(-1), 1); d['app/config']['lock'] = False
    c = await ctx(b, d); T = await login(c, 't1@x.com'); await mark(T, 's1', 'p'); await T.wait_for_timeout(800)
    await T.evaluate("firebase.firestore().doc('app/config').update({zz:1})"); await T.wait_for_timeout(600); await mark(T, 's2', 'a'); await T.wait_for_timeout(1200)
    ok('stays in this week', rec(await dbs(T), 'h1', 'w2') == {'s1': 'p', 's2': 'a'}, [k for k in await dbs(T) if 'weeks' in k])
async def future(b):
    c = await ctx(b, base(sun(-1), 2, len=10)); A = await login(c, 'a@x.com', 'settings')
    await A.evaluate("document.querySelector('[data-act=newterm]').click()"); await A.fill('#ntName', 'ثان'); await A.click('[data-x="go"]'); await yes(A); await A.wait_for_timeout(1500)
    T = await login(c, 't1@x.com'); await mark(T, 's1', 'p'); await T.wait_for_timeout(1300); D = await dbs(T)
    ok('today stays in running term', rec(D, 'h1', 'w2') == {'s1': 'p'}, [k for k in D if 'weeks' in k])
run(undo, undoterm, offline, move, promote, delhal, cut, clear, together, newweek, future)
