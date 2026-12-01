import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':860},accept_downloads=True)
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path='/home/claude/mockfb.js',content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)));A.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await A.goto(U);await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
    await A.reload();await A.wait_for_timeout(900);await A.fill('#aEm','a@x.com');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1200)
    await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#students');await A.wait_for_timeout(500)
    for n in ['أول','ثاني']:
        await A.fill('#stName',n);await A.press('#stName','Enter');await A.wait_for_timeout(500)
    await A.click('[data-prof] >> nth=0');await A.wait_for_timeout(400);await A.click('.ov [data-x="plnew"]');await A.wait_for_timeout(400);await A.click('.ov [data-x="save"]');await A.wait_for_timeout(1000)
    await A.click('.ov [data-x="close"]')
    await A.goto(U+'#take');await A.wait_for_timeout(500);await A.click('[data-act="fillall"]');await A.wait_for_timeout(600)
    await A.goto(U+'#settings');await A.wait_for_timeout(600)
    async with A.expect_download() as d: await A.click('[data-act="backup"]')
    dl=await d.value;await dl.save_as('/tmp/bk.json');bk=json.load(open('/tmp/bk.json',encoding='utf-8'))
    print('backup keys',list(bk.keys()),'students',len(bk['students']),'plans',list(bk.get('plans',{}).keys())[:3],'weeks',list((bk.get('all') or {}).keys()))
    # wipe: delete plans doc and a student via state
    await A.evaluate("()=>{const d=JSON.parse(localStorage.getItem('MOCKFS'));delete d['weeks/w1'];Object.keys(d).filter(k=>k.startsWith('plans/')).forEach(k=>delete d[k]);d['app/students'].list=d['app/students'].list.slice(0,1);localStorage.setItem('MOCKFS',JSON.stringify(d))}")
    await A.reload();await A.wait_for_timeout(3000)
    print('after wipe students:',await A.evaluate("JSON.parse(localStorage.getItem('MOCKFS'))['app/students'].list.length"))
    await A.goto(U+'#settings');await A.wait_for_timeout(600)
    await A.set_input_files('#restore','/tmp/bk.json');await A.wait_for_timeout(800);await A.click('.ov [data-a="1"]');await A.wait_for_timeout(2500)
    fs=json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"))
    print('after restore students:',len(fs['app/students']['list']),'plans docs:',[k for k in fs if k.startswith('plans/')],'week doc:', 'weeks/w1' in fs, 'rec', json.dumps(fs.get('weeks/w1',{}).get('rec'))[:80])
    # cloud backup + restore
    await A.goto(U+'#settings');await A.wait_for_timeout(500)
    if await A.locator('[data-bk="now"]').count():
        await A.click("[data-bk=now]");await A.wait_for_timeout(1500);print('cloud backups docs:',[k for k in json.loads(await A.evaluate("localStorage.getItem('MOCKFS')")) if k.startswith('backups/')])
    # corrupt file handling
    open('/tmp/bad.json','w').write('{"foo":1}');await A.set_input_files('#restore','/tmp/bad.json');await A.wait_for_timeout(800)
    print('toast after bad file:',await A.inner_text('#toast'))
    open('/tmp/bad2.json','w').write('not json');await A.set_input_files('#restore','/tmp/bad2.json');await A.wait_for_timeout(800)
    print('toast after non-json:',await A.inner_text('#toast'))
    print('students still',len(json.loads(await A.evaluate("localStorage.getItem('MOCKFS')"))['app/students']['list']))
    print('errs',errs);await b.close()
asyncio.run(main())
