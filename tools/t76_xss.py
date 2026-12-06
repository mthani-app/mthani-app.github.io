import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
PAY='"><img src=x onerror=window.__xss=(window.__xss||0)+1>\'<svg onload=window.__xss=(window.__xss||0)+1>'
INJ=r"""(P)=>{const FREE=new Set(['name','title','note','snote','x','phone','txt','reason','msg','logo','n','by','u','tx','comment','body','label','sub']);
const db=JSON.parse(localStorage.getItem('MOCKFS'));
const walk=(o,k)=>{if(Array.isArray(o))return o.map(v=>walk(v,k));if(o&&typeof o==='object'){const r={};for(const kk in o){const v=o[kk];if(typeof v==='string'){r[kk]=(FREE.has(kk)||k==='notes'||k==='names'||k==='hw')?P+v:v}else r[kk]=walk(v,kk)}return r}return o};
for(const k in db){db[k]=walk(db[k],'')}
db['meta/access'].names={'a@x.com':P};
const wk=Object.keys(db).find(k=>/^bt\/[^/]+\/weeks\/w1$/.test(k));const sid=Object.keys(((db[wk]||{}).rec||{})['jalsa@0']||{})[0]||'x';db[wk].notes={'jalsa@2':{[sid]:P}};db['wks/w1']=db['wks/w1']||{};db['wks/w1'].snote={'jalsa@2':P};
localStorage.setItem('MOCKFS',JSON.stringify(db));return Object.keys(db)}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':860})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)));A.on('dialog',lambda d:asyncio.ensure_future(d.dismiss()))
    await A.goto(U);await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
    await A.reload();await A.wait_for_timeout(900);await A.fill('#aEm','a@x.com');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1200)
    await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#students');await A.wait_for_timeout(500);await A.fill('#stName','ط');await A.press('#stName','Enter');await A.wait_for_timeout(800)
    await A.click('[data-prof] >> nth=0');await A.wait_for_timeout(400);await A.click('.ov [data-x="smake"]');await A.wait_for_timeout(1500)
    await A.click('.ov [data-x="close"]') if await A.locator('.ov [data-x="close"]').count() else None
    await A.goto(U+'#take');await A.wait_for_timeout(400);await A.click('[data-act="fillall"]');await A.wait_for_timeout(600)
    keys=await A.evaluate(INJ,PAY);print(keys)
    await A.reload();await A.wait_for_timeout(3500)
    for r in ['take','students','stats','cases','settings','help']:
        await A.goto(U+'#'+r);await A.wait_for_timeout(900)
    # open profile, hz dialog, export dialogs
    for sel in ['#students|[data-prof] >> nth=0','#take|[data-hz] >> nth=0']:
        h,s=sel.split('|');await A.goto(U+h);await A.wait_for_timeout(700)
        if await A.locator(s.split(' >>')[0]).count():
            await A.click(s);await A.wait_for_timeout(700);await A.screenshot(path='/tmp/x_'+h[1:]+'.png')
            if await A.locator('.ov [data-x="close"]').count():await A.click('.ov [data-x="close"]')
    toks=await A.evaluate("(()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));return Object.keys(d).filter(k=>k.endsWith('/app/students')).flatMap(k=>d[k].list.map(x=>x.portal))})()")
    print('toks',toks)
    html=await A.evaluate("document.documentElement.outerHTML")
    print('real injected elems:',await A.evaluate("document.querySelectorAll('img[onerror],svg[onload],[onerror],[onload]').length"),'xss flag',await A.evaluate('window.__xss'))
    Q=await c.new_page();Q.on('pageerror',lambda e:errs.append('Q '+str(e)))
    for t in toks:
        if t:
            await Q.goto(U+'#p-'+t);await Q.wait_for_timeout(1800);print('portal xss',await Q.evaluate('window.__xss'),'real elems',await Q.evaluate("document.querySelectorAll('[onerror],[onload]').length"))
    print('errs',errs);await b.close()
asyncio.run(main())
