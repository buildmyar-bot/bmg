"""v29 helper (scratch tool, needs the reference masks from the maker manuals; see refs.md v29): renders lpvo_mock.py at the reference drawing pose (el deg above) and prints the silhouette IoU vs the traced mask. Paths point at the scratch dir used on the box."""
import json, sys, subprocess, numpy as np
from PIL import Image
R='ref/im/'
REF={'pst':('pst_flip.png',500,200,133,30.9,105.5),'se16':('se16_comp_f.png',500,288,23,41.33,144.0),'razor':('rz-004.png',710,181,42,62.0,100.5),'venom':('ven-003.png',439,131,8,41.07,66.5)}
def run(v, el, extra=''):
    mk,W,H,x0,ppi,yc=REF[v]
    json.dump(dict(W=W*4,H=H*4,ppi=ppi*4,x0=x0*4,yc=yc*4,el=el),open(f'r/fit_{v}.json','w'))
    subprocess.run(f'cd /workspace/ar15-builder && blender -b --python blender/lpvo_mock.py -- {v} /workspace/bmg-scratch/v29/r {extra} 2>&1 | grep -E "Error|Traceback"',shell=True)
    ref=np.array(Image.open(R+mk).convert('L').resize((W*4,H*4)))>128
    m=np.array(Image.open(f'r/{v}_fit.png').convert('L'))>128
    iou=(ref&m).sum()/(ref|m).sum()
    ov=np.zeros(ref.shape+(3,),np.uint8); ov[ref&m]=(180,180,180); ov[ref&~m]=(255,60,60); ov[m&~ref]=(60,100,255)
    Image.fromarray(ov).save(f'r/{v}_ov.png'); print(v,'el',el,'IoU',round(iou,4),'refonly(red)',int((ref&~m).sum()),'mockonly(blue)',int((m&~ref).sum()))
if __name__=='__main__':
    run(sys.argv[1], float(sys.argv[2]), ' '.join(sys.argv[3:]))
