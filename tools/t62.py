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
    await A.fill('#stName','طالب');await A.press('#stName','Enter');await A.wait_for_timeout(400)
    await A.click('[data-prof] >> nth=0');await A.wait_for_timeout(400)
    await A.click('.ov [data-x="plnew"]');await A.wait_for_timeout(400)
    print('default:',await A.inner_text('#plI'))
    await A.click('.ov [data-dir="down"]');await A.wait_for_timeout(200);print('down default:',await A.inner_text('#plI'))
    await A.select_option('#plS','2');await A.select_option('#plAy','25');print('chosen:',await A.inner_text('#plI'))
    print('ay opts:',await A.evaluate("document.querySelectorAll('#plAy option').length"))
    await A.click('.ov [data-mode="seq"]');await A.wait_for_timeout(200)
    await A.select_option('.tbr >> nth=0 >> select','6');await A.select_option('.tbr >> nth=1 >> select','3')
    await A.screenshot(path='/tmp/plandlg.png')
    await A.click('.ov [data-x="save"]');await A.wait_for_timeout(1200)
    sid=await A.evaluate("__mt.S().students[0].id")
    print('stored:',await A.evaluate(f"JSON.stringify(__mt.S().plans['{sid}'])"))
    print(await A.evaluate(f"__mt.planSegs(__mt.stu('{sid}'),6).map(s=>s.iso+' '+__mt.segTxt(s).map(r=>r.pg+' | '+r.ay+' ('+r.n+')').join(' + ')).join('\\n')"))
    print('box:',(await A.inner_text('.ov .dlg')).split('خطة الحفظ')[1][:200].replace('\n',' / '))
    # reopen editor
    await A.click('.ov [data-x="pledit"]');await A.wait_for_timeout(300);print('reopen:',await A.inner_text('#plI'),await A.evaluate("[...document.querySelectorAll('.tbr select')].map(x=>x.value)"))
    # legacy plan compat
    await A.evaluate(f"(()=>{{const S=__mt.S();S.plans['{sid}']={{sid:'{sid}',p:604,l:12,dir:'up',mode:'fixed',n:5,start:'2026-12-01'}}}})()")
    print('legacy:',await A.evaluate(f"__mt.planSegs(__mt.stu('{sid}'),1).map(s=>__mt.segTxt(s).map(r=>r.ay).join(' + ')).join(' | ')"))
    print('errs',errs);await b.close()
asyncio.run(main())
