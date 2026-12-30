// Only switch once the entire shell matches the expected release.
const HASHES=__HASHES__;
const CACHE='essenthiam-life:5.1:'+self.registration.scope+':__VERSION__';
const assets=new Map(Object.keys(HASHES).map(name=>[new URL(name,self.registration.scope).href,name]));
async function checked(url,name){
 const r=await fetch(url,{cache:'no-store',redirect:'error',credentials:'omit'});
 if(r.status!==200)throw Error('Archivo no disponible');
 const hash=await crypto.subtle.digest('SHA-256',await r.clone().arrayBuffer());
 const hex=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
 if(hex!==HASHES[name])throw Error('Actualización incompleta');
 return r
}
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const files=await Promise.all([...assets].map(async([url,name])=>[url,await checked(url,name)]));
 const c=await caches.open(CACHE);
 await Promise.all(files.map(([url,r])=>c.put(url,r)));
 // Do not force a reload or discard pending edits in older windows.
 await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil(self.clients.claim()));
self.addEventListener('fetch',event=>{
 const req=event.request;
 if(req.method!=='GET'||req.headers.has('range'))return;
 const url=new URL(req.url);
 if(req.mode==='navigate'&&url.pathname===new URL(self.registration.scope).pathname&&url.origin===self.location.origin)url.pathname+='index.html';
 if(req.mode==='navigate')url.search='';
 if(!assets.has(url.href))return;
 event.respondWith((async()=>{
  const c=await caches.open(CACHE),hit=await c.match(url.href);
  if(hit)return hit;
  const verified=await checked(url.href,assets.get(url.href));
  try{await c.put(url.href,verified.clone())}catch{}
  return verified
 })());
});
