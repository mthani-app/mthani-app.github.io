import asyncio
from playwright.async_api import async_playwright
U='http://localhost:8770/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=await b.new_context()
    await c.route('https://**/*',lambda r:r.abort())
    A=await c.new_page();errs=[];A.on('pageerror',lambda e:errs.append(str(e)))
    await A.goto(U+'manifest.json')
    await A.evaluate("""async()=>{const c=await caches.open('mthani-v1');await c.put('./index.html',new Response('OLD STALE PAGE'));}""")
    await A.evaluate("""async()=>{const r=await navigator.serviceWorker.register('sw.js');await navigator.serviceWorker.ready;return 1}""")
    await A.wait_for_timeout(2500)
    print('caches:',await A.evaluate("caches.keys()"))
    await A.goto(U+'index.html');await A.wait_for_timeout(2500)
    await c.set_offline(True)
    await A.goto(U+'index.html');await A.wait_for_timeout(1500)
    t=await A.inner_text('body');print('offline page loads real app:', 'OLD STALE' not in t and len(t)>50, '|', t[:60].replace('\n',' '))
    print('errs',errs);await b.close()
asyncio.run(main())
