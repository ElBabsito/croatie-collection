#!/usr/bin/env python3
"""Construit l'appli chiffrée. Aucun texte, photo ni code en clair ne sort dans <sortie>.
python3 construire.py <sources> <photos> <secret> <polices npm> <sortie>
<secret> contient code.txt (5 mots) et maitre.key (32 octets) : NE JAMAIS les mettre dans le dépôt."""
import sys,os,re,json,hmac,hashlib,base64,shutil,unicodedata
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
S,P,K,N,O=sys.argv[1:6]; ICI=os.path.dirname(os.path.abspath(__file__)); TOURS=600000
lire=lambda f:open(f,encoding='utf-8').read(); b=lambda x:base64.b64encode(x).decode()
def ecrire(f,t):
    os.makedirs(os.path.dirname(f) or '.',exist_ok=True); open(f,'wb').write(t if isinstance(t,bytes) else t.encode())
maitre=open(f'{K}/maitre.key','rb').read(); assert len(maitre)==32
code=unicodedata.normalize('NFD',lire(f'{K}/code.txt')); code=' '.join(re.findall('[a-z]+',''.join(c for c in code if not unicodedata.combining(c)).lower())); assert len(code.split())==5
d=lambda e,x:hmac.new(maitre,e+hashlib.sha256(x).digest(),hashlib.sha256).digest()
# nom et iv dépendent du contenu : un fichier inchangé garde son nom, la famille ne le retélécharge pas
def chiffrer(x,quoi):
    iv=d(b'iv|'+quoi,x)[:12]; c=iv+AESGCM(maitre).encrypt(iv,x,None); nom='f/'+d(b'nom|'+quoi,x).hex()[:20]+'.bin'; ecrire(f'{O}/{nom}',c); return nom
for x in ('f','polices','icones'): shutil.rmtree(f'{O}/{x}',ignore_errors=True)
fich={'img/'+f:chiffrer(open(f'{P}/{f}','rb').read(),f.encode()) for f in sorted(os.listdir(P))}
# --- le jeu
MARQ=json.loads(lire(f'{S}/data/marqueurs.json'))
t=lire(f'{S}/template-feux-artifice.html'); cartes=json.loads(lire(f'{S}/data/cards.json')); series=json.loads(lire(f'{S}/data/series.json'))
for c in cartes: assert c['img'] in fich and c.get('video',c['img']) in fich,c['id']
for k,v in MARQ.items(): t=t.replace(k,v)
J=lambda o:json.dumps(o,ensure_ascii=False)
t=t.replace('__TEST__','false').replace('__SKIP__','false').replace('__SERIES__',J(series)).replace('__CARDS__',J(cartes))
def rempl(t,a,n): assert t.count(a)==1,(t.count(a),a); return t.replace(a,n)
t=rempl(t,'let CARDS = BASE.slice();','BASE.forEach(c=>{const f=c.img,v=c.video;c._f=f;Object.defineProperty(c,"img",{get:()=>PHOTOS.url(f)});if(v)Object.defineProperty(c,"video",{get:()=>PHOTOS.url(v)});});\nlet CARDS = BASE.slice();')
t=rempl(t,'setTimeout(()=>startStack(cards),950);','Promise.all([wait(950),PHOTOS.prets(cards.map(c=>c._f),6000)]).then(()=>startStack(cards));')
t=rempl(t,'<div class="badge"></div>','<img class="badge" src="icones/icone.svg" alt="" style="background:none;border:0">') if '--icone' in sys.argv else t
t=re.sub(r'<button class="btn ghost sm" id="skip"[^>]*>.*?</button>','',t); a=t.index('if(SKIP){'); z=t.index('if(TEST){',a); t=t[:a]+t[z:]
# --- sauvegarde en ligne (la clé des albums reste dans les sources chiffrées)
nu={x:lire(f'{S}/nuage.{x}') for x in ('js','css','html')}; ca=lire(f'{S}/cle-albums.txt').strip(); assert len(ca)==48
t=rempl(t,'</style>',nu['css']+'</style>'); t=rempl(t,'<div class="toast" id="toast"></div>',nu['html']+'<div class="toast" id="toast"></div>')
t=rempl(t,'<i id="pb" style="width:0"></i></div>','<i id="pb" style="width:0"></i></div><div class="nu-etat" id="nuEtat"></div>')
t=rempl(t,'<!-- SAUVEGARDE -->','<div class="legend"><h3>Ma sauvegarde</h3><div id="nuInfos"></div></div>')
t=rempl(t,'updateProg();\n</script>','updateProg();\n'+nu['js'].replace('__CLE_ALBUMS__',ca)+'</script>')
# --- onglet Échanges
ec={x:lire(f'{S}/{x}') for x in ('cadres.css','echanges.css','echanges.html','echanges.js','enveloppe.css','enveloppe.js','carnet.css','pictos.css')}
t=rempl(t,'</style>',ec['cadres.css']+ec['echanges.css']+ec['enveloppe.css']+ec['carnet.css']+ec['pictos.css']+'</style>'); t=rempl(t,'<div class="toast" id="toast"></div>',ec['echanges.html']+'<div class="toast" id="toast"></div>')
t=rempl(t,'  <!-- ONGLET ECHANGES -->','  <section class="view" id="v-echanges"></section>')
t=rempl(t,'  <!-- BOUTON ECHANGES -->','  <button data-v="echanges"><span class="ic"><u class="pi pi-echanges" aria-hidden="true"></u><u class="pi pi-echanges-c" aria-hidden="true"></u></span>Échanges<span class="ec-pt" id="ecPt"></span></button>')
i=t.rindex('</script>'); t=t[:i]+ec['enveloppe.js']+ec['echanges.js']+t[i:]
css=t[t.index('<style>')+7:t.index('</style>')]; corps=t[t.index('<body>')+6:t.index('<script>')]; js=t[t.index('<script>')+8:t.index('</script>')]
assert '__' not in re.sub(r'__proto__','',js) or not re.search(r'__[A-Z0-9]+__',js)
jeu=chiffrer(J({'css':css,'html':corps,'js':js,'fichiers':fich}).encode(),b'jeu')
# sources, chiffrées elles aussi, pour pouvoir reprendre le travail avec le seul code
src=chiffrer(J({f:lire(f'{S}/{f}') for f in ('template-feux-artifice.html','data/cards.json','data/series.json','data/marqueurs.json','ecran.html','icone.svg','nuage.js','nuage.css','nuage.html','cle-albums.txt','essai.js','cadres.css','echanges.css','echanges.html','echanges.js','enveloppe.css','enveloppe.js','carnet.css','pictos.css','pictos-regles.css','pictos-dessins.py','pictos-rendu.py')}).encode(),b'sources')
ess=chiffrer(lire(f'{S}/essai.js').replace('__CLE_ALBUMS__',ca).encode(),b'essai'); ecrire(f'{O}/essai.html',lire(f'{ICI}/essai.html'))
h=lire(f'{ICI}/essai.html'); assert h.count("fetch('./'")==1==h.count('fetch(C.essai)') # essai/f/ : adresse que sw.js laisse passer
ecrire(f'{O}/essai/f/index.html',h.replace("fetch('./'","fetch('../../'").replace('fetch(C.essai)',"fetch('../../'+C.essai)"))
# --- polices et icônes
R={'latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD','latin-ext':'U+0100-0130,U+0132-0151,U+0154-02BA,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+2113'}
fc='';pol=[]
for nom,pk,f,g in (('Caveat','@fontsource/caveat','caveat-%s-700-normal','600 700'),('Patrick','@fontsource/patrick-hand','patrick-hand-%s-400-normal','1 1000')): # 1 1000 : une seule épaisseur, le téléphone n'invente pas de faux gras
    for r in R:
        n=(f%r)+'.woff2'; ecrire(f'{O}/polices/{n}',open(f'{N}/{pk}/files/{n}','rb').read()); pol.append('polices/'+n)
        fc+=f"@font-face{{font-family:{nom};font-weight:{g};font-display:swap;{'size-adjust:112%;' if nom=='Patrick' else ''}src:url({n}) format('woff2');unicode-range:{R[r]}}}\n"
    ecrire(f'{O}/polices/LICENCE-{nom}.txt',lire(f'{N}/{pk}/LICENSE'))
ecrire(f'{O}/polices/manuscrit.css',fc); ecrire(f'{O}/icones/icone.svg',lire(f'{S}/icone.svg'))
# --- la coque : écran du code, sans boutons de test
e=lire(f'{S}/ecran.html'); st=re.findall(r'<style>.*?</style>',e,re.S); assert len(st)==4
styles='\n'.join(x.replace('<style>','<style data-code>') for x in st[:3])
ecran=re.search(r'<main class="scene" id="code">.*?</main>',e,re.S)[0].replace('id="code"','id="code" hidden').replace('icone.svg','icones/icone.svg')
sel=d(b'sel',code.encode())[:16]; kek=hashlib.pbkdf2_hmac('sha256',code.encode(),sel,TOURS,32); iv=d(b'ivcle',code.encode())[:12]
conf=J({'sel':b(sel),'tours':TOURS,'cle':b(iv+AESGCM(kek).encrypt(iv,maitre,None)),'jeu':jeu,'sources':src,'essai':ess})
page=lire(f'{ICI}/coque.html').replace('__STYLES__',styles).replace('__CODE__',ecran).replace('__CONFIG__',conf)
ecrire(f'{O}/index.html',page)
v=hashlib.sha256((page+fc).encode()).hexdigest()[:10]
ecrire(f'{O}/sw.js',lire(f'{ICI}/sw.js').replace('__VERSION__',v).replace('__POLICES__',','.join(f"'{x}'" for x in pol)))
ecrire(f'{O}/manifest.webmanifest',json.dumps({'name':'Croatie Collection','short_name':'Croatie','description':"L'album de cartes de la famille.",'lang':'fr','id':'/croatie-collection/','start_url':'./','scope':'./','display':'standalone','orientation':'portrait','background_color':'#fbf6ec','theme_color':'#fbf6ec','icons':[{'src':'icones/icone-192.png','sizes':'192x192','type':'image/png'},{'src':'icones/icone-512.png','sizes':'512x512','type':'image/png'},{'src':'icones/icone-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},ensure_ascii=False,indent=1))
ecrire(f'{O}/.nojekyll',''); ecrire(f'{O}/robots.txt','User-agent: *\nDisallow: /\n')
print(len(fich),'fichiers chiffrés, version',v)
