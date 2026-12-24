"""t94: شكل الحلقة: المؤشر والبطاقة على نفس الطالب دائماً، والتحديث الجزئي يطابق الرسم الكامل
(طلاب بخطة وبدون خطة، وحلقات فيها طالب وطالبان، وضغطات عشوائية)."""
import asyncio, datetime, os, random, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 'http://localhost:8769/demo/'
ok = True
def chk(n, c, x=''):
    global ok
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(x)[:600]), flush=True); ok = ok and bool(c)

PREP = """()=>{const S=__mt.S(),B={};S.students.forEach(s=>(B[s.b]=B[s.b]||[]).push(s));const K=Object.keys(B);
const keep=[...B[K[0]].slice(0,2),...B[K[1]].slice(0,1),...B[K[2]]];S.students=S.students.filter(s=>keep.includes(s));
S.students.forEach((s,i)=>{if(i%2)delete S.plans[s.id]});__mt.PC();__mt.render()}"""
SAME = """async()=>{const m=document.querySelector('#main'),N=()=>{const t=m.querySelector('.tk').cloneNode(true);t.querySelectorAll('.gh,.glp').forEach(e=>e.remove());t.querySelectorAll('.scn').forEach(e=>e.innerHTML='');t.querySelectorAll('.gz').forEach(e=>e.classList.remove('gz'));t.querySelectorAll('[class]').forEach(e=>e.className=[...e.classList].filter(c=>c!=='init').join(' '));t.querySelectorAll('[style]').forEach(e=>e.removeAttribute('style'));t.normalize();return t.outerHTML.replace(/ (style|class|open)=""/g,'')};
const a=N();m.querySelector('.tk').remove();__mt.render();await new Promise(r=>setTimeout(r,60));const b=N();if(a===b)return '';let i=0;while(a[i]===b[i])i++;return a.slice(Math.max(0,i-80),i+120)+' <> '+b.slice(Math.max(0,i-80),i+120)}"""
POS = """()=>{const o=document.querySelector('.seat.on'),c=document.querySelector('.cursor'),n=document.querySelector('.curc .lnk,.curc [data-prof]');if(!o)return 'no selected seat';
const a=o.querySelector('.av').getBoundingClientRect(),z=c.getBoundingClientRect();const d=Math.hypot(a.left+a.width/2-z.left-z.width/2,a.top+a.height/2-z.top-z.height/2);
const id=document.querySelector('.curc [data-prof]').dataset.prof;return d<3&&id===o.dataset.pick?'':`distance ${d} card ${id} seat ${o.dataset.pick}`}"""

async def run(p, seed, steps):
    R = random.Random(seed); errs = []
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c = await b.new_context(viewport={'width': 1280, 'height': 900}, service_workers='block')
    src = open(os.path.join(ROOT, 'demo', 'index.html'), encoding='utf-8').read()
    gate = '(window.firebase && window.firebase.__mock ? { S: () => S, stu,'
    assert src.count(gate) == 1
    src = src.replace(gate, '(true ? { S: () => S, render, stu,')
    await c.route(U, lambda r: r.fulfill(body=src, content_type='text/html; charset=utf-8'))
    await c.route('https://**/*', lambda r: r.abort())
    A = await c.new_page()
    A.on('pageerror', lambda e: errs.append(str(e))); A.on('console', lambda m: m.type == 'error' and 'ERR_' not in m.text and errs.append(m.text))
    await A.clock.set_fixed_time(datetime.datetime(2026, 12, 23, 9))
    await A.goto(U + '#take'); await A.wait_for_timeout(1200); await A.evaluate(PREP); await A.wait_for_timeout(700)
    # حالة عزام: طالب بخطة وطالب بدون، نروح ونرجع
    bad = []
    for i in (1, 0, 1, 0):
        await A.evaluate('i=>document.querySelectorAll(".seat")[i].click()', i); await A.wait_for_timeout(420)
        w = await A.evaluate(POS) or await A.evaluate('i=>document.querySelectorAll(".seat")[i].classList.contains("on")?"":"not picked"', i)
        if w: bad.append((i, w))
    chk(f'[{seed}] cursor follows between student with and without plan', not bad, bad)
    bad = []; diff = []; log = []
    for k in range(steps):
        q = R.choice(['.seat', '.seat', '.seat', '.curc [data-st]', '.curc [data-st]', '.curc [data-tas]:not(:disabled)', '[data-hb]', '.strip .chip', '#undo:not([hidden])', '[data-fill]'])
        n = await A.evaluate('([q,r])=>{const e=[...document.querySelectorAll(q)].filter(x=>!x.closest(".gh"));if(!e.length)return -1;const i=Math.floor(r*e.length);e[i].click();return i}', [q, R.random()])
        if n < 0: continue
        log.append(f'{q}#{n}')
        await A.wait_for_timeout(420 + (330 if 'st' in q or 'tas' in q or 'fill' in q else 0))
        w = await A.evaluate(POS)
        if w: bad.append((log[-3:], w))
        if k % 3 == 0:
            d = await A.evaluate(SAME); await A.wait_for_timeout(60)
            if d: diff.append((log[-3:], d))
    chk(f'[{seed}] cursor and card on the same student after {len(log)} actions', not bad, bad[:2])
    chk(f'[{seed}] partial update equals full draw', not diff, diff[:1])
    chk(f'[{seed}] no script errors', not errs, errs[:3])
    # علامة القائمة ترجع لو كانت القائمة مخفية وقت أول رسم
    r = await A.evaluate("""async()=>{const n=document.querySelector('#nav'),i=()=>n.querySelector('.npill').hidden,w=t=>new Promise(r=>setTimeout(r,t));n.style.display='none';await w(150);const a=i();n.style.display='';await w(150);return [a,i()]}""")
    chk(f'[{seed}] menu marker returns after the menu was hidden', r == [True, False], r)
    await b.close()

async def main():
    async with async_playwright() as p:
        await asyncio.gather(*[run(p, s, 45) for s in (1, 2, 3)])
asyncio.run(main())
sys.exit(0 if ok else 1)
