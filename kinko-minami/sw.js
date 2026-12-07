// 錦江・南大隅 森林ナビは大隅版にまとめた（2026-12-08）。古いアプリを止める（記録は端末に残る。保存した地図とアプリの部品だけ消す）
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const k of await caches.keys())if(k.startsWith('kinko-minami-'))await caches.delete(k);
  await self.registration.unregister();
  for(const c of await self.clients.matchAll({type:'window'}))c.navigate(c.url);
})()));
