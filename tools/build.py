#!/usr/bin/env python3
"""Costruisce la versione autonoma per il tablet (GitHub Pages) dall'index.html dell'app su claude.ai.
Uso: python3 tools/build.py PERCORSO/index.html-dell-app
→ riscrive index.html, sw.js e manifest.webmanifest nella radice del repository."""
import json,hashlib,os,re,sys
tools=os.path.dirname(os.path.abspath(__file__))
here=os.path.dirname(tools)
s=open(sys.argv[1],encoding='utf-8').read()
seed=json.load(open(os.path.join(tools,'seed.json')))
players=['Desk','Ezio','Jack','Nick','Peter','Tara']

def rep(a,b):
    global s
    assert s.count(a)==1,a[:80]
    s=s.replace(a,b)

rep('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600;700&display=swap">',
    '<link rel="stylesheet" href="fonts/fonts.css">\n<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#1f5fbf">\n<link rel="icon" href="img/icon-192.png">\n<link rel="apple-touch-icon" href="img/apple-touch-icon.png">\n<meta name="robots" content="noindex,nofollow">')
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
local='''/* ---------- versione autonoma per il tablet: niente account, dati salvati nel browser ---------- */
const LOCAL_PLAYERS=%s,SEED_T=%s;
if(!window.claude){
  for(const n of LOCAL_PLAYERS){const id=pkey(n);S.av[id]='img/'+id+'.webp';S.bu[id]='img/b_'+id+'.webp'}
  S.roster=[...LOCAL_PLAYERS];
  if(!lsGet()?.T)lsSet({T:SEED_T,scores:{}});
  try{navigator.storage?.persist?.()}catch(e){} // chiede al browser di non cancellare i dati
  if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
}

/* ---------- avvio ---------- */''' % (json.dumps(players,ensure_ascii=False),json.dumps(seed,separators=(',',':')))
rep('/* ---------- avvio ---------- */',local)
rep("<strong>Modalità locale:</strong> i dati restano su questo dispositivo. Per la versione condivisa apri la pagina dal suo link su Claude con l'accesso fatto.",
    "<strong>Versione tablet:</strong> i punteggi restano salvati su questo dispositivo e l'app funziona anche senza internet. Non cancellare i dati del browser durante il torneo.")
open(os.path.join(here,'index.html'),'w',encoding='utf-8').write(s)

files=['./','index.html','manifest.webmanifest','fonts/fonts.css']+['fonts/'+f for f in sorted(os.listdir(os.path.join(here,'fonts'))) if f.endswith('.woff2')]+['img/'+f for f in sorted(os.listdir(os.path.join(here,'img')))]+(['audio/'+f for f in sorted(os.listdir(os.path.join(here,'audio')))] if os.path.isdir(os.path.join(here,'audio')) else [])
h=hashlib.sha1()
for f in files[2:]:
    if f!='manifest.webmanifest':h.update(open(os.path.join(here,f),'rb').read())
h.update(s.encode())
ver=h.hexdigest()[:10]
manifest={"name":"Americana di padel","short_name":"Padel","start_url":"./","scope":"./","display":"standalone","orientation":"any",
 "background_color":"#1f5fbf","theme_color":"#1f5fbf","lang":"it",
 "icons":[{"src":"img/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"img/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"img/icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]}
json.dump(manifest,open(os.path.join(here,'manifest.webmanifest'),'w'),indent=1)
sw='''// Copia locale di tutti i file: l'app si apre e funziona anche senza internet.
const V='padel-%s',FILES=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
// prima la copia locale (veloce e offline), intanto aggiorna in background se c'è rete
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  // audio: il lettore chiede pezzi del file (Range) → li ritaglia dalla copia locale, così suona anche offline
  if(e.request.headers.has('range')){e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request.url,{ignoreSearch:true});if(!hit)return fetch(e.request);
    const buf=await hit.arrayBuffer(),m=/bytes=(\\d+)-(\\d*)/.exec(e.request.headers.get('range')||'')||[0,0,''],a=+m[1],z=m[2]?Math.min(+m[2],buf.byteLength-1):buf.byteLength-1;
    return new Response(buf.slice(a,z+1),{status:206,headers:{'Content-Type':hit.headers.get('Content-Type')||'audio/mpeg','Content-Range':`bytes ${a}-${z}/${buf.byteLength}`,'Content-Length':String(z-a+1),'Accept-Ranges':'bytes'}})}));return}
  e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:true});
    const net=fetch(e.request).then(r=>{if(r.status===200)c.put(e.request,r.clone());return r}).catch(()=>null);
    return hit||await net||(e.request.mode==='navigate'?c.match('index.html'):Response.error());
  }));
});
''' % (ver,json.dumps(files))
open(os.path.join(here,'sw.js'),'w').write(sw)
print('ok',ver,len(files),'file in cache')
