"""Icônes PNG du site et de l'iPhone, depuis icones/icone.svg (même dessin que android/icone-apk.svg).
python3 icones.py <dépôt>. Ronde sur Android : « maskable » a plus de marge autour de la carte."""
import sys
from playwright.sync_api import sync_playwright
O=sys.argv[1]; s=open(O+'/icones/icone.svg').read()
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,t,vue in (('icone-180',180,'15 15 78 78'),('icone-192',192,'15 15 78 78'),('icone-512',512,'15 15 78 78'),('icone-maskable-512',512,'6 6 96 96')):
        g=b.new_page(viewport={'width':t,'height':t}); a='width="512" height="512" viewBox="15 15 78 78"'; assert s.count(a)==1
        g.set_content('<body style="margin:0;background:#dfc79f">'+s.replace(a,f'width="{t}" height="{t}" viewBox="{vue}" style="display:block"'))
        g.screenshot(path=f'{O}/icones/{n}.png')
    b.close()
