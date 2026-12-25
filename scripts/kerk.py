"""Sint-Gertrudiskerk zelf (schip, dwarsschip, koor, zijbeuk 'Nieuwe Werck'). Wordt door bouw_toren.py ingelezen als KERK=1.
Assen gelijk aan de toren. Maten: [L] laserhoogtemeting AHN + BAG-omtrek (0,5 m raster, 3,5 graden gedraaid, z = NAP - 9,2 m),
[P] foto's (+-0,3 m), [A] aangenomen. Alleen de buitenkant; binnen is het model hol."""
log('kerk'); KG='7 Kerk/'
S_,N_,O_,W_=(0,-1,0),(0,1,0),(1,0,0),(-1,0,0)
YZ,YN,XW=-18300,18200,-6200                    # buitenvlak zuid-, noord- en westgevel schip [L]
TX,TB,TZ,TN=34150,5150,-23500,23600            # dwarsschip: hart, halve breedte, kopgevels [L]
B_TOREN=B; KY=900; OX=57600                               # hart koor, buitenvlak oostwand [L]
def plaats(n,x,y): return frame(n,V(x,y,0))
# ---- hulpjes
def klijst(*a):
    """hoofdlijst van de toren, met het muurvlak op y=0"""
    q=hoofdlijst(*a); q.translate(V(0,B_TOREN,0)); return q
def veelvlak(vl):
    """solid uit een lijst vlakken (elk een lijst punten)"""
    s=Part.Solid(Part.Shell([Part.Face(Part.makePolygon([V(*p) for p in f]+[V(*f[0])])) for f in vl]))
    if s.Volume<0: s.reverse()
    return s
def prisma(pts,z0,z1): return Part.Face(Part.makePolygon([V(x,y,z0) for x,y in pts]+[V(*pts[0],z0)])).extrude(V(0,0,z1-z0))
def profiel(pts,x0,x1): return Part.Face(Part.makePolygon([V(x0,y,z) for y,z in pts]+[V(x0,*pts[0])])).extrude(V(x1-x0,0,0))
def tracering(w,zt,h,zb,k,d,dik,y):
    """k lichten; de montants lopen in de boog door als elkaar kruisende bogen"""
    R=(w*w+h*h)/(2*w); zs=zt-h; f=Part.Face(boog(w,zt,h,zb)); g=[f.cut(Part.Face(boog(w-d,zt-d*1.5,h-d*.9,zb+d)))]
    kap=Part.Face(boog(w,zt,h,zs-2))
    for i in range(1,k):
        u=-w+2*w*i/k; g.append(Part.Face(Part.makePolygon([V(a,0,b) for a,b in((u-d/2,zb),(u+d/2,zb),(u+d/2,zs),(u-d/2,zs),(u-d/2,zb))])))
        for e in(-1,1): g.append(ring(u+e*R,zs,R,d).common(kap))
    q=g[0].fuse(g[1:]).extrude(V(0,dik,0)); q.translate(V(0,y,0)); return q
def ruit(w,zt,h,zb,y,dx=250,dz=300):
    """glas en loodroeden"""
    p=pr(boog(w,zt,h,zb),y-50,y+50); r=[box(-w,w,y-22,y-8,z,z+16) for z in np.arange(zb+dz,zt,dz)]+[box(x-7,x+7,y-20,y-8,zb,zt) for x in np.arange(-w+dx/2,w,dx)]
    return pr(boog(w,zt,h,zb),y,y+15),comp(r).common(p)
def sleuf(w0,w1,zt,h,zb,d,diep):
    """vensteropening met schuine, geprofileerde negge: w0 buiten, w1 binnen"""
    k=(w0-w1); a=pr(boog(w0,zt+k,h+k*.7,zb-60),-60,90); b=Part.makeLoft([boog(w0-90,zt+k-100,h+k*.7-60,zb-60,89),boog(w1,zt,h,zb,d)],True,True)
    return a.fuse([b,pr(boog(w1,zt,h,zb),d-5,diep)])
def water(x0,x1,y0,y1,z,e=90):
    """waterlijst rond een rechthoek, schuin afgedekt"""
    p=lambda d,zz:Part.makePolygon([V(a,b,zz) for a,b in((x0-d,y0-d),(x1+d,y0-d),(x1+d,y1),(x0-d,y1),(x0-d,y0-d))])
    return box(x0-e,x1+e,y0-e,y1,z-90,z+30).fuse(Part.makeLoft([p(e,z+30),p(4,z+130)],True,True))
def steunbeer(b,trap,top,schuin):
    """trap: [(z0,z1,uitsprong)]; hart op x=0, muurvlak y=0"""
    s=[box(-b/2,b/2,-u,40,z0,z1) for z0,z1,u in trap]; u=trap[-1][2]
    s.append(profiel([(-u-60,top),(-u-60,top+90),(40,top+schuin),(40,top)],-b/2-60,b/2+60)); return fuse(s)
def beerlijst(b,trap): return comp([water(-b/2,b/2,-u,30,z1-60) for z0,z1,u in trap[:-1]]+[water(-b/2-20,b/2+20,-trap[0][2]-60,30,1500,70)])
def stenen_k(nm,vlakken,groep,mats=None,soort='steen'):
    """losse stenen, baksteen of leien op een lijst vlakken"""
    st=[[] for _ in range(5 if soort=='steen' else 3 if soort=='lei' else 2)]
    for f in vlakken:
        if f.Area<4e4: continue
        if f.Surface.TypeId!='Part::GeomPlane':
            if soort=='steen': tegel_uv(f,st)
        elif soort=='steen': tegel(f,lagen if abs(f.normalAt(0,0).z)<.02 else [i*170 for i in range(400)],(240,560),14,16,st,2.2)
        elif soort=='lei': tegel(f,[i*230 for i in range(330)],(330,400),6,11,st,1.5)
        else: tegel(f,[i*75 for i in range(400)],(225,235),10,7,st,1)
    for i,t in enumerate(st): 
        if t: mesh('%s - %s %d'%(nm,soort,i+1),t,groep,{'steen':'steen','lei':'lei','bak':'kbak'}[soort]+str(i),mats)
def buiten(s,extra=lambda f,c,n:True):
    """zichtbare vlakken van een lokaal getekend muurdeel (voorkant = -y)"""
    r=[]
    for f in s.Faces:
        vl=f.Surface.TypeId=='Part::GeomPlane'; n=f.normalAt(0,0); c=f.CenterOfMass
        if vl and(n.y>.3 or n.z<-.05 or n.z>.93): continue
        if extra(f,c,n): r.append(f)
    return r
def rechthoek(n,o,u0,u1,z0,z1):
    f=Part.Face(Part.makePolygon([V(u0,0,z0),V(u1,0,z0),V(u1,0,z1),V(u0,0,z1),V(u0,0,z0)])); return op(f,n,V(*o))
TOR=fuse([box(-B,B,-B,B,-10,20000)]+[box(a,b,c,d,-10,20000) for a,b,c,d in kern]+[op(armvak(s,2180,-10,20000),n) for n in ZIJ.values() for s in(1,-1)]+[box(TT[0]-TT[2],TT[0]+TT[2],TT[1]-TT[2],TT[1],-10,20000)])

# ---------------------------------------------------------------- schip
G=KG+'1 Schip'; TR=5650; ZD=13050; X0=950      # traveemaat, goot, eerste steunbeer [L]
w,wo,zt,h,zb=1500,1850,12050,2300,4700         # vensters [P]
def travee(b): return box(-b/2,b/2,0,900,0,ZD-250).cut(sleuf(wo,w,zt,h,zb,420,1000))
NAV=[plaats(S_,X0+TR*(i+.5),YZ) for i in range(5)]+[plaats(N_,X0+TR*(i+.5),YN) for i in range(5)]
WB=X0-XW; NAW=[plaats(S_,(X0+XW)/2,YZ),plaats(N_,(X0+XW)/2,YN)]
for nm,b,m in(('travee',TR,NAV),('westelijke travee',WB,NAW)):
    s=travee(b); reeks('Schip - muur '+nm,s,m,G+'/Muren','voeg')
    stenen_k('Schip - '+nm,buiten(s,lambda f,c,n:abs(abs(c.x)-b/2)>5 and c.y<500),G+'/Muren',m)
    reeks('Schip - waterlijst '+nm,water(-b/2+90,b/2-90,0,30,4250).fuse(water(-b/2+90,b/2-90,-60,30,1500,70)),m,G+'/Lijstwerk','lijst')
AV=NAV+NAW; g,l=ruit(w,zt,h,zb,560); GVK=G+'/Vensters'
reeks('Schip - venster tracering',tracering(w,zt,h,zb,4,95,150,430),AV,GVK,'lijst'); reeks('Schip - venster glas',g,AV,GVK,'glas'); reeks('Schip - venster lood',l,AV,GVK,'ijzer')
trap=[(0,4250,1150),(4250,8600,1050),(8600,12100,720)]; s=steunbeer(750,trap,12100,520)
BM=[plaats(S_,X0+TR*i,YZ) for i in range(1,5)]+[plaats(N_,X0+TR*i,YN) for i in range(5)]+[plaats(S_,XW+380,YZ),plaats(N_,XW+380,YN)]
reeks('Schip - steunbeer',s,BM,G+'/Steunberen','voeg'); reeks('Schip - steunbeer lijsten',beerlijst(750,trap),BM,G+'/Steunberen','lijst'); stenen_k('Schip - steunbeer',buiten(s,lambda f,c,n:c.y<35),G+'/Steunberen',BM)
ws=[box(XW,XW+900,YZ+900,-C,0,ZD-250),box(XW,XW+900,C,YN-900,0,ZD-250)]; zet('Schip - westmuren',comp(ws).cut(TOR),G+'/Muren','voeg')
stenen_k('Schip - westmuren',[rechthoek(W_,(XW,0,0),C+1700,-YZ,0,ZD-250),rechthoek(W_,(XW,0,0),-YN,-C-1700,0,ZD-250)],G+'/Muren')
XO=TX-TB                                        # westmuur dwarsschip
gt=box(XW-230,XO,YZ-230,YN+230,ZD-250,ZD).cut(box(XW+300,XO+10,YZ+300,YN-300,ZD-300,ZD+10)).cut(TOR); zet('Schip - gootlijst (wit)',gt,G+'/Dak','wit')
q=lambda x0,y0,y1,z:Part.makePolygon([V(x0,y0,z),V(XO,y0,z),V(XO,y1,z),V(x0,y1,z),V(x0,y0,z)])
ZP=16500; sd=Part.makeLoft([q(XW-200,YZ-200,YN+200,ZD),q(-2400,-13700,13700,ZP)],True,True).cut(TOR); zet('Schip - schilddak',sd,G+'/Dak','leidonker')
schuin=lambda s:[f for f in s.Faces if f.Surface.TypeId=='Part::GeomPlane' and .1<f.normalAt(0,0).z<.985]
stenen_k('Schip - schilddak',schuin(sd),G+'/Dak',soort='lei')
zet('Schip - plat dak (grind)',box(-2400,XO,-13700,13700,ZP,ZP+50).cut(TOR),G+'/Dak','grind')
zet('Schip - dakrand (lood)',box(-2520,XO,-13820,13820,ZP-60,ZP+90).cut(box(-2280,XO+10,-13580,13580,ZP-70,ZP+100)).cut(TOR),G+'/Dak','lood')
# traptorentje zuidzijde [L][P]
GT=G+'/Traptorentje'; a=950; b=a*.4142; tz=V(X0,YZ+130,0)
s=octp(a,b,0,15700).cut(comp([box(-60,60,-a-20,-a+300,z,z+700) for z in(3000,6500,9800)]+[box(-250,250,-a-20,-a+300,14500,15350),box(a-300,a+20,-220,220,14500,15350)])); s.translate(tz)
zet('Traptorentje - romp',s,GT,'voeg'); stenen_k('Traptorentje',[f for f in s.Faces if f.CenterOfMass.y<YZ+20 or f.CenterOfMass.z>12000 if abs(f.normalAt(0,0).z)<.1 and f.Area>3e5],GT)
s=octp(a+110,b+45,15700,15850).fuse(octp(a+110,b+45,15850,17000,60,25)); s.translate(tz); zet('Traptorentje - loden kap',s,GT,'lood')
s=comp([octp(a+80,b+33,z-60,z+60) for z in(4250,8600,12700)]); s.translate(tz); zet('Traptorentje - lijsten',s,GT,'lijst')
log('schip')

# ---------------------------------------------------------------- dwarsschip
G=KG+'2 Dwarsschip'; ZE,ZR=16600,25100          # goot en nok [L]
KOP=[plaats(S_,TX,TZ),plaats(N_,TX,TN)]          # zuid- en noordgevel gelijk [P]
w,wo,zt,h,zb=2100,2450,20200,3300,8950; ZV=750   # groot venster; dorpel portaal
gv=[(-TB,0),(TB,0),(TB,17150),(TB-650,17350),(330,25650),(330,26500),(-330,26500),(-330,25650),(-TB+650,17350),(-TB,17150)]
s=Part.Face(Part.makePolygon([V(x,0,z) for x,z in gv+gv[:1]])).extrude(V(0,900,0))
s=s.cut([sleuf(wo,w,zt,h,zb,480,1000),sleuf(1500,1080,6750,1750,ZV,520,1000),box(-330,330,-10,1000,21850,22510)])
reeks('Dwarsschip - topgevel',s,KOP,G+'/Topgevels','voeg'); stenen_k('Dwarsschip - topgevel',buiten(s,lambda f,c,n:abs(c.x)<TB-5 and c.y<600),G+'/Topgevels',KOP)
dk=[]                                            # afdekking topgevel
for e in(-1,1):
    a=V(e*(TB-650),0,17350); b=V(e*330,0,25650); t=b-a; n=V(e*t.z*e,0,-t.x*e*e); n=V(e*abs(t.z),0,abs(t.x)); n.normalize()
    dk.append(Part.Face(Part.makePolygon([a+V(0,-70,0),b+V(0,-70,0),b+n*110+V(0,-70,0),a+n*110+V(0,-70,0),a+V(0,-70,0)])).extrude(V(0,1040,0))); dk.append(box(min(e*(TB+60),e*(TB-700)),max(e*(TB+60),e*(TB-700)),-70,970,17250,17400))
dk+=[box(-430,430,-90,990,26500,26620),Part.makeLoft([Part.makePolygon([V(x,y,26620) for x,y in((-430,-90),(430,-90),(430,990),(-430,990),(-430,-90))]),Part.makePolygon([V(x,y,26950) for x,y in((-20,-90),(20,-90),(20,990),(-20,990),(-20,-90))])],True,True)]
dk+=[klijst(wo+30,wo+190,zt+400,h+300,15500,90)]
for z,x1 in((4150,1500),(8550,-1)):
    dk+=[water(a,b,0,30,z) for a,b in([(-TB+100,TB-100)] if x1<0 else [(-TB+100,-x1-240),(x1+240,TB-100)])]
dk+=[water(-TB+100,-1700,-60,30,1500,70),water(1700,TB-100,-60,30,1500,70)]
reeks('Dwarsschip - lijsten topgevel',comp(dk),KOP,G+'/Topgevels','lijst')
g,l=ruit(w,zt,h,zb,620,230,300); GVK=G+'/Vensters'
reeks('Dwarsschip - venster tracering',tracering(w,zt,h,zb,6,110,170,480),KOP,GVK,'lijst'); reeks('Dwarsschip - venster glas',g,KOP,GVK,'glas'); reeks('Dwarsschip - venster lood',l,KOP,GVK,'ijzer')
reeks('Dwarsschip - luikje topgevel',comp([box(-330,330,120,200,21850,22510).cut(box(-250,250,100,210,21930,22430)),box(-250,250,150,170,21930,22430)]),KOP,GVK,'wit')
# portaal [P]
GP=G+'/Portalen'; f=Part.Face(boog(1080,6750,1750,4300))
kl=pr(boog(1080,6750,1750,ZV),620,900).cut(pr(boog(900,3850,420,ZV,rond=True),600,910)); reeks('Portaal - vulling en deurlijst',kl,KOP,GP,'steen1')
q=[f.cut(Part.Face(boog(1010,6640,1680,4370)))]
for u in(-360,360): q.append(Part.Face(Part.makePolygon([V(u-45,0,4300),V(u+45,0,4300),V(u+45,0,5500),V(u-45,0,5500),V(u-45,0,4300)])))
for u in(-720,0,720): q.append(roede(360,5900,480,5000,u,80))
q+=vierpas(0,6180,250,65)+[ring(e*470,5950,190,60) for e in(-1,1)]
q=q[0].fuse(q[1:]).common(f).extrude(V(0,130,0)); q.translate(V(0,500,0))
reeks('Portaal - blinde tracering',q,KOP,GP,'lijst')
bl=klijst(1520,1740,6990,1960,900,130).fuse([klijst(1330,1420,6850,1850,900,-60),box(-1080,1080,420,640,4090,4300)])
reeks('Portaal - boogprofiel en latei',bl,KOP,GP,'lijst')
d=[pr(boog(900,3850,420,ZV,rond=True),760,820),box(-900,900,735,765,3180,3250),box(-14,14,740,765,ZV,3180)]+[box(x-10,x+10,748,765,ZV+60,3170) for x in range(-750,800,150) if abs(x)>20]
reeks('Portaal - deuren (blauw)',comp(d),KOP,GP,'deurblauw'); reeks('Portaal - deurringen',comp([Part.makeTorus(70,11,V(e*330,728,1950),V(0,1,0)) for e in(-1,1)]),KOP,GP,'goud')
reeks('Portaal - lantaarn',comp([box(-110,110,-330,-110,2500,2950),Part.makeCone(150,30,170,V(0,-220,2950)),box(-20,20,-230,30,3080,3120)]),[m*schuif(e*2500,0,0) for m in KOP for e in(-1,1)],GP,'ijzer')
# hoeksteunberen
trap=[(0,4150,1650),(4150,8550,1500),(8550,15800,1150)]; s=steunbeer(1050,trap,15800,650)
BD=[m*schuif(e*(TB-520),0,0) for m in KOP for e in(-1,1)]+[plaats(n,TX+n[0]*TB,y) for n in(W_,O_) for y in(TZ+480,TN-480)]+[plaats(O_,TX+TB,-18000)]
reeks('Dwarsschip - steunbeer',s,BD,G+'/Steunberen','voeg'); reeks('Dwarsschip - steunbeer lijsten',beerlijst(1050,trap),BD,G+'/Steunberen','lijst'); stenen_k('Dwarsschip - steunbeer',buiten(s,lambda f,c,n:c.y<35),G+'/Steunberen',BD)
zet('Dwarsschip - langsmuren',comp([box(TX+(-TB if e<0 else TB-900),TX+(-TB+900 if e<0 else TB),TZ+900,TN-900,0,ZE-200) for e in(-1,1)]),G+'/Muren','voeg')
xo=TX+TB; stenen_k('Dwarsschip - langsmuren',[rechthoek(W_,(XO,0,0),-TN,-YN-900,0,ZE-200),rechthoek(W_,(XO,0,0),-YZ+900,-TZ,0,ZE-200)]+[rechthoek(W_,(XO,0,0),a,b,13000,ZE-200) for a,b in((-YN,-13700),(13700,-YZ))]
   +[rechthoek(O_,(xo,0,0),TZ,-13300,0,ZE-200),rechthoek(O_,(xo,0,0),-13300,-9500,12350,ZE-200),rechthoek(O_,(xo,0,0),11300,15000,12350,ZE-200),rechthoek(O_,(xo,0,0),15000,TN,0,ZE-200)],G+'/Muren')
zet('Dwarsschip - gootlijst (wit)',comp([box(TX+e*(TB+90)-200,TX+e*(TB+90)+200,TZ+900,TN-900,ZE-200,ZE) for e in(-1,1)]),G+'/Dak','wit')
# traptoren in de noordwesthoek [L]
a=1050; b=a*.4142; p=V(28300,19650,0); s=octp(a,b,0,19000); s.translate(p); zet('Traptoren noordwest - romp',s,G+'/Traptoren','voeg')
stenen_k('Traptoren noordwest',[f for f in s.Faces if abs(f.normalAt(0,0).z)<.1],G+'/Traptoren')
s=octp(a+130,b+54,19000,19150).fuse(lofts(koepel(a+110,b+45,120,50,19150,20500,6))); s.translate(p); zet('Traptoren noordwest - loden kap',s,G+'/Traptoren','lood')
log('dwarsschip')

# ---------------------------------------------------------------- koor
G=KG+'3 Koor'; ZK_=15350; KH=5600; PX,PH=54700,2600; RX=50100
def spiegel(pts): return [(x,2*KY-y) for x,y in pts][::-1]
aps=[(50300,KY-KH+250),(PX-150,KY-PH),(PX-150,KY+PH),(50300,KY+KH-250),(49300,KY+KH-250),(49300,KY-KH+250)]
s=prisma(aps,12300,ZK_-200); zet('Koorsluiting - bovenmuur (baksteen)',s,G+'/Muren','baksteen'); stenen_k('Koorsluiting',[f for f in s.Faces if f.normalAt(0,0).x>.2],G+'/Muren',soort='bak')
A,R,W1,S1,P1,P2,N1,W2=(XO,KY,ZR),(RX,KY,ZR),(XO,KY-KH,ZK_),(50300,KY-KH,ZK_),(PX,KY-PH-60,ZK_),(PX,KY+PH+60,ZK_),(50300,KY+KH,ZK_),(XO,KY+KH,ZK_)
kd=veelvlak([(A,R,S1,W1),(R,S1,P1),(R,P1,P2),(R,P2,N1),(R,A,W2,N1),(A,W1,W2),(W1,S1,P1,P2,N1,W2)])
e=TB+230; td=profiel([(-1,0),(1,0),(0,1)],0,1) if False else veelvlak([((TX-e,TZ+850,ZE),(TX,TZ+850,ZR),(TX+e,TZ+850,ZE)),((TX-e,TN-850,ZE),(TX,TN-850,ZR),(TX+e,TN-850,ZE)),((TX-e,TZ+850,ZE),(TX,TZ+850,ZR),(TX,TN-850,ZR),(TX-e,TN-850,ZE)),((TX+e,TZ+850,ZE),(TX,TZ+850,ZR),(TX,TN-850,ZR),(TX+e,TN-850,ZE)),((TX-e,TZ+850,ZE),(TX+e,TZ+850,ZE),(TX+e,TN-850,ZE),(TX-e,TN-850,ZE))])
def lessen(e): # lessenaarsdak boven de kooromgang
    y=lambda d:KY+e*d; return profiel([(y(5000),12350),(y(9200),12350),(y(9200),12500),(y(5500),ZK_+30),(y(5000),ZK_+30)],TX+TB-300,51200)
def schild(x0,x1,xr,y0,y1,r0,r1,z,zr):
    a,b,c,d=(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z); p,q=(xr,r0,zr),(xr,r1,zr); return veelvlak([(a,b,p),(b,c,q,p),(c,d,q),(d,a,p,q),(a,b,c,d)])
ZO=13600; az=schild(49150,OX+450,53800,-25900,-4500,-22600,-8600,ZO,19300); an=schild(49900,OX+800,54100,7300,27700,10700,24900,ZO,19300)
dak=td.fuse([kd,lessen(-1),lessen(1),az,an]); zet('Leien daken dwarsschip, koor en oostbeuk',dak,KG+'5 Daken/Leien','leidonker')
stenen_k('Leien daken',schuin(dak),KG+'5 Daken/Leien',soort='lei'); log('daken: geldig %s'%dak.isValid())
f=Part.Face(Part.makePolygon([V(0,-4850,15900),V(0,4850,15900),V(0,0,24850),V(0,-4850,15900)])); f.translate(V(XO-60,KY,0)); zet('Westtopje boven het schip (baksteen)',f.extrude(V(120,0,0)),KG+'5 Daken/Leien','baksteen')
# nokken en hoekkepers in lood
kp=[((TX,TZ+900,ZR),(TX,TN-900,ZR)),(A,R),(R,S1),(R,P1),(R,P2),(R,N1),((53800,-22600,19300),(53800,-8600,19300)),((54100,10700,19300),(54100,24900,19300))]
for x0,x1,xr,y0,r0 in((49150,OX+450,53800,-25900,-22600),(49150,OX+450,53800,-4500,-8600),(49900,OX+800,54100,27700,24900),(49900,OX+800,54100,7300,10700)): kp+=[((x,y0,ZO),(xr,r0,19300)) for x in(x0,x1)]
zet('Nokken en hoekkepers (lood)',comp([buis(a,b,85) for a,b in kp]),KG+'5 Daken/Leien','lood')
gp=[(49300,KY-KH-150),(50400,KY-KH-150),(PX+180,KY-PH-150),(PX+180,KY+PH+150),(50400,KY+KH+150),(49300,KY+KH+150)]
zet('Koorsluiting - gootlijst (wit)',prisma(gp,ZK_-200,ZK_).cut(prisma([(49000,KY-KH+500),(50100,KY-KH+500),(PX-500,KY-PH+300),(PX-500,KY+PH-300),(50100,KY+KH-500),(49000,KY+KH-500)],ZK_-300,ZK_+10)),G+'/Muren','wit')
ZF=12300; zet('Kooromgang - plat dak (lood)',comp([box(xo,49500,-13300,-7800,ZF-150,ZF),box(xo,50300,9700,15000,ZF-150,ZF),box(50300,OX+900,-4500,7300,ZF-150,ZF)]),G+'/Dak','lood')
# zijkapellen [L][P]
GZ=G+'/Zijkapellen'; w,wo,zt,h,zb=1150,1450,9700,1750,3400
KAP=[(S_,-13300,[(xo,43300),(43300,47650),(47650,49400)]),(N_,15000,[(xo,42500),(42500,46500),(46500,50200)])]; VK=[]; mu=[]; st=[]; li=[]; bk=[]; tl=[]
for n,y,tv in KAP:
    for i,(a,b) in enumerate(tv):
        L=b-a; u=(a+b)/2; vol=box(-L/2,L/2,0,800,0,12300)
        if L>3400 and not(n==N_ and i==2): vol=vol.cut(sleuf(wo,w,zt,h,zb,380,900)); VK.append(plaats(n,u,y))
        m=plaats(n,u,y); s=_tr(vol,m); mu.append(s); st+=[_tr(f,m) for f in buiten(vol,lambda f,c,n:abs(abs(c.x)-L/2)>5 and c.y<450)]
        li.append(_tr(comp([water(-L/2+90,L/2-90,0,30,2950),box(-L/2,L/2,-110,30,12150,12400)]+[box(-L/2+350,L/2-350,-60,30,10550,10640)]),m)); nn=int(L//620)
        tl.append(_tr(comp([box(-L/2+(j+.5)*L/nn-190,-L/2+(j+.5)*L/nn+190,-12,20,10800,11700) for j in range(nn)]),m))
        if i: bk.append(plaats(n,a,y))
zet('Zijkapellen - muren',comp(mu),GZ,'voeg'); stenen_k('Zijkapellen',st,GZ); zet('Zijkapellen - lijsten',comp(li),GZ,'lijst'); zet('Zijkapellen - fries',comp(tl),GZ,'donker')
g,l=ruit(w,zt,h,zb,500); reeks('Zijkapellen - venster tracering',tracering(w,zt,h,zb,3,90,150,380),VK,GZ,'lijst'); reeks('Zijkapellen - venster glas',g,VK,GZ,'glas'); reeks('Zijkapellen - venster lood',l,VK,GZ,'ijzer')
trap=[(0,2950,1150),(2950,7600,1050),(7600,12700,750)]; s=steunbeer(750,trap,12700,600).fuse(profiel([(0,12300),(0,13300),(700,13250),(4000,12500),(4000,12300)],-300,300))
reeks('Zijkapellen - steunbeer met muurstomp op het dak',s,bk,GZ,'voeg'); reeks('Zijkapellen - steunbeer lijsten',beerlijst(750,trap),bk,GZ,'lijst'); stenen_k('Zijkapellen - steunbeer',buiten(s,lambda f,c,n:c.y<35),GZ,bk)
# sacristie noordzijde [L], vensters [A]
GS=G+'/Sacristie'; x0,x1,y0,y1=41600,49950,15000,21000
s=box(x0,x1,y0,y1,0,6400).cut(box(x0+500,x1-500,y0-1,y1-500,-1,6200)); SV=[plaats(N_,x,y1) for x in(43300,45700,48100)]
s=s.cut([_tr(pr(boog(450,4600,600,2300),-20,600),m) for m in SV]); zet('Sacristie - muren (baksteen)',s,GS,'baksteen'); stenen_k('Sacristie',[f for f in s.Faces if f.CenterOfMass.y>y1-5 or f.CenterOfMass.x<x0+5],GS,soort='bak')
sd=veelvlak([((x0-150,y0,6450),(x0-150,y1+150,6450),(x0+2300,18000,9000)),((x0-150,y1+150,6450),(x1,y1+150,6450),(x1,18000,9000),(x0+2300,18000,9000)),((x0-150,y0,6450),(x1,y0,6450),(x1,18000,9000),(x0+2300,18000,9000)),((x1,y0,6450),(x1,y1+150,6450),(x1,18000,9000)),((x0-150,y0,6450),(x1,y0,6450),(x1,y1+150,6450),(x0-150,y1+150,6450))])
zet('Sacristie - dak',sd,GS,'leidonker'); stenen_k('Sacristie - dak',schuin(sd),GS,soort='lei')
g,l=ruit(450,4600,600,2300,250,220,280); reeks('Sacristie - raam',comp([g]),SV,GS,'glas'); reeks('Sacristie - raam kozijn',tracering(450,4600,600,2300,2,70,90,190),SV,GS,'wit')
log('koor')

# ---------------------------------------------------------------- westelijke zijbeuk van het tweede dwarsschip ('Nieuwe Werck')
G=KG+'4 Zijbeuk Nieuwe Werck'; TE=6450
bay=[(-22000+i*TE+300) for i in range(3)]+[(11250+i*6150) for i in range(3)]     # hart traveeen [L]
OB6=[plaats(O_,OX+(0 if i<3 else 550),y) for i,y in enumerate(bay)]; b=TE/2; GM=G+'/Oostwand'
muur=box(-b,b,0,900,0,13250); vr=pr(boog(1200,10250,1750,2900),-20,1000)
D5=[m for i,m in enumerate(OB6) if i!=2]; D1=OB6[2:3]                     # derde travee heeft een venster [P]
reeks('Oostwand - dichtgezette travee (baksteen)',muur,D5,GM,'baksteen'); s=muur.cut(vr); zet('Oostwand - travee met venster (baksteen)',_tr(s,D1[0]),GM,'baksteen')
bin=Part.Face(boog(2300,12050,2950,600)); stenen_k('Oostwand - dichtzetting',[f for f in [_vlak for _vlak in [bin]]] if bin.normalAt(0,0).y<0 else [bin.reversed()],GM,D5,'bak')
q=bin.cut(Part.Face(boog(1200,10250,1750,2900))).Faces; stenen_k('Oostwand - vensterveld',[_tr(f if f.normalAt(0,0).y<0 else f.reversed(),D1[0]) for f in q],GM,soort='bak')
g,l=ruit(1200,10250,1750,2900,430,210,300); rm=[tracering(1200,10250,1750,2900,4,75,120,320)]
v=[]; fc=Part.Face(boog(1200,10250,1750,8300))                            # visblaasachtige kop
for u,z,r in((-600,8650,260),(0,8650,260),(600,8650,260),(-330,9150,260),(330,9150,260),(0,9620,240)): v+=vierpas(u,z,r,55)
v=v[0].fuse(v[1:]).common(fc).extrude(V(0,120,0)); v.translate(V(0,320,0))
zet('Oostwand - venster tracering',_tr(comp(rm+[v]),D1[0]),GM,'lijst'); zet('Oostwand - venster glas',_tr(g,D1[0]),GM,'glas'); zet('Oostwand - venster lood',_tr(l,D1[0]),GM,'ijzer')
# geprofileerde schildboog, zwikken en fries met blinde tracering [P]
bg=klijst(2560,2780,12330,3150,600,330).fuse(klijst(2300,2560,12080,2980,600,170)); reeks('Oostwand - geprofileerde boog',bg,OB6,GM,'lijst')
buit=pr(boog(2700,12450,3250,-50),-600,100)
zw=box(-b,b,-150,0,8800,13250).cut(buit); reeks('Oostwand - zwikken (baksteen)',zw,OB6,GM,'baksteen'); stenen_k('Oostwand - zwikken',[f for f in zw.Faces if f.normalAt(0,0).y<-.9],GM,OB6,'bak')
nf=9; dx=2*b/nf; fr=[]
for i in range(nf+1): fr.append(box(-b+i*dx-45,-b+i*dx+45,-290,-150,9600,13050))
for i in range(nf): 
    u=-b+(i+.5)*dx; t=box(u-dx/2,u+dx/2,-250,-150,12560,13050).cut(pr(boog(dx/2-45,12930,dx/2-45,12400,0,u,True),-300,-100)); fr.append(t)
fr.append(box(-b,b,-300,-150,13000,13250)); fr=comp([q for q in(x.cut(buit) for x in fr) if q.Volume>1e4]); reeks('Oostwand - fries',fr,OB6,GM,'lijst')
# bundelpijlers
PY=[bay[0]-b,bay[0]+b,bay[1]+b,bay[3]+3075,bay[4]+3075,bay[5]+3075]; PM=[plaats(O_,OX+(0 if y<0 else 550),y) for y in PY]
q=[Part.makeCylinder(r,8800 if k else 12300,V(x,y,900)) for k,(x,y,r) in enumerate([(0,-250,300),(-330,-160,130),(330,-160,130),(-560,-90,105),(560,-90,105),(-180,-470,95),(180,-470,95)])]
q+=[box(-420,420,-500,0,9700,13250)]+[Part.makeCone(r*1.25,r*1.9,260,V(x,y,9600)) for x,y,r in((-330,-160,130),(330,-160,130),(-560,-90,105),(560,-90,105),(-180,-470,95),(180,-470,95))]
q+=[box(-720,720,-640,0,0,550),Part.makeLoft([Part.makePolygon([V(e*a,f,zz) for e,f in((-1,-c),(1,-c),(1,0),(-1,0),(-1,-c))]) for a,c,zz in((720,640,550),(600,520,900))],True,True)]
reeks('Oostwand - bundelpijler',comp(q),PM,GM,'lijst')
q=[Part.makeCylinder(620,12600,V(0,-200,500))]+[Part.makeCylinder(170,12800,V(700*math.cos(t),-200-700*math.sin(t),500)) for t in[math.pi*i/8 for i in range(9)]]+[Part.makeCylinder(1000,500,V(0,-200,0)),Part.makeCylinder(900,150,V(0,-200,13100))]
VP=[plaats(O_,OX+100,-5150),plaats(O_,OX+650,7900)]; reeks('Oostwand - vieringpijler',comp(q),VP,GM,'lijst')
# middendeel: lagere muur van de afgebroken koorsluiting [L][P]
G5=G+'/Middendeel'; pt=[(56900,-4700),(57600,-4500),(58950,-3300),(58950,5500),(58100,7000),(56900,7000)]
mm=prisma(pt,0,11500); blinde=op(pr(boog(2350,10300,2800,700),-20,260),O_,V(58950,1100,0)); mm=mm.cut(blinde)
zet('Middendeel - muur (baksteen)',mm,G5,'baksteen'); stenen_k('Middendeel',[f for f in mm.Faces if f.Surface.TypeId=='Part::GeomPlane' and f.normalAt(0,0).x>.3 and abs(f.normalAt(0,0).z)<.1 and f.CenterOfMass.x>57100],G5,soort='bak')
zet('Middendeel - gepleisterd veld',op(pr(boog(2340,10290,2790,700),200,262),O_,V(58950,1100,0)),G5,'pleister'); zet('Middendeel - boogprofiel',op(klijst(2360,2650,10320,2820,700,120),O_,V(58950,1100,0)),G5,'lijst')
bo=[prisma([(x-(0 if x<58000 else 450),y) for x,y in pt] if False else pt,11500,12750).cut(prisma([(56800,-4250),(57450,-4100),(58600,-3050),(58600,5300),(57950,6600),(56800,6600)],11600,12800))]
gt=[box(58500,59100,y,y+420,11900,12500) for y in range(-2700,5000,840)]; zet('Middendeel - opengewerkte borstwering',bo[0].cut(comp(gt)),G5,'baksteen')
zet('Middendeel - afdeklijst',comp([op(water(-3300,5500,0,30,11480,110),O_,V(58950,0,0)),box(58520,59040,-3300,5500,12750,12850)]),G5,'lijst')
SB=[plaats(O_,58950,-2650),plaats(O_,58950,5050)]; s=steunbeer(900,[(0,6000,1250),(6000,10700,1000)],10700,700); reeks('Middendeel - steunbeer (baksteen)',s,SB,G5,'baksteen'); stenen_k('Middendeel - steunbeer',buiten(s,lambda f,c,n:c.y<35 and abs(n.z)<.1),G5,SB,'bak')
# overige muren van de beuk
GR=G+'/Overige muren'; ZM=13250; w,wo,zt,h,zb=1500,1850,11900,2500,4300; KZ=plaats(S_,53400,-25700)
zm=box(-4000,4200,0,900,0,ZM).cut(sleuf(wo,w,zt,h,zb,420,1000)); zs_=_tr(zm,KZ)
rest=[box(49400,50300,-24800,-13300,0,ZM),box(50200,51100,15000,26600,0,ZM),box(50200,58150,26600,27500,0,ZM),box(OX,OX+0+1,-25700,-24800,0,ZM),box(49400,50300,-13300,-5500,12200,ZM),box(50200,51100,8500,15000,12200,ZM)]
zet('Zijbeuk - muren',comp([zs_]+rest),GR,'voeg')
stenen_k('Zijbeuk - muren',[_tr(f,KZ) for f in buiten(zm,lambda f,c,n:-3995<c.x<4195 and c.y<500)]+[rechthoek(W_,(49400,0,0),13300,25700,0,ZM),rechthoek(W_,(49400,0,0),7000,13300,12350,ZM),rechthoek(W_,(50200,0,0),-27500,-21000,0,ZM),rechthoek(W_,(50200,0,0),-21000,-15000,7000,ZM),rechthoek(W_,(50200,0,0),-15000,-9800,12350,ZM),rechthoek(N_,(0,27500,0),-58150,-50200,0,ZM)],GR)
g,l=ruit(w,zt,h,zb,560); zet('Zijbeuk - zuidvenster tracering',_tr(tracering(w,zt,h,zb,4,95,150,430),KZ),GR,'lijst'); zet('Zijbeuk - zuidvenster glas',_tr(g,KZ),GR,'glas'); zet('Zijbeuk - zuidvenster lood',_tr(l,KZ),GR,'ijzer')
trap=[(0,4150,1500),(4150,8550,1350),(8550,12300,1000)]; s=steunbeer(950,trap,12300,700)
BZ=[plaats(S_,49800,-25700),plaats(S_,57150,-25700),plaats(W_,49400,-25100),plaats(O_,OX,-25500),plaats(N_,51250,27500),plaats(N_,57700,27500)]
reeks('Zijbeuk - steunbeer',s,BZ,GR,'voeg'); reeks('Zijbeuk - steunbeer lijsten',beerlijst(950,trap),BZ,GR,'lijst'); stenen_k('Zijbeuk - steunbeer',buiten(s,lambda f,c,n:c.y<35),GR,BZ)
def rand_(x0,x1,y0,y1): return box(x0,x1,y0,y1,ZM,ZO).cut(box(x0+450,x1-450,y0+450,y1-450,ZM-10,ZO+10))
zet('Zijbeuk - kroonlijst (wit)',comp([rand_(49050,OX+550,-26000,-4600),rand_(49800,OX+900,7500,27800)]),G+'/Dak','wit')
# portaaltje noordelijke travee [L][A] en gedenkplaten [P]
s=box(OX+550,60900,16100,18700,0,2900); zet('Portaaltje oostzijde',s.cut(box(60700,60950,16950,17850,0,2150)),GM,'baksteen'); zet('Portaaltje - dak',box(OX+550,61050,15950,18850,2900,3020),GM,'lood'); zet('Portaaltje - deur',box(60760,60800,16950,17850,0,2150),GM,'deurblauw')
m=OB6[1]; zet('Oostwand - gedenkteken',_tr(comp([box(-1500,1500,-400,0,500,1100),box(-1100,1100,-120,0,1100,2300)]),m),GM,'lijst'); zet('Oostwand - gedenkplaat (brons)',_tr(box(-520,520,-170,-110,1250,3100),m),GM,'brons')
log('oostbeuk')

# ---------------------------------------------------------------- dakruiter, dakkapellen, pironnen
G=KG+'5 Daken/Dakruiter'; p=V(TX,600,0); a=620; b=a*.4142; T8=[App.Matrix(math.cos(t),-math.sin(t),0,p.x,math.sin(t),math.cos(t),0,p.y,0,0,1,0,0,0,0,1) for t in[math.pi/4*i for i in range(8)]]
s=octp(a+120,b+50,23600,25500,a+40,b+17).fuse(octp(a+110,b+45,25500,25620)); s.translate(p); zet('Dakruiter - voet (lood)',s,G,'lood')
q=box(-b,b,-a,-a+110,25620,27150).cut(pr(boog(b-65,27000,b-65,25950,0,0,True),-a-20,-a+130)); reeks('Dakruiter - zijde met opening',q,T8,G,'wit')
s=fuse([octp(a+60,b+25,27150,27270),octp(a+150,b+62,27270,27400)]); s.translate(p); zet('Dakruiter - kroonlijst',s,G,'wit')
s=lofts(koepel(a+90,b+37,130,54,27400,28250,7)).fuse(octp(130,54,28250,28500,90,37)); s.translate(p); zet('Dakruiter - koepeltje (lood)',s,G,'lood')
zet('Dakruiter - piron',comp([buis((p.x,p.y,28400),(p.x,p.y,30600),18),Part.makeSphere(110,V(p.x,p.y,28850))]),G,'ijzer')
v=Part.Face(Part.makePolygon([V(a_,0,z) for a_,z in((-450,0),(60,60),(60,-90),(450,0),(300,170),(120,330),(-60,170),(-300,260),(-450,0))])).extrude(V(0,24,0)); 
WV=[schuif(p.x,p.y,30350),schuif(RX,KY,27050)]; reeks('Windvaan (verguld)',v,WV,KG+'5 Daken/Dakruiter','goud'); zet('Koor - piron',comp([buis((RX,KY,ZR-50),(RX,KY,27400),20),Part.makeSphere(140,V(RX,KY,25550))]),G,'lood')
G=KG+'5 Daken/Dakkapellen'                       # lokaal: voorkant -y, onderkant kozijn z=0, dakvlak loopt naar achteren op
q=box(-330,330,-60,900,-60,820).fuse([box(-400,400,-130,950,820,890),profiel([(-130,890),(950,890),(950,900),(-130,900)],-400,400)]).cut(box(-230,230,-70,40,60,740)); f=Part.Face(Part.makePolygon([V(-400,-130,890),V(400,-130,890),V(0,-130,1130),V(-400,-130,890)])).extrude(V(0,1080,0))
ps=[]
def kapel(n,x,y,z): ps.append(frame(n,V(x,y,z)))
hw=(ZR-ZE)/(TB+230)
for y in(-17500,-9000,9500,17500):
    for n in(W_,O_): z=19300; kapel(n,TX+n[0]*(ZR-z)/hw,y,z)
hk=(ZR-ZK_)/KH
for n in(S_,N_): z=18800; kapel(n,45000,KY+n[1]*(ZR-z)/hk,z)
for xr,d,yy in((53800,OX+450-53800,(-20500,-10500)),(54100,OX+800-54100,(12800,22800))):
    for y in yy: z=14900; kapel(O_,xr+(19300-z)/(19300-ZO)*d,y,z); kapel(W_,xr-(19300-z)/(19300-ZO)*(xr-(49150 if y<0 else 49900)),y,z)
reeks('Dakkapelletje',q.fuse(f),ps,G,'wit'); reeks('Dakkapelletje - ruit',box(-230,230,10,30,60,740),ps,G,'zwart')

# ---------------------------------------------------------------- maaiveld rondom (markt = 0) [L]
G='8 Omgeving'
zet('Maaiveld - kerktuin zuid (gras)',box(XW,28000,-31000,YZ+500,-300,1200),G,'gras'); zet('Maaiveld - voorplein zuidportaal',box(28000,49000,-31000,TZ+500,-300,ZV),G,'bestrating')
zet('Maaiveld - binnentuin',box(39300,49400,-23000,-12900,-300,1300),G,'gras'); zet('Maaiveld - Paradetuin oost',box(OX-400,70000,-31000,29000,-300,400),G,'gras')
zet('Maaiveld - pad noordportaal',box(28000,41000,TN-500,31000,-300,ZV),G,'bestrating')
log('kerk klaar')
