/* Croatie Collection : garde la page d'accueil, les polices et les icônes pour jouer sans réseau.
   Les photos chiffrées sont gardées par la page elle-même (cache « croatie-fichiers »).
   Même adresse que d'autres jeux : on ne supprime QUE nos propres caches « croatie-coque- ». */
const COQUE='croatie-coque-b934d7b0c8';
const FICHIERS=['./','manifest.webmanifest','polices/polices.css','polices/caveat-latin-700-normal.woff2','polices/caveat-latin-ext-700-normal.woff2','polices/fredoka-latin-wght-normal.woff2','polices/fredoka-latin-ext-wght-normal.woff2','polices/nunito-latin-wght-normal.woff2','polices/nunito-latin-ext-wght-normal.woff2','icones/icone.svg','icones/icone-180.png','icones/icone-192.png','icones/icone-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(COQUE).then(c=>c.addAll(FICHIERS.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(l=>Promise.all(l.filter(n=>n.startsWith('croatie-coque-')&&n!==COQUE).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const r=e.request, u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin||u.pathname.includes('/f/'))return;
  if(r.mode==='navigate'){ // toujours la dernière version s'il y a du réseau
    e.respondWith((async()=>{const c=await caches.open(COQUE);
      try{const f=await Promise.race([fetch('./',{cache:'no-store'}),new Promise((_,n)=>setTimeout(n,5000))]);if(!f.ok)throw 0;await c.put('./',f.clone());return f}
      catch(x){return (await c.match('./'))||fetch(r)}})());return}
  e.respondWith(caches.open(COQUE).then(c=>c.match(r)).then(m=>m||fetch(r)));
});
