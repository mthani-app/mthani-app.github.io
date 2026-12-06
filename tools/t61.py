import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
async def login(c,em,errs):
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(em+':'+str(e)))
    await A.goto(U);await A.wait_for_timeout(800);await A.fill('#aEm',em);await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1500);return A
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':860})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    P=await c.new_page();await P.goto(U);await P.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true},'s@x.com':{pw:'123456',verified:true},'t@x.com':{pw:'123456',verified:true}}))}");await P.close()
    A=await login(c,'a@x.com',errs);await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#students');await A.wait_for_timeout(400);await A.fill('#stName','طالب');await A.press('#stName','Enter');await A.wait_for_timeout(1500)
    # supervisor + a teacher with halaqa + a teacher without halaqa (must NOT be promoted to supervisor anymore)
    await A.evaluate("()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));d['meta/access'].sups=['s@x.com'];d['meta/access'].editors=['t@x.com','n0@x.com'];d['meta/access'].hal={'t@x.com':['h1']};localStorage.setItem('MOCKFS',JSON.stringify(d))}")
    await A.reload();await A.wait_for_timeout(3500)
    acc=json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"))['meta/access'];print('no auto-promotion: sups',acc.get('sups'),'editors',acc.get('editors'));assert acc.get('sups')==['s@x.com'] and 'n0@x.com' in acc.get('editors'),'editor without halaqa was promoted'
    await A.goto(U+'#settings');await A.wait_for_timeout(800);print('roles shown:',[await A.locator(f'[data-accrole="{e}"]').input_value() for e in ['s@x.com','t@x.com']])
    await A.click('[data-au="out"]');await A.wait_for_timeout(1000)
    S=await login(c,'s@x.com',errs);await S.goto(U+'#settings');await S.wait_for_timeout(800);t=await S.inner_text('main');print('sup settings lite:','النقاط العامة' not in t, '| role label:', 'مشرف' in t)
    await S.goto(U+'#students');await S.wait_for_timeout(600);print('sup sees tN box:',await S.locator('[data-tn]').count())
    await S.screenshot(path='sup_st.png');print('ren',await S.locator('[data-ren]').count(),'fs students',json.loads(await S.evaluate("localStorage.getItem('MOCKFS')")).get('bt/h1/app/students'),'S.students',await S.evaluate('__mt.S().students.length'));await S.click('[data-prof] >> nth=0');await S.wait_for_timeout(400);print('sup plan btn:',await S.locator('.ov [data-x="plnew"]').count())
    await S.click('.ov [data-x="plnew"]');await S.wait_for_timeout(300);await S.click('.ov [data-x="save"]');await S.wait_for_timeout(1000)
    fs=json.loads(await S.evaluate("localStorage.getItem('MOCKFS')"));print('plan docs:',[k for k in fs if '/plans/' in k])
    await S.click('.ov [data-x="close"]');await S.click('[data-au="out"]') if await S.locator('[data-au="out"]').count() else None
    await S.goto(U+'#settings');await S.wait_for_timeout(600);await S.click('[data-au="out"]');await S.wait_for_timeout(1000)
    T=await login(c,'t@x.com',errs);await T.goto(U+'#students');await T.wait_for_timeout(600)
    await T.click('[data-prof] >> nth=0');await T.wait_for_timeout(500);print('teacher plan edit btns:',await T.locator('.ov [data-x="pledit"]').count(),'| sees wird:', 'ورد اليوم' in await T.inner_text('.ov'))
    # student portal: create account then open portal
    await T.click('.ov [data-x="close"]');await T.goto(U+'#settings');await T.wait_for_timeout(500);await T.click('[data-au="out"]');await T.wait_for_timeout(800)
    A=await login(c,'a@x.com',errs);await A.goto(U+'#students');await A.wait_for_timeout(500);await A.click('[data-prof] >> nth=0');await A.wait_for_timeout(400);await A.click('.ov [data-x="smake"]');await A.wait_for_timeout(2000)
    _d=json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"));tok=[x for k in _d if k.endswith('/app/students') for x in _d[k]['list'] if x.get('portal')][0]['portal']
    Q=await c.new_page();await Q.goto(U+'#p-'+tok);await Q.wait_for_timeout(2000);t=await Q.inner_text('main');print('portal plan:', 'خطة الحفظ' in t, 'ورد اليوم' in t, '| snippet:', t[t.find('خطة الحفظ'):t.find('خطة الحفظ')+160].replace('\n',' | '))
    await Q.screenshot(path='m_portal.png',full_page=True)
    print('errs',errs);await b.close()
asyncio.run(main())
