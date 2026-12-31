# تسميع يمر بأكثر من سورة: يوصل السحابة ويرجع كما هو بعد تحديث الصفحة، والاستعادة من نسخة كذلك
import asyncio,json,os,tempfile
from playwright.async_api import async_playwright
U='http://localhost:8769/';D=os.path.dirname(os.path.abspath(__file__))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':900})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=os.path.join(D,'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.g*/**',lambda r:r.abort())
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto(U)
    cfg={'terms':[{'id':'t1','name':'تجربة','start':'2026-08-30','weeks':3}],'cur':'t1','batches':[{'id':'h1','name':'الأولى'},{'id':'h2','name':'الثانية'}],'programs':[{'id':'jalsa','name':'الجلسة','days':[0,1,2,3]}]}
    await A.evaluate("""cfg=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}));localStorage.setItem('MOCKFS',JSON.stringify({'meta/access':{admins:['a@x.com'],sups:[],editors:[],viewers:[],names:{'a@x.com':'المدير'}},'app/shard':{v:1},'app/config':cfg}))}""",cfg)
    await A.reload();await A.wait_for_timeout(900);await A.fill('#aEm','a@x.com');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(2500)
    hz={'n':[90,1,90,20],'n2':[[89,1,89,30],[88,1,88,5]],'ng':'5','r':[78,1,78,40],'r2':[[77,1,77,50]],'rg':'5','t':[91,1,91,15]}
    v={'cfg':cfg,'students':[{'id':'s1','name':'طالب أول','b':'h1'},{'id':'s2','name':'طالب ثان','b':'h2'}],'bonus':[],'cases':{},'plans':{},
       'all':{'w%d'%i:{'term':'t1','rec':{'jalsa@0':{'s1':'p','s2':'p'}},'hz':{'jalsa@0':{'s1':hz,'s2':hz}},'sched':{},'notes':{},'cancel':{},'tas':{}} for i in(1,2,3)}}
    f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False);json.dump(v,f);f.close()
    await A.goto(U+'#settings');await A.wait_for_timeout(2500)
    await A.set_input_files('#restore',f.name);await A.wait_for_timeout(600);await A.get_by_role('button',name='استعادة',exact=True).click();await A.wait_for_timeout(2500)
    await A.reload();await A.wait_for_timeout(3000)
    got=await A.evaluate("()=>[1,2,3].flatMap(i=>['s1','s2'].map(s=>((__mt.S().all['w'+i]||{}).hz||{})['jalsa@0']?.[s]||null))")
    bad=[x for x in got if x!=hz]
    if bad: print('FAIL',len(bad),'of 6',bad[:1])
    # تعديل على مستند موجود ثم رجوع
    await A.evaluate("()=>{const x=__shd();x.S.all.w1.hz['jalsa@0'].s1.n2=[[89,1,89,10],[88,1,88,2]];x.persist('weeks/w1',()=>x.S.all.w1)}");await A.wait_for_timeout(1500)
    await A.reload();await A.wait_for_timeout(3000)
    n2=await A.evaluate("()=>__mt.S().all.w1.hz['jalsa@0'].s1.n2")
    if n2!=[[89,1,89,10],[88,1,88,2]]:print('FAIL edit',n2)
    if not bad and not errs:print('t97 ok')
    print('errs',errs);os.unlink(f.name);await b.close()
asyncio.run(main())
