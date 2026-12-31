"""أدوات مشتركة للاختبارات: بيانات خيالية ودخول وقراءة ما حُفظ."""
import asyncio, datetime, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 'http://localhost:8769/'
MOCK = open(os.path.join(ROOT, 'tools', 'mockfb.js'), encoding='utf-8').read()
ACC = {'admins': ['a@x.com'], 'sups': ['s@x.com'], 'editors': ['t1@x.com', 't2@x.com'], 'viewers': [], 'names': {}, 'hal': {'t1@x.com': ['h1'], 't2@x.com': ['h2']}}
KD = 'jalsa@%d' % ((datetime.date.today().weekday() + 1) % 7)
BAD = []
def ok(n, c, x=''):
    print(('ok   ' if c else 'FAIL ') + n, '' if c else x)
    if not c: BAD.append(n)
def sun(o=0):
    d = datetime.date.today(); d -= datetime.timedelta(days=(d.weekday() + 1) % 7)
    return (d + datetime.timedelta(days=7 * o)).isoformat()
def base(start, weeks=1, **k):
    st = lambda b, L: {'list': [{'id': i, 'name': n, 'b': b} for i, n in L]}
    return {'meta/access': ACC, 'app/shard': {'v': 1},
            'app/config': {'terms': [dict({'id': 't1', 'name': 'أول', 'start': start, 'weeks': weeks}, **k)], 'cur': 't1',
                           'batches': [{'id': 'h1', 'name': 'الأولى'}, {'id': 'h2', 'name': 'الثانية'}],
                           'programs': [{'id': 'jalsa', 'name': 'الجلسة', 'days': [0, 1, 2, 3, 4, 5, 6]}]},
            'bt/h1/app/students': st('h1', [('s1', 'سالم أحمد'), ('s2', 'سعد علي')]),
            'bt/h2/app/students': st('h2', [('s3', 'فهد عمر'), ('s4', 'ماجد زيد')])}
async def ctx(b, db, mock=MOCK):
    c = await b.new_context(viewport={'width': 390, 'height': 900})
    await c.route('https://**/*', lambda r: r.abort())
    await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(body=mock, content_type='application/javascript'))
    p = await c.new_page(); await p.goto(U)
    au = {e: {'pw': '123456', 'verified': True} for e in ['a@x.com', 's@x.com', 't1@x.com', 't2@x.com']}
    await p.evaluate("([a,d])=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify(a));localStorage.setItem('MOCKFS',JSON.stringify(d))}", [au, db])
    await p.close(); return c
ERR = []
async def login(c, em, h='take'):
    p = await c.new_page(); p.on('pageerror', lambda e: ERR.append(str(e)))
    await p.goto(U + '#' + h); await p.wait_for_timeout(700)
    for _ in range(2):
        if await p.locator('#aEm').count():
            await p.fill('#aEm', em); await p.fill('#aPw', '123456'); await p.click('[data-au="in"]'); await p.wait_for_timeout(2300)
    await p.evaluate("(document.querySelector('[data-tv=list]')||{click(){}}).click()"); await p.wait_for_timeout(250)
    return p
dbs = lambda p: p.evaluate("()=>JSON.parse(localStorage.getItem('MOCKFS'))")
mark = lambda p, s, k: p.evaluate(f"document.querySelector('[data-sid={s}][data-st={k}]').click()")
rec = lambda D, h, w='w1': {k: v for d in ((D.get(f'bt/{h}/weeks/{w}') or {}).get('rec') or {}).values() for k, v in d.items()}
S = '()=>JSON.parse(JSON.stringify(__mt.S()))'
async def yes(p): await p.locator('.dlg [data-a="1"]').click()
import random
random.seed(4)
NM=['سالم أحمد','سعد علي','فهد عمر','ماجد زيد','عمار خالد','ياسر حمد','نواف صالح','بدر سامي','تركي وليد','راشد منصور','هشام عادل','أنس فيصل']
def rich():
    d=base(sun(-11),12,len=18); c=d['app/config']; c['programs'][0]['days']=[0,1,2,3]
    c['batches']=[{'id':'h1','name':'الابتدائي ١','t':'أبو سعد'},{'id':'h2','name':'المتوسط ١','t':'أبو فهد'}]
    for h,off in(('h1',0),('h2',6)):
        d[f'bt/{h}/app/students']={'list':[{'id':f's{off+i+1}','name':NM[off+i],'b':h,**({'phone':'0500000001','portal':f'tk{off+i}'} if i<4 else {})} for i in range(6)]}
        for i in range(5): d[f'bt/{h}/plans/s{off+i+1}']={'sid':f's{off+i+1}','s':78-off,'a':1,'dir':'up','n':8,'unit':'p','mode':'fixed','start':sun(-11),'fl':1,'tN':3,'rv':{'s':114,'a':1,'dir':'up','n':15,'unit':'p','mode':'fixed','start':sun(-11)}}
    pos={}
    td=(datetime.date.today().weekday()+1)%7
    for w in range(1,13):
        d[f'wks/w{w}']={'term':'t1'}
        for h,off in(('h1',0),('h2',6)):
            rec={};hz={}
            for dy in range(4):
                if w==12 and dy>=td: continue
                k=f'jalsa@{dy}';rec[k]={};hz[k]={}
                for i in range(6):
                    q=f's{off+i+1}';r=random.random();st='p' if r<.8 else 'l' if r<.86 else 'e' if r<.91 else 'a';rec[k][q]=st
                    if st in'pl' and i<5 and random.random()<.75:
                        s0,a0=pos.get(q,(78-off,1));L=[40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]
                        n=L[s0-78] if s0>=78 else 40
                        b=min(n,a0+9);hz[k][q]={'n':[s0,a0,s0,b],'ng':random.choice('5544 3'.replace(' ','5')),'ne':random.randint(0,2),'t':[s0,max(1,a0-12),s0,max(1,a0-1)],'tg':'5','r':[112,1,114,6],'rg':'5'}
                        pos[q]=(s0,b+1) if b<n else (s0-1,1)
            d[f'bt/{h}/weeks/w{w}']={'rec':rec,'hz':hz}
    return d

def run(*fs):
    async def main():
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
            for f in fs:
                try: await f(b)
                except Exception as e: ok(f.__name__ + ' ran', False, str(e)[:500])
            await b.close()
        print('errs', ERR)
    asyncio.run(main()); sys.exit(1 if BAD else 0)
