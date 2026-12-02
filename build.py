# Assemble the single self-contained index.html from src/
t = open('src/template.html').read()
bundle = open('three-bundle.js').read()
models = open('src/models.js').read(); view = open('src/view3d.js').read()
t = t.replace('/*__VIEW3D__*/', models + '\n' + view)
t = t.replace('/*__THREE_BUNDLE__*/', bundle)
assert '</script' not in bundle
open('index.html', 'w').write(t)
print('index.html', len(t))
