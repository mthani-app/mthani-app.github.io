# بدء فصل جديد: الخطة تكمل من حيث وقف الطالب، وسجل الفصل السابق وخطته يبقيان، والنقاط بالخيارين، والتراجع
import asyncio,datetime,os
from playwright.async_api import async_playwright
U='http://localhost:8769/'
D=os.path.dirname(os.path.abspath(__file__))
SEED="""()=>{const S=__mt.S(),d=new Date();d.setHours(12);const sun=new Date(d);sun.setDate(d.getDate()-d.getDay()-28);const iso=x=>x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0');
return {start:iso(sun)}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':int(os.environ.get('W','390')),'height':900},device_scale_factor=2)
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=os.path.join(D,'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.g*/**',lambda r:r.abort())
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto(U)
    t=datetime.date.today();sun=t-datetime.timedelta(days=(t.weekday()+1)%7+28);iso=sun.isoformat()
    names=['سالم الأول','ماجد الثاني','ناصر الثالث','راشد الرابع','فارس الخامس','تامر السادس']
    await A.evaluate("""([st,names])=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}));
     const S=names.map((n,i)=>({id:'s'+i,name:n,b:i<3?'h1':'h2',num:1001+i}));
     const db={'meta/access':{admins:['a@x.com'],sups:[],editors:[],viewers:[],names:{'a@x.com':'المدير'}},
      'app/config':{terms:[{id:'t1',name:'الفصل الأول (تجربة)',start:st,weeks:5,len:18}],cur:'t1',batches:[{id:'h1',name:'حلقة النور'},{id:'h2',name:'حلقة الهدى'}],programs:[{id:'jalsa',name:'الجلسة',days:[0,1,2,3],tasmee:false}],points:{sh:0,p:5,l:3,e:0,m:0,a:-5,ty:0,tn:0,g5:5,g4:4,g3:3,g2:1,g1:0,r5:3,r4:2,r3:1,r2:0,r1:0},alerts:{streak:3,pct:70,exc:4}},
      'app/students':{list:S}};
     const pl=(x)=>Object.assign({s:114,a:1,p:604,l:12,dir:'up',mode:'fixed',n:8,start:st},x);
     db['plans/s0']=pl({rv:{s:114,a:1,p:604,l:12,dir:'up',mode:'fixed',n:120,start:st}});db['plans/s1']=pl({});db['plans/s2']=pl({s:2,a:100,dir:'down'});
     db['weeks/w1']={term:'t1',rec:{'jalsa@0':{s0:'p',s1:'p',s2:'a'},'jalsa@1':{s0:'p',s1:'a',s2:'p'}},hz:{'jalsa@0':{s0:{n:[114,1,114,6],n2:[[113,1,113,2]],ng:'5',r:[114,1,114,6],rg:'5'}},'jalsa@1':{s0:{n:[113,3,113,5],ng:'4',r:[113,1,113,5],rg:'5'},s2:{n:[2,100,2,105],ng:'5'}}},sched:{},notes:{},cancel:{},tas:{}};
     localStorage.setItem('MOCKFS',JSON.stringify(db))}""",[iso,names])
    await A.reload();await A.wait_for_timeout(900);await A.fill('#aEm','a@x.com');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(2500)
    old=await A.evaluate("JSON.stringify(__mt.planAt(__mt.stu('s0'),new Date('%sT12:00'),false).seg.A)"%iso)
    pts0=await A.evaluate("__mt.S().bonus.length")
    await A.goto(U+'#settings');await A.wait_for_timeout(2500)
    await A.click('[data-act="newterm"]');await A.wait_for_timeout(300)
    await A.click('.ov [data-x="go"]');assert 'اكتب اسم' in await A.inner_text('#ntE')
    await A.fill('#ntName','الفصل الثاني (تجربة)')
    await A.click('.ov [data-v="carry"]')
    if os.environ.get('SHOT'):await A.wait_for_timeout(900);await A.screenshot(path=os.environ['SHOT']+'-dlg.png')
    await A.click('.ov [data-x="go"]');await A.wait_for_timeout(300)
    if os.environ.get('SHOT'):await A.screenshot(path=os.environ['SHOT']+'-ask.png')
    await A.click('.ov >> nth=-1 >> [data-a="1"]');await A.wait_for_timeout(2500)
    S=await A.evaluate("(()=>{const S=__mt.S();return {t:S.cfg.terms,cur:S.cfg.cur,p:S.plans,b:S.bonus,n:S.students.length}})()")
    T=S['t'][-1];assert S['cur']==T['id'] and S['t'][0]['closed'] and T['name']=='الفصل الثاني (تجربة)',S['t']
    P=S['p']
    # سالم وقف عند الفلق ٥ فيكمل من الإخلاص ١، ومراجعته بعد الفلق ٥ كذلك
    assert (P['s0']['s'],P['s0']['a'])==(112,1),P['s0'];assert (P['s0']['rv']['s'],P['s0']['rv']['a'],P['s0']['rv']['n'])==(112,1,120),P['s0']['rv']
    assert (P['s2']['s'],P['s2']['a'])==(2,106),P['s2']
    assert all(P[k]['start']==T['start'] for k in('s0','s1','s2'))
    assert P['s0']['old'][0]['s']==114 and P['s0']['old'][0]['term']=='t1'
    # ورد يوم من الفصل السابق يبقى كما كان
    assert old==await A.evaluate("JSON.stringify(__mt.planAt(__mt.stu('s0'),new Date('%sT12:00'),false).seg.A)"%iso)
    # الرصيد انتقل
    car=[x for x in S['b'] if x.get('carry')];assert car and all(x['term']==T['id'] for x in car),S['b']
    # رصيد الحضور ورصيد التسميع ينتقلان منفصلين
    assert {'a','t'}<={x.get('of') for x in car if x['sid']=='s0'},car
    assert S['n']==6
    if os.environ.get('SHOT'):await A.evaluate("document.querySelector('[data-act=newterm]').scrollIntoView({block:'center'})");await A.wait_for_timeout(2800);await A.screenshot(path=os.environ['SHOT']+'-after.png')
    await A.click('[data-act="ntundo"]');await A.wait_for_timeout(300);await A.click('.ov >> nth=-1 >> [data-a="1"]');await A.wait_for_timeout(2500)
    S=await A.evaluate("(()=>{const S=__mt.S();return {t:S.cfg.terms,cur:S.cfg.cur,p:S.plans,b:S.bonus}})()")
    assert S['cur']=='t1' and len(S['t'])==1 and not S['t'][0].get('closed');assert S['p']['s0']['s']==114 and not S['p']['s0'].get('old');assert not S['b'],S['b']
    assert not errs,errs
    print('t96 ok');await b.close()
asyncio.run(main())
