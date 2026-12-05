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
assert '</script' not in bundle
open('index.html', 'w').write(t)
print('index.html', len(t))

# Sanity check: every part's url in the template must match data/sources.json (what the price checker visits)
import json, re
src = json.load(open('data/sources.json'))['parts']
tpl = dict(re.findall(r"\{id:'([^']+)', brand:'(?:[^'\\]|\\.)*', name:'(?:[^'\\]|\\.)*', price:[\d.]+(?:, approx:true)?,\s*url:'([^']*)'", open('src/template.html').read()))
bad = [i for i in tpl if src.get(i, {}).get('url') != tpl[i]] + [i for i in src if i not in tpl]
assert not bad, f'template/sources.json mismatch: {bad}'
print('sources.json matches', len(tpl), 'parts')
