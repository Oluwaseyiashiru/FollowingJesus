"""Make the real land the website draws, from open elevation data (Terrain Tiles on AWS).

python3 tools/scenery/terrain.py OUT_FOLDER   (needs numpy and Pillow; the tiles are kept in OUT_FOLDER/dl)
Each region gives NAME.webp (slope in red and green, height and water in blue) and NAME_h.png (height).
"""
import io
import math
import os
import sys
import urllib.request

import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

os.makedirs(sys.argv[1] + '/dl', exist_ok=True)
os.chdir(sys.argv[1])
def X(lon,z): return (lon+180)/360*2**z
def Y(lat,z): r=math.radians(lat); return (1-math.asinh(math.tan(r))/math.pi)/2*2**z
def get(a):
    z,x,y=a; p=f'dl/{z}_{x}_{y}.png'
    try: b=open(p,'rb').read()
    except OSError:
        for k in range(4):
            try: b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=20).read();break
            except Exception as e: err=e
        else: raise err
        open(p,'wb').write(b)
    return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32)
def region(name,z,w,e,s,n,W):
    x0,x1,y0,y1=int(X(w,z)),int(X(e,z)),int(Y(n,z)),int(Y(s,z))
    T=[(z,x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]
    with ThreadPoolExecutor(16) as ex: R=list(ex.map(get,T))
    nx=x1-x0+1; ny=y1-y0+1; H=np.zeros((ny*256,nx*256),np.float32)
    for (z_,x,y),t in zip(T,R): H[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    hh=int(W*ny/nx); H=np.asarray(Image.fromarray(H).resize((W,hh),Image.LANCZOS))
    b=[v/2**z for v in (x0,y0,x1+1,y1+1)]
    lon=(b[0]+(np.arange(W)+.5)/W*(b[2]-b[0]))*360-180
    my=b[1]+(np.arange(hh)+.5)/hh*(b[3]-b[1]); lat=np.degrees(np.arctan(np.sinh(math.pi*(1-2*my))))
    LO,LA=np.meshgrid(lon,lat)
    jord=(LO>35.2+np.maximum(0,LA-32.9)*.6)&(LO<36.6)&(LA>29.7)&(LA<33.8)
    wat=(H<.5)&~jord&~((LA<30.6)&(LO>20.8)&(LO<32.2))
    wat|=(name=='land')&(LO>34.8)&(LO<35.2+np.maximum(0,LA-32.9)*.6)&(LA>32.9)&(H<.5)
    wat|=jord&(LA>32.69)&(LA<32.91)&(LO>35.49)&(LO<35.67)&(H<-209)
    wat|=jord&(LA<31.86)&(LA>30.9)&(H<-395)
    px=40075016*(b[2]-b[0])/W*np.cos(np.radians(LA))
    L=np.where(wat&~jord,0,H)
    gy,gx=np.gradient(L); gx/=px; gy/=px
    k=3.2
    N=np.stack([-gx*k,-gy*k,np.ones_like(gx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    B=np.where(wat,0,60+195*np.sqrt(np.clip((L+430)/3400,0,1)))
    Image.fromarray(np.dstack([(N[...,0]*.5+.5)*255,(N[...,1]*.5+.5)*255,B]).round().clip(0,255).astype(np.uint8)).save(f'{name}.webp',quality=88,method=5)
    h2=np.asarray(Image.fromarray(np.where(wat,np.where(jord,np.where(LA>32,-210,-396),0),L).astype(np.float32)).resize((W//2,hh//2),Image.BOX))
    v=((h2+500)*8).round().clip(0,65535).astype(np.uint16)   # 12.5 cm steps
    Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype(np.uint8)).save(f'{name}_h.png',optimize=True)
    print(name,H.shape,b,H.min(),H.max(),wat.mean())
for r in (('land', 10, 34.0, 36.6, 30.9, 33.9, 1536), ('phil', 10, 23.5, 25.1, 40.3, 41.6, 900),
          # only for the still pictures of the months
          ('antioch', 10, 35.5, 36.9, 35.6, 36.8, 900), ('troas', 10, 25.4, 27.0, 39.2, 40.4, 900), ('corinth', 10, 22.1, 23.7, 37.3, 38.5, 900)):
    region(*r)
