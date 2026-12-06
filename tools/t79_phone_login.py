import asyncio
from playwright.async_api import async_playwright
U='http://localhost:8769/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    c=await b.new_context(viewport={'width':390,'height':860})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto(U);await A.evaluate("()=>localStorage.clear()");await A.reload();await A.wait_for_timeout(900)
    print('label:',await A.inner_text('label.af >> nth=0'))
    await A.fill('#aEm','0501234567');await A.fill('#aPw','123456');await A.click('[data-au="up"]');await A.wait_for_timeout(1500)
    print('after signup:',(await A.inner_text('main'))[:120].replace('\n',' '))
    await A.click('[data-au="claim"]');await A.wait_for_timeout(2000)
    await A.goto(U+'#settings');await A.wait_for_timeout(900)
    t=await A.inner_text('main');print('shows phone:','0501234567' in t,'| synthetic hidden:','phone.mthani' not in t)
    await A.fill('#accEm','٠٥٥٩٨٧٦٥٤٣');await A.click('[data-act="accadd"]');await A.wait_for_timeout(700)
    t=await A.inner_text('main');print('added:','0559876543' in t,'phone.mthani' not in t)
    await A.click('[data-au="out"]');await A.wait_for_timeout(800)
    await A.fill('#aEm','+966 50 123 4567');await A.fill('#aPw','123456');await A.click('[data-au="in"]');await A.wait_for_timeout(1500)
    print('relogin ok:',await A.evaluate("!!document.querySelector('nav, .tabs, #app')"),(await A.inner_text('body'))[:80].replace('\n',' '))
    print('errs',errs);await b.close()
asyncio.run(main())
