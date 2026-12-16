# Assemble the single self-contained index.html from src/
t = open('src/template.html').read()
bundle = open('three-bundle.js').read()
models = open('src/models.js').read(); view = open('src/view3d.js').read()
# Blender-made parts (assets/*.glb, built by blender/build_part.sh) embedded as base64 so the page stays no-network
import base64, glob, os, json as _json
glbs = {os.path.basename(f)[:-4]: base64.b64encode(open(f, 'rb').read()).decode() for f in sorted(glob.glob('assets/*.glb'))}
glbjs = 'window.BMG_GLB = ' + _json.dumps(glbs) + ';\n'
t = t.replace('/*__VIEW3D__*/', glbjs + models + '\n' + view)
t = t.replace('/*__THREE_BUNDLE__*/', bundle)
# first-screen rifle render and the subset woff2 fonts (src/fonts, OFL: Barlow, Barlow Condensed, IBM Plex Mono) embedded as data URIs
import re
t = t.replace('/*__HOME_RIFLE__*/', 'data:image/webp;base64,' + base64.b64encode(open('src/home-rifle.webp', 'rb').read()).decode())
t = re.sub(r'url\(fonts/([\w-]+\.woff2)\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode(open('src/fonts/' + m.group(1), 'rb').read()).decode() + ')', t)
assert '</script' not in bundle
# Self-contained build (every model embedded): index-offline.html, for opening from Google Drive / file://
open('index-offline.html', 'w').write(t)
print('index-offline.html', len(t))
# Web build (index.html): models are NOT embedded; each is a separate file models/<key>.<hash>.glb (meshopt, from models-src/ if present,
# else assets/), fetched on demand the first time its part is shown. The hash in the name lets the browser cache files for a long time.
import hashlib, shutil
srcdir = 'models-src' if os.path.isdir('models-src') else 'assets'
os.makedirs('models', exist_ok=True)
files = {}
for f in sorted(glob.glob(srcdir + '/*.glb')):
    k = os.path.basename(f)[:-4]; b = open(f, 'rb').read(); nm = '%s.%s.glb' % (k, hashlib.sha1(b).hexdigest()[:8]); files[k] = nm
    if not os.path.exists('models/' + nm): open('models/' + nm, 'wb').write(b)
for old in os.listdir('models'):
    if old not in files.values(): os.remove('models/' + old)
lazyjs = 'window.BMG_LAZY = ' + _json.dumps({'dir': 'models/', 'files': files}) + ';\n'
tl = t.replace(glbjs, lazyjs, 1); assert tl != t
open('index.html', 'w').write(tl)
print('index.html (lazy)', len(tl), 'models', len(files), 'from', srcdir)

# Sanity check: every part's url in the template must match data/sources.json (what the price checker visits)
import json, re
src = json.load(open('data/sources.json'))['parts']
tpl = dict(re.findall(r"\{id:'([^']+)', brand:'(?:[^'\\]|\\.)*', name:'(?:[^'\\]|\\.)*', price:[\d.]+(?:, approx:true)?,\s*url:'([^']*)'", open('src/template.html').read()))
bad = [i for i in tpl if src.get(i, {}).get('url') != tpl[i]] + [i for i in src if i not in tpl]
assert not bad, f'template/sources.json mismatch: {bad}'
print('sources.json matches', len(tpl), 'parts')
