import cv2, numpy as np, json, math, random, sys
from PIL import Image
sys.path.insert(0,'/workspace/bmg-scratch/v24')
R='/workspace/bmg-scratch/v23/'
SC=0.5
def mask(f):
    i=Image.open(R+f+'.webp')
    if i.mode=='RGBA': m=(np.array(i.getchannel('A'))>128)
    else: m=(np.array(i.convert('L'))<238)
    m=(m*255).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    return cv2.resize(m,None,fx=SC,fy=SC,interpolation=cv2.INTER_AREA)>127
PH={'main':'le321_main','f1':'le321_1','r3':'le321_3','r4':'le321_4'}
MK={k:mask(v) for k,v in PH.items()}
P0=dict(hx0=-1.45,hx1=0.5,hz0=-1.12,hz1=1.12,hy1=1.28, bev=0.06,
 aCz=0.58,aCy=0.66,aR=0.54,aXf=1.85, bCz=-0.62,bCy=0.66,bR=0.48,bXf=1.85,
 cx=-0.55,cz=0.62, bx=0.15,bz=-0.55, sx=-0.2,sy=0.62, kz=0.62,ky=0.7,kr=0.22,kx0=-1.85,
 mx0=-0.75,mx1=0.7,mz=0.55,my0=-0.42, lbx=1.3,lbz=0.0,lby=1.05,lx0=-0.7,lx1=0.55,lz0=-1.05,lz1=-0.78,ly0=-0.45,ly1=-0.12)
def cylpts(c,axis,r,x0,x1,n=24):
    pts=[]; 
    for k in range(n):
        a=2*math.pi*k/n; ca,sa=r*math.cos(a),r*math.sin(a)
        for t in (x0,x1):
            if axis=='x': pts.append((t,c[0]+ca,c[1]+sa))   # c=(y,z)
            elif axis=='y': pts.append((c[0]+ca,t,c[1]+sa))  # c=(x,z)
            else: pts.append((c[0]+ca,c[1]+sa,t))            # c=(x,y)
    return np.array(pts,float)
def boxpts(x0,x1,y0,y1,z0,z1): return np.array([(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],float)
def prims(p):
    L=[]
    L.append(('house',boxpts(p['hx0'],p['hx1'],0,p['hy1'],p['hz0'],p['hz1'])))
    for t,cz,cy,r,xf in (('A',p['aCz'],p['aCy'],p['aR'],p['aXf']),('B',p['bCz'],p['bCy'],p['bR'],p['bXf'])):
        L.append(('tube'+t,cylpts((cy,cz),'x',r,p['hx1']-0.3,xf-0.22)))
        L.append(('bez'+t,cylpts((cy,cz),'x',r+0.07,xf-0.25,xf)))
    L.append(('lobeB',boxpts(p['hx1']-0.1,p['lbx'],0.1,p['lby'],p['hz0'],p['lbz'])))
    L.append(('coin',cylpts((p['cx'],p['cz']),'y',0.3,p['hy1']-0.1,1.46)))
    L.append(('btn',cylpts((p['bx'],p['bz']),'y',0.3,p['hy1']-0.1,1.42)))
    L.append(('cap',cylpts((p['sx'],p['sy']),'z',0.28,p['hz1']-0.1,p['hz1']+0.12)))
    L.append(('knob',cylpts((p['ky'],p['kz']),'x',p['kr'],p['kx0'],p['hx0']+0.1)))
    L.append(('mount',boxpts(p['mx0'],p['mx1'],p['my0'],0.02,-p['mz'],p['mz'])))
    L.append(('lever',boxpts(p['lx0'],p['lx1'],p['ly0'],p['ly1'],p['lz0'],p['lz1'])))
    return L
def basis(az,el):
    a,e=math.radians(az),math.radians(el)
    d=np.array([math.cos(e)*math.cos(a),math.sin(e),math.cos(e)*math.sin(a)]); f=-d
    r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); return r,u,d
def sil(prs,cam,shape):
    az,el,s,tx,ty=cam; r,u,_=basis(az,el); m=np.zeros(shape,np.uint8)
    for _,pts in prs:
        xy=np.stack([tx+s*(pts@r), ty-s*(pts@u)],1)*SC
        h=cv2.convexHull(xy.astype(np.float32)); cv2.fillConvexPoly(m,h.astype(np.int32),1)
    return m>0
def iou(a,b): return (a&b).sum()/max(1,(a|b).sum())
def extents(p):
    pts=np.vstack([q for n,q in prims(p) if n not in('mount','lever')]); return pts.max(0)-pts.min(0), pts
def pen(p):
    e,_=extents(p); return abs(e[0]-3.7)+abs(e[2]-2.24)+abs(e[1]-1.46)+3*max(0,0.45-p['hx1'])+3*max(0,1.18-p['hy1'])+3*max(0,p['lbx']-1.6)+3*max(0,0.9-p['lby'])
def autocam(prs,m,az,el):
    r,u,_=basis(az,el); pts=np.vstack([q for _,q in prs]); X=pts@r; Y=-(pts@u)
    ys,xs=np.nonzero(m); xs=xs/SC; ys=ys/SC
    s=0.5*((xs.max()-xs.min())/(X.max()-X.min())+(ys.max()-ys.min())/(Y.max()-Y.min()))
    return [az,el,s,(xs.max()+xs.min())/2-s*(X.max()+X.min())/2,(ys.max()+ys.min())/2-s*(Y.max()+Y.min())/2]
def total(p,cams):
    prs=prims(p); return sum(1-iou(sil(prs,cams[k],MK[k].shape),MK[k]) for k in MK)+0.5*pen(p)
if __name__=='__main__':
    random.seed(1); P=dict(P0)
    init={'main':(50,25),'f1':(-40,25),'r3':(-140,28),'r4':(140,28)}
    cams={}
    for k,(a0,e0) in init.items():
        best=None
        for a in range(a0-25,a0+26,5):
            for e in range(e0-15,e0+16,5):
                c=autocam(prims(P),MK[k],a,e); v=1-iou(sil(prims(P),c,MK[k].shape),MK[k])
                if best is None or v<best[0]: best=(v,c)
        cams[k]=best[1]; print(k,round(1-best[0],3),[round(x,1) for x in best[1]])
    cur=total(P,cams); print('start',cur)
    keys=[k for k in P if k!='bev']
    step={k:0.06 for k in keys}
    for it in range(7000):
        k=random.choice(keys+['cam']*6)
        if k=='cam':
            ck=random.choice(list(cams)); i=random.randrange(5); old=cams[ck][:]
            cams[ck][i]+=random.gauss(0,[2,2,2,4,4][i])*(0.5 if it>3000 else 1)
            v=total(P,cams)
            if v<cur: cur=v
            else: cams[ck]=old
        else:
            old=P[k]; P[k]+=random.gauss(0,step[k]*(0.5 if it>3000 else 1))
            v=total(P,cams)
            if v<cur: cur=v
            else: P[k]=old
        if it%1000==0: print(it,round(cur,4))
    e,_=extents(P); print('final',cur,'ext',e)
    prs=prims(P)
    for k in MK: print(k,'IoU',round(iou(sil(prs,cams[k],MK[k].shape),MK[k]),3))
    json.dump({'P':P,'cams':cams},open('fit.json','w'),indent=1)
