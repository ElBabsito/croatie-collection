import sys
from playwright.sync_api import sync_playwright
O=sys.argv[1]; s=open(sys.argv[1]+'/icones/icone.svg').read()
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,t,z in (('icone-180',180,1),('icone-192',192,1),('icone-512',512,1),('icone-maskable-512',512,.84)):
        g=b.new_page(viewport={'width':t,'height':t}); q=t*z
        g.set_content(f'<body style="margin:0;height:{t}px;display:grid;place-items:center;background:linear-gradient(#3aa3d0,#12507f)">'+s.replace('width="512" height="512"',f'width="{q}" height="{q}" style="display:block"',1).replace('<rect width="512" height="512" fill="url(#bg)"/>','' if z<1 else '<rect width="512" height="512" fill="url(#bg)"/>'))
        g.screenshot(path=f'{O}/icones/{n}.png')
    b.close()
