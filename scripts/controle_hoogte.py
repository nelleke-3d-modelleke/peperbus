"""Vergelijkt de bovenkant van het kerkmodel met de laserhoogtemeting (AHN DSM 0,5 m). Gebruik: controle_hoogte.py map_met_lok.py uit.png"""
import sys,json; import numpy as np; sys.path.insert(0,sys.argv[1]); import os; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); uit=os.path.abspath(sys.argv[2]); os.chdir(sys.argv[1])
from lok import H
Z=np.load(R+'/renders/scene_kerk.npz'); x0,y0,st=-9,-28,.25; nx,ny=int(72/st),int(58/st); z=np.full((ny,nx),-1.)
for i,(k,kl) in enumerate(json.loads(str(Z['meta']))):
    if kl.startswith(('steen','lei0','lei1','lei2','leik0','leik1','leik2','bak','rbak','kbak')): continue
    v,f=Z['v%d'%i],Z['f%d'%i]
    for m in Z['m%d'%i]:
        p=((v@m[:3,:3].T)+m[:3,3])/1000; T=p[f]; a=np.floor((T[:,:,0].min(1)-x0)/st).astype(int); b=np.ceil((T[:,:,0].max(1)-x0)/st).astype(int); c=np.floor((T[:,:,1].min(1)-y0)/st).astype(int); d=np.ceil((T[:,:,1].max(1)-y0)/st).astype(int)
        for t,a_,b_,c_,d_ in zip(T,a,b,c,d):
            if b_-a_<2 and d_-c_<2: continue
            X,Y=np.meshgrid(np.arange(max(a_,0),min(b_+1,nx)),np.arange(max(c_,0),min(d_+1,ny)))
            if not X.size: continue
            px,py=x0+X*st,y0+Y*st; (x1,y1,z1),(x2,y2,z2),(x3,y3,z3)=t; D=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
            if abs(D)<1e-6: continue
            l=((y2-y3)*(px-x3)+(x3-x2)*(py-y3))/D; q=((y3-y1)*(px-x3)+(x1-x3)*(py-y3))/D; r=1-l-q; ok=(l>=-1e-6)&(q>=-1e-6)&(r>=-1e-6); h=l*z1+q*z2+r*z3
            z[Y[ok],X[ok]]=np.maximum(z[Y[ok],X[ok]],h[ok])
gx,gy=np.meshgrid(x0+np.arange(nx)*st,y0+np.arange(ny)*st); L=H(gx,gy)-9.2; e=z-L; m=(L>5)&(z>5)&(gx>7.5)
for nm,s in(('schip',(gx<28.5)&(abs(gy)<17.5)),('dwarsschip',(gx>29.5)&(gx<38.8)&(gy>-22.5)&(gy<22.8)),('koor en omgang',(gx>39.5)&(gx<54)&(gy>-9)&(gy<11)&(gx<49)),('beuk zuid',(gx>49.7)&(gx<57)&(gy>-25)&(gy<-5)),('beuk noord',(gx>50.5)&(gx<57)&(gy>8)&(gy<27))):
    q=e[m&s]; print('%-15s mediaan %+.2f m, 80%% binnen %.2f m, n=%d'%(nm,np.median(q),np.percentile(abs(q),80),len(q)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.figure(figsize=(13,9)); plt.imshow(np.where((L>4)|(z>4),e,np.nan)[::-1],extent=(x0,x0+nx*st,y0,y0+ny*st),cmap='RdBu',vmin=-3,vmax=3); plt.colorbar(label='model - laser (m)'); plt.savefig(uit,dpi=70)
