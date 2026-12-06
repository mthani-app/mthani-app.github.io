import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
JS=r"""(()=>{const S=__mt.S(),st=S.students[0];
S.cfg.terms[0].start='2027-03-07';S.cfg.terms[0].weeks=8;
S.plans={};S.plans[st.id]={start:'2027-03-07',dir:'down',s:1,a:1,n:5};
const segs=__mt.planSegs(st,40);const isos=segs.map(x=>x.iso);
// expected: Sun-Thu from 2027-03-07, via UTC arithmetic
const exp=[];for(let i=0;i<60&&exp.length<isos.length;i++){const d=new Date(Date.UTC(2027,2,7+i));if(d.getUTCDay()<=4)exp.push(d.toISOString().slice(0,10))}
const f=new Intl.DateTimeFormat('en-u-ca-islamic-umalqura',{day:'numeric',month:'numeric',timeZone:'UTC'});
const hij=iso=>{const p=f.formatToParts(new Date(iso+'T12:00:00Z'));return p.find(x=>x.type==='day').value+'/'+p.find(x=>x.type==='month').value};
return {n:isos.length,ok:JSON.stringify(isos)===JSON.stringify(exp),first:isos.slice(0,3),exp:exp.slice(0,3),tz:Intl.DateTimeFormat().resolvedOptions().timeZone,
 offset:new Date().getTimezoneOffset()}})()"""
async def run(tz):
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=await b.new_context(viewport={'width':390,'height':860},timezone_id=tz)
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    A=await c.new_page();errs=[];A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto(U);await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
    await A.reload();await A.wait_for_timeout(900);await A.fill('#aEm','a@x.com');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1200)
    await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#students');await A.wait_for_timeout(500);await A.fill('#stName','ط');await A.press('#stName','Enter');await A.wait_for_timeout(800)
    r=await A.evaluate(JS);print(tz,json.dumps(r),errs);await b.close()
async def main():
  for tz in ['Asia/Riyadh','America/Los_Angeles','Pacific/Auckland','Pacific/Kiritimati','UTC']: await run(tz)
asyncio.run(main())
