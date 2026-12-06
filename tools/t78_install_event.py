import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=await b.new_context(viewport={'width':390,'height':860})
    await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mockfb.js'),content_type='application/javascript'))
    await c.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    A=await c.new_page();errs=[];A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto('http://localhost:8769/#take');await A.wait_for_timeout(1500)
    await A.evaluate("()=>{const e=new Event('beforeinstallprompt');e.prompt=async()=>{window.__prompted=1};window.dispatchEvent(e)}")
    await A.click('#inst');await A.wait_for_timeout(300)
    print('prompted:',await A.evaluate('window.__prompted'),'errs',errs);await b.close()
asyncio.run(main())
