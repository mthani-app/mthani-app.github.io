import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
async def login(c,em,errs):
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(em+':'+str(e)))
    await A.goto(U);await A.wait_for_timeout(800);await A.fill('#aEm',em);await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1800);return A
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':860})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    P=await c.new_page();await P.goto(U);await P.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true},'v@x.com':{pw:'123456',verified:true},'t@x.com':{pw:'123456',verified:true},'n@x.com':{pw:'123456',verified:true}}))}");await P.close()
    A=await login(c,'a@x.com',errs);await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#students');await A.wait_for_timeout(400);await A.fill('#stName','طالب');await A.press('#stName','Enter');await A.wait_for_timeout(900)
    await A.evaluate("()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));d['meta/access'].viewers=['v@x.com'];d['meta/access'].editors=['t@x.com'];localStorage.setItem('MOCKFS',JSON.stringify(d))}")
    await A.goto(U+'#settings');await A.wait_for_timeout(500);await A.click('[data-au="out"]');await A.wait_for_timeout(900)
    for em in ['v@x.com','t@x.com']:
        V=await login(c,em,errs)
        out={}
        for r in ['take','students','settings','stats','cases']:
            await V.goto(U+'#'+r);await V.wait_for_timeout(700)
            out[r]={'fillall':await V.locator('[data-act="fillall"]').count(),'addstu':await V.locator('#stName').count(),'accrole':await V.locator('[data-accrole]').count(),'inv':await V.locator('[data-inv="new"]').count(),'accadd':await V.locator('[data-act="accadd"]').count(),'backup':await V.locator('[data-act*="backup"],[data-act*="restore"]').count(),'del':await V.locator('[data-del],[data-x="del"]').count(),'inputsEnabled':await V.locator('main input:not([disabled]):not([type=hidden]),main select:not([disabled])').count()}
        print(em,'role',(await V.inner_text('main'))[:0],json.dumps(out,ensure_ascii=False))
        await V.goto(U+'#students');await V.wait_for_timeout(500)
        if await V.locator('[data-prof]').count():
            await V.click('[data-prof] >> nth=0');await V.wait_for_timeout(500)
            print(' profile: plnew',await V.locator('.ov [data-x="plnew"]').count(),'smake',await V.locator('.ov [data-x="smake"]').count(),'pledit',await V.locator('.ov [data-x="pledit"]').count(),'spin',await V.locator('.ov [data-x="spin"]').count())
            if await V.locator('.ov [data-x="close"]').count():await V.click('.ov [data-x="close"]')
        await V.goto(U+'#settings');await V.wait_for_timeout(500);await V.click('[data-au="out"]');await V.wait_for_timeout(900)
    # non-member
    N=await login(c,'n@x.com',errs);print('non-member sees:',(await N.inner_text('body'))[:160].replace('\n',' | '))
    print('errs',errs);await b.close()
asyncio.run(main())
