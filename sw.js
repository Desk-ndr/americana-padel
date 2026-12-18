// Copia locale di tutti i file: l'app si apre e funziona anche senza internet.
const V='padel-a7808dc312',FILES=["./", "index.html", "manifest.webmanifest", "fonts/fonts.css", "fonts/Barlow-400-latin-ext.woff2", "fonts/Barlow-400-latin.woff2", "fonts/Barlow-500-latin-ext.woff2", "fonts/Barlow-500-latin.woff2", "fonts/Barlow-600-latin-ext.woff2", "fonts/Barlow-600-latin.woff2", "fonts/Barlow-700-latin-ext.woff2", "fonts/Barlow-700-latin.woff2", "fonts/BarlowCondensed-600-latin-ext.woff2", "fonts/BarlowCondensed-600-latin.woff2", "fonts/BarlowCondensed-700-latin-ext.woff2", "fonts/BarlowCondensed-700-latin.woff2", "img/apple-touch-icon.png", "img/b_desk.webp", "img/b_ezio.webp", "img/b_jack.webp", "img/b_nick.webp", "img/b_peter.webp", "img/b_tara.webp", "img/desk.webp", "img/ezio.webp", "img/icon-192.png", "img/icon-512.png", "img/jack.webp", "img/nick.webp", "img/peter.webp", "img/tara.webp", "audio/presentazione.mp3"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
// prima la copia locale (veloce e offline), intanto aggiorna in background se c'è rete
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  // audio: il lettore chiede pezzi del file (Range) → li ritaglia dalla copia locale, così suona anche offline
  if(e.request.headers.has('range')){e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request.url,{ignoreSearch:true});if(!hit)return fetch(e.request);
    const buf=await hit.arrayBuffer(),m=/bytes=(\d+)-(\d*)/.exec(e.request.headers.get('range')||'')||[0,0,''],a=+m[1],z=m[2]?Math.min(+m[2],buf.byteLength-1):buf.byteLength-1;
    return new Response(buf.slice(a,z+1),{status:206,headers:{'Content-Type':hit.headers.get('Content-Type')||'audio/mpeg','Content-Range':`bytes ${a}-${z}/${buf.byteLength}`,'Content-Length':String(z-a+1),'Accept-Ranges':'bytes'}})}));return}
  e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:true});
    const net=fetch(e.request).then(r=>{if(r.status===200)c.put(e.request,r.clone());return r}).catch(()=>null);
    return hit||await net||(e.request.mode==='navigate'?c.match('index.html'):Response.error());
  }));
});
