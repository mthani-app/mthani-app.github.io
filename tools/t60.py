import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':860})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto(U);await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
    await A.reload();await A.wait_for_timeout(900);await A.fill('#aEm','a@x.com');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1200)
    await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#students');await A.wait_for_timeout(500)
    await A.fill('#stName','طالب الناس');await A.press('#stName','Enter');await A.wait_for_timeout(400)
    await A.click('[data-prof] >> nth=0');await A.wait_for_timeout(400)
    await A.click('.ov [data-x="plnew"]');await A.wait_for_timeout(400)
    print('plan dialog info:',await A.inner_text('#plI'))
    await A.click('.ov [data-x="save"]');await A.wait_for_timeout(1200)
    print('PLAN BOX:\n',(await A.inner_text('.ov .dlg')).split('خطة الحفظ')[1][:900])
    await A.click('.ov [data-x="close"]')
    sid=await A.evaluate("__mt.S().students[0].id")
    async def segs(n=8):
        return await A.evaluate(f"""(()=>{{const st=__mt.stu('{sid}');return __mt.planSegs(st,{n}).map(s=>s.iso+' '+__mt.segTxt(s).map(r=>r.pg+' | '+r.ay).join(' + '))}})()""")
    print('\n== An-Nas up 5 lines:');[print(' ',x) for x in await segs(6)]
    # take view + dialog prefill
    await A.goto(U+'#take');await A.wait_for_timeout(700);await A.click('[data-act="fillall"]');await A.wait_for_timeout(500)
    print('row:',(await A.inner_text('.row >> nth=0')).replace('\n',' | ')[:300])
    await A.click('[data-hz] >> nth=0');await A.wait_for_timeout(500)
    print('dialog n:',await A.input_value('#ns1'),await A.input_value('#na1'),'->',await A.input_value('#ns2'),await A.input_value('#na2'),'| extra:',await A.inner_text('#n2i'))
    print('dialog r:',await A.input_value('#rs1'),await A.input_value('#ra1'),'| hw:',await A.input_value('#ws1'),await A.input_value('#wa1'),'->',await A.input_value('#ws2'),await A.input_value('#wa2'))
    await A.click('[data-gr="n|5"]');await A.click('.ov [data-x="save"]');await A.wait_for_timeout(800)
    hz=await A.evaluate(f"(()=>{{const S=__mt.S();const w=S.all.w1;return JSON.stringify(w.hz)}})()");print('saved hz:',hz)
    async def setplan(pl):
        await A.evaluate(f"(()=>{{const S=__mt.S();S.plans=S.plans||{{}};S.plans['{sid}']=Object.assign({{sid:'{sid}'}},{json.dumps(pl)});}})()")
    st0=await A.evaluate("iso=>iso",None)
    today=await A.evaluate("(()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()")
    for name,pl in [('page end (down p3 l13, 5)',{'p':3,'l':13,'dir':'down','mode':'fixed','n':5,'start':today}),
                    ('surah end (down p49 l13, 5)',{'p':49,'l':13,'dir':'down','mode':'fixed','n':5,'start':today}),
                    ('pages 1-2 (down p1 l2, 5)',{'p':1,'l':1,'dir':'down','mode':'fixed','n':5,'start':today}),
                    ('table mode',{'p':604,'l':12,'dir':'up','mode':'tbl','tbl':[{'p1':604,'l1':12,'p2':604,'l2':15},{'p1':604,'l1':7,'p2':604,'l2':9}],'start':today}),
                    ('amount change from 2nd day',{'p':604,'l':12,'dir':'up','mode':'fixed','n':5,'start':today,'amt':[{'from':'2026-12-02','n':10}]}),
                    ('paused from 2026-12-02 to 2026-12-06',{'p':604,'l':12,'dir':'up','mode':'fixed','n':5,'start':today,'pause':[{'from':'2026-12-02','to':'2026-12-06'}]})]:
        await setplan(pl);print('\n==',name);[print(' ',x) for x in await segs(4)]
    # holidays & cancelled days
    await setplan({'p':604,'l':12,'dir':'up','mode':'fixed','n':5,'start':today})
    await A.evaluate("(()=>{const S=__mt.S();S.all.w1.cancel=Object.assign(S.all.w1.cancel||{},{'jalsa@3':true});S.cfg.terms[0].weeks=2;S.all.w2={holiday:true,term:'t1'}})()")
    print('\n== Wed cancelled + week 2 holiday:');[print(' ',x) for x in await segs(5)]
    # absence delays
    await A.evaluate(f"(()=>{{const S=__mt.S();S.all.w1.cancel={{}};delete S.all.w2;S.cfg.terms[0].weeks=1;S.all.w1.rec['jalsa@2']={{'{sid}':'a'}}}})()")
    await setplan({'p':604,'l':12,'dir':'up','mode':'fixed','n':5,'start':today,'abs':True})
    print('\n== absent today, abs=on:');[print(' ',x) for x in await segs(3)]
    await setplan({'p':604,'l':12,'dir':'up','mode':'fixed','n':5,'start':today,'abs':False})
    print('== absent today, abs=off:');[print(' ',x) for x in await segs(2)]
    print('errs',errs);await b.close()
asyncio.run(main())
