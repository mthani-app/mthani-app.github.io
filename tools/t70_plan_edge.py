import asyncio,json
from playwright.async_api import async_playwright
U='http://localhost:8769/'
JS=r"""(()=>{
const S=__mt.S(),st=S.students[0];const out={};
const today=new Date();const iso=d=>d.toISOString().slice(0,10);
function run(pl,extra){S.plans=S.plans||{};S.plans[st.id]=pl;const segs=__mt.planSegs(st,extra||5000);return segs}
function cover(segs){ // ayahs covered, via segTxt rng
  const seen=new Map();let rep=0,order=[];
  segs.forEach(s=>{__mt.segTxt(s).forEach(r=>order.push(r.rng))});return order}
const t0=iso(new Date(Date.now()-5*86400000));
for(const dir of ['down','up']){
  const pl={start:t0,dir,s:dir==='up'?114:1,a:1,n:60,mode:'fixed'};
  const segs=run(pl);
  const rs=cover(segs);
  // build ayah list
  const QC=[7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6];
  let seq=[];rs.forEach(r=>{const [s1,a1,s2,a2]=r;if(s1===s2){const st_=a1<=a2?1:-1;for(let a=a1;a<=a2;a++)seq.push(s1*1000+a)}else{ // cross-surah in one run (sequential)
      for(let s=s1;;){ if(s===s1){for(let a=a1;a<=QC[s-1];a++)seq.push(s*1000+a)}else if(s===s2){for(let a=1;a<=a2;a++)seq.push(s*1000+a)}else{for(let a=1;a<=QC[s-1];a++)seq.push(s*1000+a)} if(s===s2)break; s+= (s2>s1?1:-1)} }});
  const uniq=new Set(seq);
  out[dir]={days:segs.length,ayahs:seq.length,uniq:uniq.size,dups:seq.length-uniq.size,first:segs[0]&&__mt.segTxt(segs[0]).map(r=>r.pg+'|'+r.ay),last:segs.length&&__mt.segTxt(segs[segs.length-1]).map(r=>r.pg+'|'+r.ay),lastIso:segs.length&&segs[segs.length-1].iso}
}
// huge n at start + tN edge
let pl={start:t0,dir:'down',s:1,a:1,n:5,mode:'fixed',tN:50};S.plans[st.id]=pl;
const P=__mt.planSegs(st,3);out.edge={n:P.length,tN:50};
// pause/resume
const d1=P[0].iso;const dEnd=P[3]?P[3].iso:null;
pl={start:t0,dir:'down',s:1,a:1,n:5,pause:[{from:P[1].iso,to:P[2].iso}]};S.plans[st.id]=pl;const Q=__mt.planSegs(st,6);out.pause={all:P.slice(0,4).map(x=>x.iso),withPause:Q.slice(0,4).map(x=>x.iso)};
// amount change from date
pl={start:t0,dir:'down',s:1,a:1,n:5,amt:[{from:P[2].iso,n:10}]};S.plans[st.id]=pl;const R=__mt.planSegs(st,6);
out.amt=R.slice(0,5).map(x=>__mt.segTxt(x).reduce((a,r)=>a+r.n,0));
// before-change identical
pl={start:t0,dir:'down',s:1,a:1,n:5};S.plans[st.id]=pl;const R0=__mt.planSegs(st,6);
out.amtPrevSame=JSON.stringify(R0.slice(0,2).map(x=>x.A))===JSON.stringify(R.slice(0,2).map(x=>x.A));
// pages 1,2 start
pl={start:t0,dir:'down',s:1,a:1,n:3};S.plans[st.id]=pl;out.p1=__mt.planSegs(st,3).map(x=>__mt.segTxt(x).map(r=>r.pg+'|'+r.ay));
// invalid plans: no s, a out of range, n=0/NaN, start invalid
for(const bad of [{start:t0,dir:'down',s:200,a:999,n:5},{start:t0,dir:'up',s:0,a:0,n:0},{start:t0,s:1,a:1,n:'x'},{start:'garbage',s:1,a:1,n:5},{start:t0,s:1,a:1,mode:'seq',seq:[0,0]},{start:t0,s:1,a:1,mode:'seq',seq:['3','x',7]}]){
  S.plans[st.id]=bad;try{const z=__mt.planSegs(st,3);out['bad'+JSON.stringify(bad).slice(0,40)]=z.length+':'+(z[0]?__mt.segTxt(z[0]).map(r=>r.pg+'|'+r.ay).join(','):'')}catch(e){out['bad'+JSON.stringify(bad).slice(0,40)]='THROW '+e.message}}
return out})()"""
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
    await A.goto(U+'#students');await A.wait_for_timeout(500);await A.fill('#stName','ط');await A.press('#stName','Enter');await A.wait_for_timeout(800)
    r=await A.evaluate(JS)
    for k,v in r.items():print(k,json.dumps(v,ensure_ascii=False)[:420])
    print('errs',errs);await b.close()
asyncio.run(main())
