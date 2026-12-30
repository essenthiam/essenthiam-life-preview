const CACHE='essenthiam-faith-beta-50sanctuary-51-connected-rc1';
const ASSETS=['./index.html','./manifest.json','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./drive.html','./drive.js'];
const urls=new Map(ASSETS.map(path=>[new URL(path,self.registration.scope).pathname,new URL(path,self.registration.scope).href]));
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS.map(u=>new Request(new URL(u,self.registration.scope),{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 const keys=await caches.keys();await Promise.all(keys.filter(k=>k.startsWith('essenthiam-faith-beta-50sanctuary-')&&k!==CACHE).map(k=>caches.delete(k)));
 await self.clients.claim();
})()));
self.addEventListener('fetch',e=>{
 if(e.request.method!=='GET'||!e.request.url.startsWith(self.registration.scope))return;
 let u=new URL(e.request.url),scope=new URL(self.registration.scope),target=urls.get(u.pathname);
 if(u.pathname===scope.pathname&&e.request.mode==='navigate')target=new URL('./index.html',self.registration.scope).href;
 if(!target)return;
 e.respondWith((async()=>{let c=await caches.open(CACHE);try{
   let r=await fetch(e.request,{cache:'no-store'});if(r.ok){try{await c.put(target,r.clone())}catch{}return r}return (await c.match(target))||r;
  }catch(err){let hit=await c.match(target);return hit||Response.error()}
 })());
});
