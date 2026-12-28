# Test de l'appli Android (TWA) : projet android/ et, si CROATIE_APK=chemin/vers/croatie.apk, l'APK fabriqué.
# L'APK se récupère dans la Release « apk » du dépôt.
import json, os, re, sys
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A = os.path.join(R, 'android')
PKG = 'io.github.elbabsito.croatie'
FP = '4F:E9:2E:64:4C:13:F6:3A:8C:31:D2:DF:C7:60:8C:E6:6F:83:0A:2E:CE:10:75:A1:6C:2B:5F:C5:AC:3C:CA:61'
BG = '#0B2340'
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)

# 1) twa-manifest.json
m = json.load(open(os.path.join(A, 'twa-manifest.json')))
chk(m['packageId'] == PKG, 'identifiant')
chk(m['host'] == 'elbabsito.github.io', 'domaine')
chk(m['startUrl'] == '/croatie-collection/', 'adresse de départ')
chk(m['launcherName'] == 'Croatie' and m['name'] == 'Croatie Collection', 'noms')
chk(m['orientation'] == 'portrait' and m['display'] == 'standalone', 'portrait / plein écran')
for k in ['themeColor', 'navigationColor', 'backgroundColor', 'navigationDividerColor']:
    chk(m[k].upper() == BG, 'couleur ' + k)
chk(m['enableNotifications'] is False, 'pas de notifications')
chk(m['fallbackType'] == 'customtabs', 'repli Custom Tabs')
chk(m['signingKey']['alias'] == 'croatie', 'alias de la clé')
for k in ['iconUrl', 'maskableIconUrl', 'webManifestUrl', 'fullScopeUrl']:
    chk(m[k].startswith('https://elbabsito.github.io/croatie-collection/'), 'URL ' + k)

# 2) build.gradle, ressources
g = open(os.path.join(A, 'app', 'build.gradle')).read()
chk(f"applicationId \"{PKG}\"" in g, 'applicationId gradle')
chk('localhost' not in g and 'localhost' not in open(os.path.join(A, 'twa-manifest.json')).read(), 'aucune adresse localhost')
chk(re.search(r'versionName "\d+\.\d+\.\d+"', g) is not None, 'versionName')
chk("hostName: 'elbabsito.github.io'" in g and "launchUrl: '/croatie-collection/'" in g, 'domaine / adresse gradle')
chk('minifyEnabled false' in g and 'minifyEnabled true' not in g, 'pas de compactage R8 (plantage R.u en 1.0.0/1.0.1)')
mf = open(os.path.join(A, 'app/src/main/AndroidManifest.xml')).read()
chk('trusted.ManageDataLauncherActivity' in mf, 'activité ManageDataLauncherActivity déclarée (plantage 1.0.2)')
chk('jcenter' not in open(os.path.join(A, 'build.gradle')).read(), 'pas de jcenter')
ic = open(os.path.join(A, 'app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml')).read()
chk('@color/fondIcone' in ic and 'color/white' not in ic and '8.5dp' not in ic, 'icône adaptative pleine sur fond beige')
chk('<color name="fondIcone">#DFC79F</color>' in open(os.path.join(A, 'app/src/main/res/values/colors.xml')).read(), 'couleur fondIcone')
for d, n in [('mdpi', 300), ('hdpi', 450), ('xhdpi', 600), ('xxhdpi', 900), ('xxxhdpi', 1200)]:
    im = Image.open(os.path.join(A, f'app/src/main/res/drawable-{d}/splash.png')).convert('RGBA')
    chk(im.size == (n, n), f'taille splash {d}')
    chk(im.getpixel((2, 2))[3] == 0 and im.getpixel((n // 2, int(n * .6)))[3] == 255, f'splash {d} : fond transparent, icône opaque')
for d in ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']:
    chk(os.path.exists(os.path.join(A, f'app/src/main/res/mipmap-{d}/ic_maskable.png')), f'icône {d}')
chk(not any(f.endswith(('.keystore', '.jks')) for _, _, fs in os.walk(R) for f in fs), 'aucune clé dans le dépôt')

# 3) fabrication automatique
w = open(os.path.join(R, '.github/workflows/apk.yml')).read()
chk('secrets.CROATIE_KEYSTORE' in w and 'secrets.CROATIE_KEY_PASSWORD' in w, 'secrets utilisés')
chk('apksigner' in w and 'zipalign' in w and 'gh release create apk ' in w, 'signature et publication')

# 4) APK fabriqué (facultatif)
apk = os.environ.get('CROATIE_APK')
if apk:
    import logging; logging.disable(logging.CRITICAL)
    try:
        from loguru import logger; logger.remove()
    except Exception: pass
    from androguard.core.apk import APK
    a = APK(apk)
    chk(a.get_package() == PKG, 'APK : identifiant')
    chk(a.get_app_name() == 'Croatie Collection', 'APK : nom')
    chk(int(a.get_min_sdk_version()) >= 24 and int(a.get_target_sdk_version()) >= 34, 'APK : versions Android')
    chk(a.get_main_activity().endswith('LauncherActivity'), 'APK : activité de lancement')
    r = a.get_android_resources()
    val = lambda t, n: r.get_resolved_res_configs(r.get_res_id_by_key(PKG, t, n))[0][1]
    chk(val('string', 'launchUrl') == 'https://elbabsito.github.io/croatie-collection/', 'APK : adresse')
    chk(val('string', 'launcherName') == 'Croatie', 'APK : nom sous l\'icône')
    chk('"site": "https://elbabsito.github.io"' in val('string', 'assetStatements').replace('\\"', '"'), 'APK : lien vers le site')
    chk(val('color', 'colorPrimary').upper().endswith(BG[1:]), 'APK : couleur des barres')
    certs = a.get_certificates_der_v3() or a.get_certificates_der_v2()
    import hashlib
    fps = [':'.join(f'{b:02X}' for b in hashlib.sha256(c).digest()) for c in certs]
    chk(FP in fps, 'APK : signé avec la clé de l\'utilisateur')
    chk(a.is_signed_v2() or a.is_signed_v3(), 'APK : signature v2/v3')
    chk(os.path.getsize(apk) < 8_000_000, 'APK : taille < 8 Mo')
    # Classes de la bibliothèque TWA non renommées, et chaque composant du manifeste existe dans le code
    from androguard.core.dex import DEX
    import zipfile
    z = zipfile.ZipFile(apk)
    cls = set()
    for n in z.namelist():
        if n.startswith('classes') and n.endswith('.dex'):
            cls |= {c.get_name()[1:-1].replace('/', '.') for c in DEX(z.read(n)).get_classes()}
    chk('com.google.androidbrowserhelper.trusted.LauncherActivity' in cls, 'APK : LauncherActivity de la bibliothèque non renommée')
    comps = a.get_activities() + a.get_services() + a.get_receivers() + a.get_providers()
    miss = [c for c in comps if c not in cls]
    chk('com.google.androidbrowserhelper.trusted.ManageDataLauncherActivity' in a.get_activities(), 'APK : ManageDataLauncherActivity déclarée')
    chk(not miss, 'APK : composants du manifeste absents du code : ' + ', '.join(miss))
    chk(not any(c.startswith('R.') or re.match(r'^[a-z]{1,2}\.[a-z]{1,2}$', c) for c in cls if c.count('.') == 1), 'APK : pas de classes renommées par R8')

print(f't_apk : {ok}/{ok + fail}' + ('' if apk else ' (sans APK : CROATIE_APK non fourni)'))
sys.exit(1 if fail else 0)
