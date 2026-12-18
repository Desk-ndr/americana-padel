// Copia locale di tutti i file: l'app si apre e funziona anche senza internet.
const V='padel-cd6d473034',FILES=["./", "index.html", "manifest.webmanifest", "fonts/fonts.css", "fonts/Barlow-400-latin-ext.woff2", "fonts/Barlow-400-latin.woff2", "fonts/Barlow-500-latin-ext.woff2", "fonts/Barlow-500-latin.woff2", "fonts/Barlow-600-latin-ext.woff2", "fonts/Barlow-600-latin.woff2", "fonts/Barlow-700-latin-ext.woff2", "fonts/Barlow-700-latin.woff2", "fonts/BarlowCondensed-600-latin-ext.woff2", "fonts/BarlowCondensed-600-latin.woff2", "fonts/BarlowCondensed-700-latin-ext.woff2", "fonts/BarlowCondensed-700-latin.woff2", "img/apple-touch-icon.png", "img/b_desk.webp", "img/b_ezio.webp", "img/b_jack.webp", "img/b_nick.webp", "img/b_peter.webp", "img/b_tara.webp", "img/desk.webp", "img/ezio.webp", "img/icon-192.png", "img/icon-512.png", "img/jack.webp", "img/nick.webp", "img/peter.webp", "img/tara.webp"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
// prima la copia locale (veloce e offline), intanto aggiorna in background se c'è rete
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:true});
    const net=fetch(e.request).then(r=>{if(r.ok)c.put(e.request,r.clone());return r}).catch(()=>null);
    return hit||await net||(e.request.mode==='navigate'?c.match('index.html'):Response.error());
  }));
});
