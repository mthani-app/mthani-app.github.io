/* مثاني (نسخة تجريبية): يفتح بدون إنترنت، ويجيب أحدث نسخة إذا توفر الإنترنت */
var C="mthani-demo-v37";
var CORE=["./", "./index.html", "./manifest.json", "./mathani-wordmark-light.svg", "./mathani-wordmark.svg", "./mathani-logo.svg", "./mathani-logo-dark.svg", "./mathani-logo.png", "./mathani-logo-dark.png", "./mathani-icon-192.png", "./mathani-icon-512.png", "./mathani-apple-touch-180.png", "./mathani-favicon-32.png", "./mathani-icon.svg"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return Promise.all(CORE.map(function(u){return c.add(u).catch(function(){});}));}).then(function(){return self.skipWaiting();}));});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf("mthani-demo-")===0&&k!==C;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET")return;var u=new URL(r.url);
 var ok=u.origin===location.origin||/(cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/.test(u.hostname);if(!ok)return;
 e.respondWith(fetch(r).then(function(res){if(res&&(res.ok||res.type==="opaque")){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);});}return res;}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match("./index.html");});}));});
