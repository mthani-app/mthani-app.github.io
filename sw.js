/* مثاني: يفتح بدون إنترنت، ويجيب أحدث نسخة إذا توفر الإنترنت */
var C="mthani-v37";
var CORE=["./","./index.html","./manifest.json","./mathani-wordmark-light.svg","./mathani-logo.svg","./mathani-logo-dark.svg","./mathani-logo.png","./mathani-logo-dark.png","./jms-logo.png","./jms-logo-w.png","./jms-mark-w.png","./mathani-icon-192.png","./mathani-icon-512.png","./mathani-apple-touch-180.png","./mathani-favicon-32.png"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return Promise.all(CORE.map(function(u){return c.add(u).catch(function(){});}));}).then(function(){return self.skipWaiting();}));});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf("mthani-")===0&&k!==C;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET")return;var u=new URL(r.url);
 if(u.origin===location.origin&&(u.pathname.indexOf("/demo/")===0||u.pathname.indexOf("/exam/")===0))return;
 var ok=u.origin===location.origin||/(cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com|www\.gstatic\.com)$/.test(u.hostname);if(!ok)return;
 var net=fetch(r).then(function(res){if(res&&(res.ok||res.type==="opaque")){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);});}return res;});
 var cached=function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||(r.mode==="navigate"?caches.match("./index.html"):undefined);});};
 /* فتح الصفحة على نت ضعيف: إذا ما رد النت خلال ٤ ثواني نعرض النسخة المحفوظة، والجديدة تنحفظ للمرة الجاية */
 if(r.mode==="navigate"){e.respondWith(new Promise(function(ok){var done=false;var t=setTimeout(function(){cached().then(function(m){if(m&&!done){done=true;ok(m);}});},4000);
  net.then(function(res){if(!done){done=true;clearTimeout(t);ok(res);}}).catch(function(){clearTimeout(t);cached().then(function(m){if(!done){done=true;ok(m||Response.error());}});});}));return;}
 e.respondWith(net.catch(function(){return cached().then(function(m){return m||Response.error();});}));});
