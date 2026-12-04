# Assemble the single self-contained index.html from src/
t = open('src/template.html').read()
bundle = open('three-bundle.js').read()
models = open('src/models.js').read(); view = open('src/view3d.js').read()
t = t.replace('/*__VIEW3D__*/', models + '\n' + view)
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
