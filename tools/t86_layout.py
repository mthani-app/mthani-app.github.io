"""t86: الشكل على الجوال والتابلت والكمبيوتر، فاتح وليلي: تمرير جانبي، عناصر طالعة برا الشاشة، نص مقصوص، أزرار صغيرة، وضوح النص.
يحفظ لقطات في /tmp/shots ويطبع الملاحظات."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = 'http://localhost:8769/'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mockfb.js')
OUT = '/tmp/shots'; os.makedirs(OUT, exist_ok=True)
SIZES = {'phone': (360, 780), 'tablet': (820, 1180), 'pc': (1366, 850)}
CHECK = r"""()=>{
 const W=innerWidth, out={hscroll:document.scrollingElement.scrollWidth-W, offscreen:[], clipped:[], small:[], contrast:[]};
 const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>0.05};
 const lbl=e=>(e.innerText||e.value||e.getAttribute('aria-label')||e.tagName).trim().replace(/\s+/g,' ').slice(0,40);
 const inScroll=e=>{for(let p=e.parentElement;p;p=p.parentElement){const s=getComputedStyle(p);if(/(auto|scroll)/.test(s.overflowX))return true}return false};
 document.querySelectorAll('main *, header *, .ov *, nav *').forEach(e=>{ if(!vis(e)||inScroll(e))return; const r=e.getBoundingClientRect();
   if((r.right>W+2||r.left<-2)&&e.children.length===0) out.offscreen.push(lbl(e));
   const s=getComputedStyle(e);
   if(e.children.length===0&&e.innerText&&e.innerText.trim()&&(s.overflow==='hidden'||s.textOverflow==='ellipsis')&&(e.scrollWidth>e.clientWidth+2)) out.clipped.push(lbl(e));
 });
 document.querySelectorAll('button, a[href], select, input:not([type=hidden]), summary, [data-x], [data-act]').forEach(e=>{ if(!vis(e))return; const r=e.getBoundingClientRect();
   if(r.height<28||r.width<28) out.small.push(lbl(e)+' '+Math.round(r.width)+'x'+Math.round(r.height)); });
 const rgb=c=>{const m=c.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
 const lum=([r,g,b])=>{const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)};
 const bgOf=e=>{for(let p=e;p;p=p.parentElement){const c=rgb(getComputedStyle(p).backgroundColor);if(c[3]===undefined||c[3]>0.5)return c;if(getComputedStyle(p).backgroundImage!=='none')return null}return rgb(getComputedStyle(document.body).backgroundColor)};
 document.querySelectorAll('main *, header *, .ov *').forEach(e=>{ if(!vis(e))return; const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).length; if(!t)return;
   const s=getComputedStyle(e),fg=rgb(s.color),bg=bgOf(e); if(!bg)return; const L1=lum(fg),L2=lum(bg),cr=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
   const big=parseFloat(s.fontSize)>=24||(parseFloat(s.fontSize)>=18.6&&+s.fontWeight>=700);
   if(cr<(big?3:4.5)) out.contrast.push(lbl(e)+' '+cr.toFixed(2)); });
 for(const k of ['offscreen','clipped','small','contrast']) out[k]=[...new Set(out[k])].slice(0,12);
 return out}"""
async def seed(A):
    await A.goto(U); await A.evaluate("()=>{localStorage.clear();localStorage.setItem('MOCKAUTH',JSON.stringify({'a@x.com':{pw:'123456',verified:true}}))}")
    await A.reload(); await A.wait_for_timeout(900); await A.fill('#aEm', 'a@x.com'); await A.fill('#aPw', '123456'); await A.click('[data-au="in"]'); await A.wait_for_timeout(1200)
    await A.click('[data-au="claim"]'); await A.wait_for_timeout(2500)
    await A.goto(U + '#students'); await A.wait_for_timeout(500)
    for n in ['عبدالرحمن بن عبدالعزيز آل سعود', 'خالد', 'سعد العتيبي']:
        await A.fill('#stName', n); await A.press('#stName', 'Enter'); await A.wait_for_timeout(400)
    await A.evaluate("""()=>{const S=__mt.S(),t=new Date();const iso=new Date(t.getTime()-t.getTimezoneOffset()*6e4).toISOString().slice(0,10);
      S.students.forEach((s,i)=>{s.phone='0501234567';S.plans[s.id]={sid:s.id,start:iso,s:2,a:1+i*10,n:5,dir:'down',mode:'fixed',rv:{s:1,a:1,n:15,dir:'down',mode:'fixed',start:iso}}});}""")
    await A.goto(U + '#take'); await A.wait_for_timeout(500)
    if await A.locator('[data-act="fillall"]').count(): await A.click('[data-act="fillall"]'); await A.wait_for_timeout(400)
    await A.click('[data-prof] >> nth=0') if await A.locator('[data-prof]').count() else None
    await A.wait_for_timeout(300)
    await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")

async def main():
    report = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for theme in ['light', 'dark']:
            for sz, (w, h) in SIZES.items():
                c = await b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, is_mobile=sz == 'phone', has_touch=sz != 'pc', device_scale_factor=1)
                await c.route('https://www.gstatic.com/firebasejs/**', lambda r: r.fulfill(path=MOCK, content_type='application/javascript'))
                await c.route('https://fonts.googleapis.com/**', lambda r: r.abort())
                A = await c.new_page()
                await seed(A)
                views = ['take', 'stats', 'cases', 'students', 'settings', 'help', 'prof', 'plan']
                for v in views:
                    if v == 'prof':
                        await A.goto(U + '#students'); await A.wait_for_timeout(400); await A.click('[data-prof] >> nth=0'); await A.wait_for_timeout(500)
                    elif v == 'plan':
                        await A.click('.ov [data-x="pledit"]'); await A.wait_for_timeout(400)
                    else:
                        await A.evaluate("()=>document.querySelectorAll('.ov').forEach(x=>x.remove())")
                        await A.goto(U + '#' + v); await A.wait_for_timeout(500)
                    r = await A.evaluate(CHECK)
                    key = f'{theme}/{sz}/{v}'
                    report[key] = r
                    await A.screenshot(path=f'{OUT}/{theme}_{sz}_{v}.png', full_page=v not in ('prof', 'plan'))
                await c.close()
        await b.close()
    bad = 0
    for k, r in report.items():
        issues = {x: r[x] for x in ['offscreen', 'clipped', 'small', 'contrast'] if r[x]}
        if r['hscroll'] > 1: issues['hscroll'] = r['hscroll']
        if issues: bad += 1; print(k, json.dumps(issues, ensure_ascii=False)[:900])
    print('screens', len(report), 'with notes', bad)
asyncio.run(main())
