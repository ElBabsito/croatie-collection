#!/usr/bin/env python3
"""Retrouve les sources et les photos à partir du dépôt et du code famille.
python3 ouvrir.py <dépôt> <dossier de sortie HORS du dépôt>   (le code est demandé au clavier)"""
import sys,re,json,base64,hashlib,os,getpass,unicodedata
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
D,O=sys.argv[1:3]; assert not os.path.abspath(O).startswith(os.path.abspath(D)+os.sep),'sortie dans le dépôt : refusé'
C=json.loads(re.search(r'const C=(\{.*?\});',open(f'{D}/index.html',encoding='utf-8').read())[1]); u=base64.b64decode
c=unicodedata.normalize('NFD',getpass.getpass('Les 5 mots : ')); c=' '.join(re.findall('[a-z]+',''.join(x for x in c if not unicodedata.combining(x)).lower()))
op=lambda k,o:AESGCM(k).decrypt(o[:12],o[12:],None); m=op(hashlib.pbkdf2_hmac('sha256',c.encode(),u(C['sel']),C['tours'],32),u(C['cle']))
f=lambda n:op(m,open(f'{D}/{n}','rb').read())
def e(p,x): p=f'{O}/{p}'; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(x)
for n,x in json.loads(f(C['sources'])).items(): e('sources/'+n,x.encode())
for n,x in json.loads(f(C['jeu']))['fichiers'].items(): e('photos/'+n[4:],f(x))
e('secret/maitre.key',m); e('secret/code.txt',c.encode()); print('ok')
