"""Peperbus (toren Sint-Gertrudiskerk, Bergen op Zoom) - parametrisch FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh   Eenheden mm. x = oost, y = noord, z = omhoog; oorsprong = torenas op maaiveld.
Maten: [T] tekening D. van Stolk 1750 (Rijnlandse voet 314 mm), [F] teruggerekend uit marktfoto, [A] aangenomen.
"""
import FreeCAD as App, Part, Mesh          # eerst: FreeCAD ruimt namen in __main__ op
import sys, os, math, random, json, time
import numpy as np, shapely, shapely.geometry
from shapely.geometry import Polygon, box as sbox
V=App.Vector; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOET=314.0; T0=time.time()
def log(s): print('%6.1fs %s'%(time.time()-T0,s),flush=True)

# ---------------------------------------------------------------- hoofdmaten
B    = 5350          # halve breedte romp: 22 1/4 + 2 x 5 3/4 voet = 10,6 m [T]
C    = 5800          # halve breedte hoekkern tussen de steunberen [F]
ARM  = 1300          # breedte steunbeer [F]
MUUR = 1805          # muurdikte 5 voet 9 duim [T]
Z_PLINT, Z_L1, Z_L2, Z_L3, Z_L4, Z_L5, Z_ROMP = 1100, 10600, 16100, 21300, 25900, 31300, 35550   # waterlijsten [F]
UIT  = [(0,Z_L1,2050),(Z_L1,Z_L2,2000),(Z_L2,Z_L3,1780),(Z_L3,Z_L4,1700),(Z_L4,Z_L5,1600)]       # sprong steunbeer per geleding [F]
HU   = 2170          # hart gekoppelde vensters uit de as [F]
OCT, OCS = 26.5*VOET/2, 7.5*VOET           # achtkant: 26 1/2 voet breed, zijde 15 voet [T]
LAN, LAS = 10.5*VOET/2, 3*VOET             # lantaarn: 10 1/2 voet breed, zijde 6 voet [T]
Z_BAL, Z_KROON, Z_KOEPEL = 38800, 45700, 46400          # [F]
Z_LAN, Z_LKROON, Z_LKOEPEL, Z_UI = 49250, 53100, 53750, 55500   # [F]
Z_TOP = 62100        # bovenkant haan, gepubliceerde hoogte
TT   = (3350,-5300,1600)                   # traptoren: hart x,y en halve breedte [F]
Z_TT = 38100

# ---------------------------------------------------------------- hulpjes
OB={}                                       # naam -> (shape of None bij mesh, groep 'hoofdgroep/subgroep', kleurnaam)
IN={}                                       # naam -> (plaatsingsmatrices, schalen of None): onderdeel 1x getekend, vaak geplaatst
def zet(naam,shape,groep,kleur): OB[naam]=(shape,groep,kleur); log(naam)
def reeks(naam,shape,mats,groep,kleur,schaal=None):
    """onderdeel een keer tekenen (lokaal, zuidkant = voorkant) en via een App::Link-reeks plaatsen"""
    IN[naam]=(list(mats),schaal); zet(naam,shape,groep,kleur)
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def fuse(l): return l[0] if len(l)==1 else l[0].fuse(l[1:])
def comp(l): return Part.makeCompound(l)
def frame(n,o=V(0,0,0)):
    """lokaal: X = rechts gezien van buiten, -Y = naar buiten, Z = omhoog"""
    n=V(*n); n.normalize(); u=V(0,0,1).cross(n); k=n*-1
    return App.Matrix(u.x,k.x,0,o.x, u.y,k.y,0,o.y, u.z,k.z,1,o.z, 0,0,0,1)
def op(s,n,o=V(0,0,0)): return s.transformGeometry(frame(n,o)) if False else _tr(s,frame(n,o))
def _tr(s,m): c=s.copy(); c.transformShape(m); return c
def pl(n,u=0,o=V(0,0,0)):
    """plaatsing op zijde n, u mm naar rechts"""
    U=V(0,0,1).cross(V(*n)); U.normalize(); return frame(n,o+U*u)
def schuif(x,y,z): return App.Matrix(1,0,0,x, 0,1,0,y, 0,0,1,z, 0,0,0,1)
def kwart(k):
    """k x 90 graden om de torenas"""
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][k%4]; return App.Matrix(c,-s,0,0, s,c,0,0, 0,0,1,0, 0,0,0,1)
ZIJ={'W':(-1,0,0),'Z':(0,-1,0),'O':(1,0,0),'N':(0,1,0)}
DIA={'ZW':(-1,-1,0),'ZO':(1,-1,0),'NO':(1,1,0),'NW':(-1,1,0)}
def boog(w,ztop,h,zb,y=0,u=0,rond=False):
    """gesloten draad spitsboog (of rondboog): halve breedte w, booghoogte h"""
    zs=ztop-h; P=lambda a,z:V(u+a,y,z)
    if rond:
        k=math.sin(math.pi/4); e1=Part.Arc(P(w,zs),P(w*k,zs+h*k),P(0,ztop)).toShape() if abs(w-h)<1 else None
        if e1 is None:                       # korfboog als drie punten
            return Part.Wire([Part.makeLine(P(-w,zb),P(w,zb)),Part.makeLine(P(w,zb),P(w,zs)),Part.Arc(P(w,zs),P(0,ztop),P(-w,zs)).toShape(),Part.makeLine(P(-w,zs),P(-w,zb))])
        e2=Part.Arc(P(0,ztop),P(-w*k,zs+h*k),P(-w,zs)).toShape()
    else:
        R=(w*w+h*h)/(2*w); c=w-R; a=math.atan2(h,-c)/2 if c<=0 else math.atan2(h,-c)/2
        m=(c+R*math.cos(a),zs+R*math.sin(a))
        e1=Part.Arc(P(w,zs),P(*m),P(0,ztop)).toShape(); e2=Part.Arc(P(0,ztop),P(-m[0],m[1]),P(-w,zs)).toShape()
    return Part.Wire([Part.makeLine(P(-w,zb),P(w,zb)),Part.makeLine(P(w,zb),P(w,zs)),e1,e2,Part.makeLine(P(-w,zs),P(-w,zb))])
def pr(w,y0,y1):
    """draad (in vlak y=0) als prisma van y0 tot y1"""
    f=Part.Face(w); f.translate(V(0,y0,0)); return f.extrude(V(0,y1-y0,0))
def oct_pts(h,s,z): return [V(x,y,z) for x,y in [(h,-s),(h,s),(s,h),(-s,h),(-h,s),(-h,-s),(-s,-h),(s,-h)]]
def octw(h,s,z): p=oct_pts(h,s,z); return Part.makePolygon(p+[p[0]])
def octp(h,s,z0,z1,h2=None,s2=None):
    if h2 is None: return Part.Face(octw(h,s,z0)).extrude(V(0,0,z1-z0))
    return Part.makeLoft([octw(h,s,z0),octw(h2,s2,z1)],True,True)
def uit(h,s,e): return h+e, s+e*math.tan(math.pi/8)          # achtkant evenwijdig vergroten
def draai(pts,seg=None): 
    p=[V(r,0,z) for r,z in pts]
    if p[0].x>0: p=[V(0,0,p[0].z)]+p
    if p[-1].x>0: p.append(V(0,0,p[-1].z))
    return Part.Face(Part.makePolygon(p+[p[0]])).revolve(V(0,0,0),V(0,0,1),360)
def staaf(a,b,d,e=None):
    """rechthoekige staaf d x e van a naar b"""
    a,b=V(*a),V(*b); t=b-a; L=t.Length; s=box(-d/2,d/2,-(e or d)/2,(e or d)/2,0,L)
    s.Placement=App.Placement(a,App.Rotation(V(0,0,1),t)); return s
def buis(a,b,r): a,b=V(*a),V(*b); return Part.makeCylinder(r,(b-a).Length,a,b-a)

# ---------------------------------------------------------------- 1. romp
log('romp')
def armvak(s,p,z0,z1,e=0): 
    a,b=(C-ARM-e,C+e); return box(a,b,-(B+p+e),-(B-600),z0,z1) if s>0 else box(-b,-a,-(B+p+e),-(B-600),z0,z1)
def lijst(z,rects,octs,e=110):
    """waterlijst: rechte onderkant, schuin afwaterende bovenkant"""
    r=[]
    for (x0,x1,y0,y1) in rects:
        w=lambda d,zz:Part.makePolygon([V(x0-d,y0-d,zz),V(x1+d,y0-d,zz),V(x1+d,y1+d,zz),V(x0-d,y1+d,zz),V(x0-d,y0-d,zz)])
        r+=[box(x0-e,x1+e,y0-e,y1+e,z-90,z+40),Part.makeLoft([w(e,z+40),w(5,z+170)],True,True)]
    for (cx,cy,h) in octs:
        s=h*math.tan(math.pi/8); f=lambda d:uit(h,s,d)
        for q in (octp(*f(e),z-90,z+40),octp(*f(e),z+40,z+170,*f(5))): q.translate(V(cx,cy,0)); r.append(q)
    return r
def armrects(p):
    r=[]
    for a,b in ((C-ARM,C),(-C,ARM-C)):
        r+=[(a,b,-(B+p),-(B-600)),(a,b,B-600,B+p),(-(B+p),-(B-600),a,b),(B-600,B+p,a,b)]
    return r
kern=[(x0,x1,y0,y1) for x0,x1 in((-C,-C+1500),(C-1500,C)) for y0,y1 in((-C,-C+1500),(C-1500,C))]
delen=[box(-B,B,-B,B,0,Z_ROMP-200)]
delen+=[box(x0,x1,y0,y1,0,Z_L5) for x0,x1,y0,y1 in kern]
for x,y in((1,1),(1,-1),(-1,1),(-1,-1)):      # afgeschuinde kap op hoekkern
    q=lambda a,z:Part.makePolygon([V(x*(C-1500),y*(C-1500),z),V(x*a,y*(C-1500),z),V(x*a,y*a,z),V(x*(C-1500),y*a,z),V(x*(C-1500),y*(C-1500),z)])
    delen.append(Part.makeLoft([q(C,Z_L5),q(B,Z_L5+1500)],True,True))
for n in ZIJ.values():
    for s in(1,-1):
        for z0,z1,p in UIT: delen.append(op(armvak(s,p,z0,z1),n))
        delen.append(op(armvak(s,UIT[0][2]+130,0,Z_PLINT),n))
        p=UIT[-1][2]; a=C-ARM if s>0 else -C                       # schuine afdekking (ezelsrug) tegen de romp
        w=Part.makePolygon([V(a,-(B+p),Z_L5),V(a,-B+60,Z_L5+3000),V(a,-B+600,Z_L5+3000),V(a,-B+600,Z_L5),V(a,-(B+p),Z_L5)])
        delen.append(op(Part.Face(w).extrude(V(ARM,0,0)),n))
romp=fuse(delen)
snij=[box(-3490,3490,-3490,3490,24200,35000)]
hol=[]; plus=[]
def venster(n,zt,zsill,zl,wi,zi,hi,diep):
    """gekoppeld spitsboogvenster: omlijsting, schuin neggewerk, opening en afzaat"""
    r=[]
    for u in(-HU,HU):
        a=pr(boog(1950,zt,2500,zl-200),-B-50,-B+300)
        b=Part.makeLoft([boog(1650,zt-350,2150,zl-200,-B+299),boog(wi+90,zi+90,hi+80,zl-200,-B+1050)],True,True)
        c=pr(boog(wi,zi,hi,zsill),-B+1000,-B+diep)
        w=Part.makePolygon([V(-3000,-B-60,zl+60),V(-3000,-B+1055,zsill),V(-3000,-B+1055,zl-900),V(-3000,-B-60,zl-900),V(-3000,-B-60,zl+60)])
        s=a.fuse([b]).cut(Part.Face(w).extrude(V(6000,0,0))); s=s.fuse(c); s.translate(V(u,0,0)); r.append(op(s,n))
    return r
def hoofdlijst(w0,w1,zt,h,zb,uitst,u=0):
    d=w1-w0; o=pr(boog(w1,zt+d,h+d*.6,zb),-B-uitst,-B+80); i=pr(boog(w0,zt,h,zb-50),-B-uitst-10,-B+90)
    s=o.cut(i); s.translate(V(u,0,0)); return s
for k,n in ZIJ.items():
    snij+=venster(n,33550,26700,Z_L4,870,32000,1400,1900)
    if k!='O':
        snij+=venster(n,23750,17500,Z_L2,800,22600,1300,1250)
# westvenster met gebogen onderkant
def oogvorm(w,zt,zb,z1,y):
    h=zt-z1; R=(w*w+h*h)/(2*w); c=w-R; a=math.atan2(h,-c)/2; m=(c+R*math.cos(a),z1+R*math.sin(a)); P=lambda a,z:V(a,y,z)
    return Part.Wire([Part.Arc(P(-w,z1),P(0,zb),P(w,z1)).toShape(),Part.Arc(P(w,z1),P(*m),P(0,zt)).toShape(),Part.Arc(P(0,zt),P(-m[0],m[1]),P(-w,z1)).toShape()])
W=ZIJ['W']
snij+=[op(s,W) for s in(Part.makeLoft([oogvorm(2130,14600,11020,11900,-B-5),oogvorm(1850,14250,11200,11950,-B+650)],True,True),pr(oogvorm(1800,14200,11230,11950,0),-B+600,-B+1000))]
plus.append(op(pr(oogvorm(2380,14880,10800,11850,0),-B-90,-B+60).cut(pr(oogvorm(2150,14620,11000,11900,0),-B-100,-B+70)),W))
# westportaal: vijf teruglopende orden
for i in range(6):
    w=2050-i*150; snij.append(op(pr(boog(w,9750-i*150,2900-i*110,-10),-B-20,-B+230*(i+1)),W))
snij.append(op(pr(boog(1250,8950,2300,-10),-B+1300,-B+1650),W))
plus.append(op(hoofdlijst(2065,2265,9770,2910,5200,130),W))
romp=romp.cut(comp(snij)); log('vensters gesneden')
# waterlijsten (alleen buiten de vensters)
wl=[]
for z,p in((Z_L1,UIT[0][2]),(Z_L2,UIT[1][2]),(Z_L4,UIT[3][2])): wl+=lijst(z,[(-B,B,-B,B)]+kern+armrects(p),[(TT[0],TT[1],TT[2])])
wl+=lijst(Z_PLINT,[(-B-90,B+90,-B-90,B+90)]+armrects(UIT[0][2]+130),[])
wl+=lijst(Z_L3,armrects(UIT[2][2])+kern,[TT]); wl+=lijst(Z_L5,armrects(UIT[4][2])+kern,[TT])
gat=[op(pr(boog(2050,9750,2900,-10),-B-300,-B+1790),W)]+[box(-B+30,B-30,-B+30,B-30,z-300,z+300) for z in(Z_L3,Z_L5)]
gat.append(box(-3600,3600,-3600,3600,0,34000))
# traptoren
s=TT[2]*math.tan(math.pi/8)
tt=octp(TT[2],s,0,Z_TT); tt.translate(V(TT[0],TT[1],0)); ttr=octp(TT[2]+130,s+54,0,Z_PLINT); ttr.translate(V(TT[0],TT[1],0))
lijsten=fuse(wl).cut(comp(gat)); log('lijsten')
romp=romp.fuse([tt,ttr]); spl=[]
for z in(3500,7000,12500,18500,23300,27500,29500,33300,36300):
    for n,dx in((ZIJ['Z'],0),((1,-1,0),0)):
        n=V(*n); n.normalize(); q=box(-55,55,-60,350,z,z+750); spl.append(op(q,tuple(n),V(TT[0],TT[1],0)+n*TT[2]))
romp=romp.cut(comp(spl))
# maaswerkpanelen en beeldnissen op de westelijke steunberen
log('panelen'); pan=[]; ornament=[]
def drielob(w,zt,zb):
    r=w*.55; c=[Part.makeCylinder(r,60,V(dx,0,zz),V(0,-1,0)) for dx,zz in((0,zt-r),(-w*.42,zt-r*2.1),(w*.42,zt-r*2.1))]
    return fuse(c+[box(-w*.9,w*.9,-60,0,zb,zt-r*2.1)])
def paneel(w,zt,zb):
    a=pr(boog(w,zt,w*1.25,zb),-5,55); t=drielob(w*.9,zt-w*.3,zb+80); t.translate(V(0,115,0)); return a.fuse(t)
wapens=[('W',1),('W',-1),('Z',-1),('N',1)]
for k,s in wapens:
    n=ZIJ[k]; N=V(*n); U=V(0,0,1).cross(N); hart=s*(C-ARM/2)
    for i,(z0,z1,p) in enumerate(UIT):
        if i<2: continue
        o=N*(B+p)+U*hart; zb=z0+(3900 if i==2 else 330)
        pan.append(op(paneel(370,z1-260,zb),n,o))
        for m,bui in((s,1),(-s,0)):                       # flanken, twee smalle panelen
            nn=U*m; d0,d1=(C-B,p) if bui else (0,p); br=d1-d0; oo=U*(hart+m*ARM/2)+N*(B+d0+br/2); q=br/4-20
            for e in(-1,1): 
                x=paneel(q-45,z1-260,z0+330); x.translate(V(e*(q+10),0,0)); pan.append(op(x,tuple(nn),oo))
    p=UIT[2][2]; o=N*(B+p)+U*hart
    pan.append(op(pr(boog(300,18700,380,16850),-10,420),n,o))
    # baldakijn, colonnetten en console
    q=[octp(330,137,18550,18900),octp(330,137,18900,19150,260,108)]
    for a in range(8):
        t=math.radians(22.5+45*a); q.append(Part.makeCone(55,8,620,V(330*math.cos(t),330*math.sin(t),18750)))
        t=math.radians(45*a); q.append(Part.makeCone(120,0,430,V(300*math.cos(t),300*math.sin(t),18880)))
    q.append(Part.makeCone(210,35,1000,V(0,0,19100)))
    for j,zz in enumerate((19350,19580,19810)):
        for a in range(4): t=math.radians(90*a); q.append(Part.makeSphere(50,V((190-45*j)*math.cos(t),(190-45*j)*math.sin(t),zz)))
    q+=[Part.makeSphere(75,V(0,0,20110)),Part.makeCone(45,0,170,V(0,0,20150))]
    q=[comp(q)]; q[0].translate(V(0,-40,0))
    for e in(-1,1): q+=[Part.makeCylinder(55,1750,V(e*370,-60,16850)),Part.makeCone(80,55,150,V(e*370,-60,16700)),Part.makeCone(70,0,600,V(e*370,-60,18600))]
    q.append(Part.makeCone(110,300,345,V(0,40,16520)))
    beeldnis=comp(q); ornament.append(frame(n,o))
romp=romp.cut(comp(pan)); romp=romp.removeSplitter() if romp.isValid() else romp
log('romp geldig: %s, volumes %d'%(romp.isValid(),len(romp.Solids)))
zet('Romp - metselwerk Gobertanger steen',romp,'1 Romp/Metselwerk','voeg')
zet('Waterlijsten',lijsten,'1 Romp/Lijstwerk','lijst')
zet('Wenkbrauwlijsten westvenster en portaal',comp(plus),'2 Westgevel/Omlijsting','lijst')
VEN4=[pl(n,u) for n in ZIJ.values() for u in(-HU,HU)]; VEN2=[pl(n,u) for k,n in ZIJ.items() if k!='O' for u in(-HU,HU)]
reeks('Wenkbrauwlijst galmgat',hoofdlijst(1965,2165,33565,2510,30300,110),VEN4,'1 Romp/Lijstwerk','lijst')
reeks('Wenkbrauwlijst tweede geleding',hoofdlijst(1965,2165,23765,2510,20600,110),VEN2,'1 Romp/Lijstwerk','lijst')
reeks('Beeldnis - baldakijn en colonnetten',beeldnis,ornament,'1 Romp/Lijstwerk','lijst')
kruis=fuse([Part.makeSphere(75,V(0,-B-190,10270)),Part.makeCone(190,60,330,V(0,-B-150,9930))]+[Part.makeSphere(85,V(e*160,-B-160,10190)) for e in(-1,1)])
hog=[]                                            # hogels langs de portaalboog
R=(2265**2+3030**2)/(2*2265); 
for i in range(1,9):
    a=math.atan2(3030,R-2265)*i/9
    for e in(-1,1): hog.append(pl(W)*schuif(e*(2265-R+(R+40)*math.cos(a)),-B-90,6870+(R+40)*math.sin(a)))
zet('Westportaal - kruisbloem',op(kruis,W),'2 Westgevel/Westportaal','lijst'); reeks('Westportaal - hogel',Part.makeSphere(95),hog,'2 Westgevel/Westportaal','lijst')
# brede afdeklijst romp, omgang, borstwering
def vierk(h,z0,z1): return box(-h,h,-h,h,z0,z1)
rand=vierk(B+110,Z_ROMP-200,Z_ROMP-60).fuse([Part.makeLoft([octw(B+110,B+109,Z_ROMP-60),octw(B+10,B+9,Z_ROMP)],True,True)]).cut(tt)
zet('Afdeklijst romp',rand,'1 Romp/Lijstwerk','lijst')
PB,PS=4950,2800
bw=octp(PB,PS,Z_ROMP,37200).cut(octp(*uit(PB,PS,-420),Z_ROMP-1,37300)).cut(tt); sl=[]
for n in ZIJ.values():
    for i in range(-3,4): sl.append(op(box(i*780-105,i*780+105,-PB-50,-PB+500,35900,36850),n))
bw=bw.cut(comp(sl)); zet('Borstwering omgang met sleuven',bw,'3 Omgang','voeg')
zet('Dekplaat borstwering',octp(*uit(PB,PS,50),37200,37310).cut(octp(*uit(PB,PS,-470),37190,37320)).cut(tt),'3 Omgang','lijst')
zet('Loden goot omgang',octp(*uit(PB,PS,-420),Z_ROMP,Z_ROMP+60).cut(tt),'3 Omgang','lood')
# traptoren-bekroning
def koepel(h0,s0,h1,s1,z0,z1,n=9):
    return [(h1+(h0-h1)*math.cos(t),s1+(s0-s1)*math.cos(t),z0+(z1-z0)*math.sin(t)) for t in[math.pi/2*i/n for i in range(n+1)]]
def lofts(sec): return Part.makeLoft([octw(*q) for q in sec],True,True)
sh=lambda x:(x.translate(V(TT[0],TT[1],0)),x)[1]
zet('Traptoren - gootlijst',sh(fuse([octp(TT[2]+90,s+37,Z_TT,Z_TT+110),octp(TT[2]+170,s+70,Z_TT+110,Z_TT+210)])),'4 Traptoren','wit')
kt=koepel(1660,1660*.4142,200,83,Z_TT+210,39500); 
zet('Traptoren - koperen koepel',sh(lofts(kt)),'4 Traptoren','koper')
def hoekkepers(sec,r): 
    """de twee kepers van een kwart; komt vier keer voor"""
    q=[]
    for a,b in zip(sec,sec[1:]):
        for p1,p2 in zip(oct_pts(*a)[:2],oct_pts(*b)[:2]): q+=[buis(p1,p2,r),Part.makeSphere(r,p2)]
    return comp(q)
KW=[kwart(k) for k in range(4)]; reeks('Traptoren - naad koepel (kwart)',hoekkepers(kt[:-1],22),[schuif(TT[0],TT[1],0)*m for m in KW],'4 Traptoren','koper')
zet('Traptoren - piron',sh(draai([(210,39480),(130,39650),(60,39900),(35,40300),(30,40500),(95,40590),(95,40680),(30,40760),(8,41000)])),'4 Traptoren','koper')

# ---------------------------------------------------------------- vensterinvulling
log('invulling'); q=[]
for i in range(6):                                 # galmborden: ca. 45 graden, steken buiten de negge uit
    w=760 if i==5 else 850; x=box(-w,w,-25,25,0,900); x.rotate(V(0,0,0),V(1,0,0),-55); x.translate(V(0,-B+800,26950+i*820)); q.append(x)
reeks('Galmborden (rood, per galmgat)',comp(q),VEN4,'1 Romp/Galmgaten','rood')
reeks('Klokkenstoel achter galmborden',comp([box(e*760-45,e*760+45,-B+1560,-B+1660,26700,31000 if e else 31900) for e in(-1,0,1)]),VEN4,'1 Romp/Galmgaten','hout')
GV='1 Romp/Vensters tweede geleding'
reeks('Dichtzetting baksteen',pr(boog(799,22599,1300,17400),-B+1060,-B+1300),VEN2,GV,'baksteen')
f=Part.Face(boog(799,22599,1300,17500)); g=[Part.Face(boog(300,21500,420,17500,0,e*375)) for e in(-1,1)]
for a in range(4): t=math.pi/2*a; g.append(Part.Face(Part.Wire(Part.makeCircle(115,V(130*math.cos(t),0,21920+130*math.sin(t)),V(0,1,0)))))
q=f.cut(g[0].fuse(g[1:])).extrude(V(0,130,0)); q.translate(V(0,-B+930,0))
reeks('Maaswerk tweede geleding',q,[pl(ZIJ[k],u) for k in'WN' for u in(-HU,HU)],GV,'lijst')
zz=17620; RA=[pl(ZIJ[k],u-(120 if k in'WN' else 0)) for k in'WZN' for u in(-HU,HU)]
q=box(-420,420,-B+985,-B+1070,zz,zz+1260).cut(box(-320,320,-B+900,-B+1100,zz+100,zz+1160))
reeks('Raampje tweede geleding - kozijn',comp([q,box(-25,25,-B+1000,-B+1060,zz+100,zz+1160)]),RA,GV,'wit')
reeks('Raampje tweede geleding - glas',box(-320,320,-B+1030,-B+1050,zz+100,zz+1160),RA,GV,'glas')
def roede(w,zt,h,zb,u,d):      # spitsboogroede met breedte d (2D)
    return Part.Face(boog(w+d/2,zt+d*.7,h+d*.3,zb,0,u)).cut(Part.Face(boog(w-d/2,zt-d*.7,h-d*.3,zb-50,0,u)))
def ring(x,z,r,d): return Part.Face(Part.Wire(Part.makeCircle(r+d/2,V(x,0,z),V(0,1,0)))).cut(Part.Face(Part.Wire(Part.makeCircle(r-d/2,V(x,0,z),V(0,1,0)))))
def vierpas(x,z,r,d):           # ring met vier neuzen
    n=[Part.Face(Part.makePolygon([V(x+r*math.cos(t+e),0,z+r*math.sin(t+e)) for e in(-.22,.22)]+[V(x+r*.45*math.cos(t),0,z+r*.45*math.sin(t)),V(x+r*math.cos(t-.22),0,z+r*math.sin(t-.22))])) for t in[math.pi/2*k+math.pi/4 for k in range(4)]]
    return [ring(x,z,r,d)]+n
def neuzen(w,zt,h,u):           # driepasneuzen in een licht
    zs=zt-h; return [Part.Face(Part.makePolygon([V(u+e*w,0,zs-60),V(u+e*w*.93,0,zs+190),V(u+e*w*.42,0,zs+70),V(u+e*w,0,zs-60)])) for e in(-1,1)]
f=Part.Face(oogvorm(1799,14199,11231,11950,0)); g=[f.cut(Part.Face(oogvorm(1700,14040,11330,11980,0)))]
for u in(-1290,-430,430,1290): g+=[roede(430,12950,560,10900,u,80)]+neuzen(390,12900,530,u)
for u in(-860,860): g.append(roede(860,13700,1250,12300,u,90)); g+=vierpas(u,13240,190,60)
g+=vierpas(0,13680,230,70)
q=g[0].fuse(g[1:]).common(f).extrude(V(0,160,0)); q.translate(V(0,-B+700,0))
zet('Westvenster - maaswerk',op(q,W),'2 Westgevel/Westvenster','lijst')
zet('Westvenster - glas',op(pr(oogvorm(1799,14199,11231,11950,0),-B+770,-B+785),W),'2 Westgevel/Westvenster','glas')
lr=[box(-1790,1790,-B+755,-B+772,z,z+14) for z in range(11300,14100,260)]+[box(x,x+10,-B+758,-B+770,11240,14150) for x in range(-1750,1760,145)]
zet('Westvenster - lood en brugstaven',op(comp(lr).common(pr(oogvorm(1799,14199,11231,11950,0),-B+700,-B+800)),W),'2 Westgevel/Westvenster','ijzer')
# deuren
d=[]
for e in(0,):                                      # een deurblad, hart op x=0
    d.append(box(-612,612,-B+1500,-B+1590,60,4850))
    for z0,z1 in((250,1500),(1650,2900)): d.append(box(e*620-420,e*620+420,-B+1470,-B+1500,z0,z1).cut(box(e*620-340,e*620+340,-B+1460,-B+1510,z0+80,z1-80)))
    d.append(Part.makeCylinder(330,45,V(e*620,-B+1500,3850),V(0,-1,0)).cut(Part.makeCylinder(250,60,V(e*620,-B+1505,3850),V(0,-1,0))))
    d+= [buis((e*620-240,-B+1480,3850),(e*620+240,-B+1480,3850),25),buis((e*620,-B+1480,3610),(e*620,-B+1480,4090),25)]
reeks('Westportaal - deurblad',comp(d),[pl(W,u) for u in(-620,620)],'2 Westgevel/Westportaal','deur')
reeks('Westportaal - deurknop',Part.makeSphere(45),[pl(W)*schuif(x,-B+1450,1550) for x in(-110,110)],'2 Westgevel/Westportaal','deur')
lat=[box(-1250,1250,-B+1380,-B+1640,4850,5200)]+[box(-1200+i*220,-1080+i*220,-B+1340,-B+1390,4930,5120) for i in range(11)]+[box(-1260,1260,-B+1330,-B+1400,5200,5290)]
f=Part.Face(boog(1249,8949,2300,5290)); g=[f.cut(Part.Face(boog(1170,8800,2170,5370)))]
for u in(-900,-300,300,900): g+=[roede(300,7250,420,5200,u,70)]+neuzen(270,7210,400,u)
for u in(-600,600): g.append(roede(600,7900,1000,6700,u,75)); g+=vierpas(u,7480,130,50)
g+=vierpas(0,8130,240,65)
q=g[0].fuse(g[1:]).common(f).extrude(V(0,120,0)); q.translate(V(0,-B+1480,0))
zet('Westportaal - latei en maaswerk',op(comp(lat+[q]),W),'2 Westgevel/Westportaal','lijst')
zet('Westportaal - bovenlicht',op(pr(boog(1249,8949,2300,5290),-B+1550,-B+1565),W),'2 Westgevel/Westportaal','glas')
cl=[]
for i in range(5):
    w=2050-i*150-75; y=-B+230*(i+1)-60
    cl+=[pl(W)*schuif(e*w,y,0) for e in(-1,1)]
reeks('Westportaal - colonnet',comp([Part.makeCylinder(52,5700,V(0,0,1150)),Part.makeCone(60,95,260,V(0,0,6620)),Part.makeCone(110,60,250,V(0,0,900))]),cl,'2 Westgevel/Westportaal','lijst')

# ---------------------------------------------------------------- 5. achtkant
log('achtkant')
G='5 Achtkant/Opbouw'; Z4=[pl(n) for n in ZIJ.values()]; D4=[pl(n) for n in DIA.values()]
zet('Voet achtkant',octp(*uit(OCT,OCS,260),Z_ROMP+60,Z_BAL-250,*uit(OCT,OCS,90)).fuse(octp(*uit(OCT,OCS,90),Z_BAL-250,Z_BAL)),G,'voet')
def achtkantwand(h,s,z0,z1,dik,wc,wd,ztop,rc,rd,zb):
    q=octp(h,s,z0,z1).cut(octp(*uit(h,s,-dik),z0-1,z1+1)); g=[]
    for n in ZIJ.values(): g.append(op(pr(boog(wc,ztop,rc,zb,0,0,True),-h-300,-h+dik+200),n))
    dd=(h+s)/math.sqrt(2)
    for n in DIA.values(): g.append(op(pr(boog(wd,ztop,rd,zb,0,0,True),-dd-200,-dd+dik+200),n))
    return q.cut(comp(g)),dd
wand,DD=achtkantwand(OCT,OCS,Z_BAL,Z_KROON,370,1380,850,45350,1380,850,Z_BAL)
zet('Achtkant - stijlen en bogen (lood)',wand,G,'lood')
reeks('Achtkant - pilaster',box(-260,260,-OCT-65,-OCT+10,Z_BAL,Z_KROON),[pl(n,u) for n in ZIJ.values() for u in(-1890,1890)],G,'lood')
q=[box(u-268,u+268,-OCT-75,-OCT-60,Z_BAL+300+j*610,Z_BAL+318+j*610) for u in(-1890,1890) for j in range(11)]
for i in range(1,8):                       # straalsgewijze loodnaden rond de bogen
    t=math.pi*i/8; q.append(staaf((1400*math.cos(t),-OCT-4,43970+1400*math.sin(t)),(.98*1620*math.cos(t),-OCT-4,43970+1690*math.sin(t)),14))
reeks('Achtkant - loodnaden brede zijde',comp(q),Z4,G,'loodnaad')
q=[box(min(e*860,e*1255),max(e*860,e*1255),-DD-10,-DD+2,Z_BAL+300+j*610,Z_BAL+318+j*610) for e in(-1,1) for j in range(11)]
for i in range(1,8): t=math.pi*i/8; q.append(staaf((860*math.cos(t),-DD-3,44500+860*math.sin(t)),(1180*math.cos(t),-DD-3,44500+1150*math.sin(t)),14))
reeks('Achtkant - loodnaden schuine zijde',comp(q),D4,G,'loodnaad')
def kroonlijst(h,s,z0,z1,m):
    H=z1-z0; return fuse([octp(*uit(h,s,70*m),z0,z0+H*.35),octp(*uit(h,s,150*m),z0+H*.35,z0+H*.5),octp(*uit(h,s,150*m),z0+H*.5,z0+H*.75,*uit(h,s,290*m)),octp(*uit(h,s,320*m),z0+H*.75,z1)])
zet('Achtkant - kroonlijst',kroonlijst(OCT,OCS,Z_KROON,Z_KOEPEL,1),G,'wit')
zet('Achtkant - gootrand',octp(*uit(OCT,OCS,345),Z_KOEPEL,Z_KOEPEL+60),G,'lood')
balu=[(62,0),(62,70),(40,90),(34,130),(62,250),(66,320),(40,480),(30,560),(48,590),(48,620),(62,640),(62,700)]
ba=[]; GB='5 Achtkant/Balustraden'
for nm,D,zijden,w,m in(('brede',OCT,ZIJ,1370,8),('schuine',DD,DIA,842,5)):
    q=[box(-w,w,-D+60,-D+260,Z_BAL,Z_BAL+150),box(-w,w,-D+50,-D+270,Z_BAL+850,Z_BAL+1000)]
    q+=[box(e*w-(60 if e>0 else 0),e*w+(60 if e<0 else 0),-D+80,-D+240,Z_BAL+150,Z_BAL+850) for e in(-1,1)]
    reeks('Balustrade - regelwerk %s zijde'%nm,comp(q),[pl(n) for n in zijden.values()],GB,'wit')
    ba+=[pl(n)*schuif(-w+(i+.5)*2*w/m,-D+160,Z_BAL+150) for n in zijden.values() for i in range(m)]
reeks('Baluster',draai(balu),ba,GB,'wit')
GO='5 Achtkant/Openingen'
reeks('Schoren en regel brede zijde',comp([staaf((e*1330,-OCT+190,43050),(e*40,-OCT+190,Z_BAL+1050),190,140) for e in(-1,1)]+[box(-1380,1380,-OCT+100,-OCT+230,41800,41980)]),Z4,GO,'lood')
reeks('Regels en leuning schuine zijde',comp([box(-850,850,-DD+140,-DD+300,42050,42230),box(-850,850,-DD+200,-DD+240,42930,42970),box(-250,-215,-DD+200,-DD+235,42230,42930),box(350,385,-DD+200,-DD+235,42230,42930)]),D4,GO,'lood')
reeks('Boogvulling schuine zijde (hout)',pr(boog(849,45349,850,44480,0,0,True),-DD+240,-DD+290),D4,GO,'donker')
reeks('Boogvulling brede zijde (hout)',pr(boog(1379,45349,1380,43900,0,0,True),-OCT+300,-OCT+340),Z4,GO,'donker')
y=-OCT-165; q=box(-340,340,y-60,y+90,37450,38130).cut(box(-270,270,y-70,y+100,37520,38060))
reeks('Raampje voet - kozijn',comp([q,box(-20,20,y-40,y+40,37520,38060),box(-270,270,y-40,y+40,37770,37810)]),Z4,GO,'wit'); reeks('Raampje voet - glas',box(-270,270,y-20,y,37520,38060),Z4,GO,'glas')
# uurwerkplaten
log('klokken'); ZK=44050; RK=1350; YK=-OCT+20
def cijfer(t):
    """Romeins cijfer als staafjes in vlak (breedte, hoogte)"""
    H=330; L=[]; x=0
    for c in t:
        if c=='I': L.append(((x+30,0),(x+30,H),62)); x+=98
        if c=='V': L+= [((x+20,H),(x+100,0),62),((x+175,H),(x+105,0),34)]; x+=205
        if c=='X': L+= [((x+20,H),(x+175,0),62),((x+175,H),(x+20,0),34)]; x+=205
    b=x-22; return [((p[0]-b/2,p[1]),(q[0]-b/2,q[1]),d) for p,q,d in L]
GU='5 Achtkant/Uurwerk'
for _ in(0,):
    y=YK-105; q=[]
    for i,t in enumerate('I II III IIII V VI VII VIII IX X XI XII'.split(),1):
        a=math.pi/2-i*math.pi/6; er=(math.cos(a),math.sin(a)); et=(er[1],-er[0])
        F=lambda p:(er[0]*(930+p[1])+et[0]*p[0],y,ZK+er[1]*(930+p[1])+et[1]*p[0])
        for p1,p2,dd in cijfer(t): q.append(staaf(F(p1),F(p2),dd,dd) if False else Part.Face(Part.makePolygon([V(*F(w)) for w in[(p1[0]-dd/2,p1[1]),(p1[0]+dd/2,p1[1]),(p2[0]+dd/2,p2[1]),(p2[0]-dd/2,p2[1]),(p1[0]-dd/2,p1[1])]])).extrude(V(0,25,0)))
    for ang,L,w,yy in((90-305,720,85,-60),(90-60,1130,65,-100)):          # wijzers: 10 over 10
        P=lambda a,b:V(0,0,0)
        h=[box(-160,L*.72,yy-10,yy+10,-w/2,w/2),Part.Face(Part.makePolygon([V(L*.7,yy-10,-w*1.3),V(L,yy-10,0),V(L*.7,yy-10,w*1.3),V(L*.7,yy-10,-w*1.3)])).extrude(V(0,20,0)),
           box(L*.5,L*.5+60,yy-10,yy+10,-w*1.5,w*1.5),Part.makeCylinder(w*1.1,20,V(-170,yy+10,0),V(0,-1,0))]
        h=comp(h); h.rotate(V(0,0,0),V(0,1,0),-ang); h.translate(V(0,y,ZK)); q.append(h)
    q.append(Part.makeCylinder(75,150,V(0,YK-90,ZK),V(0,-1,0)))
reeks('Wijzerplaat',Part.makeCylinder(RK,90,V(0,YK,ZK),V(0,-1,0)),Z4,GU,'zwart'); reeks('Cijfers en wijzers (verguld)',comp(q),Z4,GU,'goud')
# carillon (48 klokken) zichtbaar door de openingen
kl=[(0,1),(.20,1),(.30,.93),(.38,.55),(.47,.15),(.5,0)]; klok=draai([(.0,1.0),(.2,1.0),(.27,.94),(.31,.75),(.35,.45),(.42,.18),(.5,.05),(.5,0)][1:] )
kk=[];ks_=[];st_=[];ss_=[];kb=[]; GC='5 Achtkant/Carillon'
for z,r,m,d0,d1 in((40300,2500,8,1250,900),(42300,2700,14,800,560),(43650,2800,26,520,240)):
    for j in range(m):
        d=d0+(d1-d0)*j/(m-1); a=2*math.pi*(j+.5)/m; x,y=r*math.cos(a),r*math.sin(a); kk.append(schuif(x,y,z)); ks_.append(V(d,d,d)); st_.append(schuif(x,y,z+d)); ss_.append(V(1,1,max(60,1330-d)/1000))
    for n in ZIJ.values(): kb.append(op(box(-r,r,-r-70,-r+70,z+1200,z+1340),n))
for x in(-1,1):
    for y in(-1,1): kb.append(box(x*2000-90,x*2000+90,y*2000-90,y*2000+90,Z_BAL,Z_KROON))
klok.scale(1000)                            # klok met doorsnede 1 m; de reeks schaalt
reeks('Carillon - klok',klok,kk,GC,'brons',[s*.001 for s in ks_]); reeks('Carillon - ophangstang',Part.makeCylinder(20,1000),st_,GC,'hout',ss_); zet('Carillon - stoel',comp(kb),GC,'hout')
zet('Vloer en plafond achtkant',comp([octp(*uit(OCT,OCS,-370),Z_BAL,Z_BAL+40),octp(*uit(OCT,OCS,-370),45500,Z_KROON)]),G,'donker')
# koepel
G='6 Koepel en lantaarn/Koepel'
ks=koepel(OCT+130,OCS+54,LAN+110,LAS+46,Z_KOEPEL+60,Z_LAN,10)
zet('Koepel - dakvlakken',lofts(ks),G,'leidonker'); reeks('Koepel - loden hoekkeper (kwart)',hoekkepers(ks,48),KW,G,'lood')
q=box(-280,280,-60,60,0,520); q.rotate(V(0,0,0),V(1,0,0),-28); q.translate(V(0,-4060,47600)); reeks('Koepel - dakluik',q,Z4,G,'wit')
G='6 Koepel en lantaarn/Lantaarn'
zet('Lantaarn - voet',octp(*uit(LAN,LAS,130),Z_LAN-60,Z_LAN+130,*uit(LAN,LAS,60)).fuse(octp(*uit(LAN,LAS,40),Z_LAN+130,49900)),G,'lood')
wand,D2=achtkantwand(LAN,LAS,49900,Z_LKROON,210,720,330,52850,720,330,49900)
zet('Lantaarn - stijlen en bogen (lood)',wand,G,'lood')
q=[box(e*840-65,e*840+65,-LAN-30,-LAN+5,49900,Z_LKROON) for e in(-1,1)]
for i in range(1,6): t=math.pi*i/6; q.append(staaf((730*math.cos(t),-LAN-3,52130+730*math.sin(t)),(880*math.cos(t),-LAN-3,52130+880*math.sin(t)),10))
reeks('Lantaarn - pilasters en naden (per zijde)',comp(q),Z4,G,'loodnaad')
for nm,w,D,m in(('brede',720,LAN,Z4),('schuine',330,D2,D4)): reeks('Lantaarn - leuning %s zijde'%nm,comp([buis((-w,-D+100,z),(w,-D+100,z),16) for z in(50400,50850)]),m,G,'ijzer')
zet('Lantaarn - plafond',octp(*uit(LAN,LAS,-210),52950,Z_LKROON),G,'wit')
zet('Lantaarn - kroonlijst',kroonlijst(LAN,LAS,Z_LKROON,Z_LKOEPEL,.65),G,'wit')
kl=koepel(LAN+130,LAS+54,330,137,Z_LKOEPEL,Z_UI,8)
zet('Lantaarn - koepeltje (lood)',lofts(kl),G,'lood'); reeks('Lantaarn - naad koepeltje (kwart)',hoekkepers(kl[:-1],26),KW,G,'loodnaad')
G='6 Koepel en lantaarn/Bekroning'
ui=[(300,55450),(210,55560),(215,55640),(330,55760),(440,55930),(475,56100),(455,56270),(370,56440),(250,56590),(160,56760),(120,57000),(95,57350),(70,57900),(60,58300),(85,58330),(85,58400),(50,58430),(38,59000)]
zet('Piron - ui en naald (lood)',lofts([(r,r*.4142,z) for r,z in ui]),G,'lood')
zet('Piron - vergulde bol',Part.makeSphere(200,V(0,0,59130)),G,'goud'); zet('Piron - spil',buis((0,0,59000),(0,0,61100),24),G,'ijzer')
hv=[(-.62,.18),(-.50,.30),(-.42,.52),(-.52,.60),(-.36,.66),(-.40,.80),(-.32,.76),(-.28,.90),(-.20,.80),(-.12,.86),(-.10,.72),(-.04,.56),(.10,.44),(.24,.50),(.28,.74),(.22,.96),(.34,1.0),(.52,.94),(.62,.76),(.58,.56),(.66,.50),(.56,.38),(.48,.24),(.30,.10),(.12,.02),(.08,-.16),(.16,-.22),(-.10,-.22),(-.02,-.16),(-.06,.0),(-.30,.04)]
hs=Part.makePolygon([V(x*950,0,61000+z*1100) for x,z in hv]+[V(hv[0][0]*950,0,61000+hv[0][1]*1100)])
haan=Part.Face(hs).extrude(V(0,70,0)); haan.translate(V(0,-35,0)); q=[haan,buis((-620,0,60650),(420,0,60650),20),Part.makeSphere(70,V(-650,0,60650))]
q=comp(q); q.rotate(V(0,0,0),V(0,0,1),35); zet('Windhaan (verguld)',q,G,'goud')
zet('Vlaggenstok',comp([buis((-OCT-150,0,Z_KOEPEL+250),(-OCT-3000,0,Z_KOEPEL+2700),38),Part.makeSphere(75,V(-OCT-3010,0,Z_KOEPEL+2710)),box(-OCT-250,-OCT+400,-90,90,Z_KOEPEL+60,Z_KOEPEL+330)]),G,'ijzer')
# afgebroken muurstomp en bakstenen dakmoet oostzijde
O=ZIJ['O']
moet=Part.Face(Part.makePolygon([V(-1700,-B-25,20400),V(700,-B-25,20400),V(-500,-B-25,23300),V(-1700,-B-25,20400)])).extrude(V(0,60,0))
moet2=Part.Face(Part.makePolygon([V(2500,-B-25,20400),V(4480,-B-25,20400),V(4480,-B-25,22200),V(3300,-B-25,24000),V(2500,-B-25,24000),V(2500,-B-25,20400)])).extrude(V(0,60,0))
zet('Oostzijde - bakstenen dakmoeten',op(comp([moet,moet2]),O),'1 Romp/Oostzijde','baksteen')
zet('Oostzijde - muurstomp',op(box(-4350,-3900,-B-230,-B+20,33000,35000).fuse(box(-4400,-3850,-B-290,-B+20,35000,35130)),O),'1 Romp/Oostzijde','lijst')

# ---------------------------------------------------------------- stenen als mesh-relief
log('stenen')
rnd=random.Random(1370); lagen=[0]
while lagen[-1]<40000: lagen.append(lagen[-1]+rnd.randint(150,215))
def tegel(face,rij,lengte,voeg,hoogte,uitv,tint):
    """vult een plat vlak met stenen; uitv: lijst van driehoekenlijsten per tint"""
    n=face.normalAt(0,0); u=V(0,0,1).cross(n)
    if u.Length<.05: return
    u.normalize(); v=n.cross(u); o=face.Vertexes[0].Point; o=o-v*((o.z)/v.z) if v.z>.2 else o
    ax=lambda w:[((p-o).dot(u),(p-o).dot(v)) for p in w.discretize(Deflection=12)] if any(e.Curve.TypeId!='Part::GeomLine' for e in w.Edges) else [((q.Point-o).dot(u),(q.Point-o).dot(v)) for q in w.OrderedVertexes]
    buit=face.OuterWire; P=Polygon(ax(buit),[ax(w) for w in face.Wires if not w.isSame(buit)])
    if not P.is_valid: P=P.buffer(0)
    if P.area<5e4: return
    x0,y0,x1,y1=P.bounds; shapely.prepare(P)
    N=np.array(n); Un=np.array(u); Vn=np.array(v); O_=np.array(o)
    for ya,yb in zip(rij,rij[1:]):
        if yb<y0 or ya>y1: continue
        r=random.Random(int(ya)*7+int(n.x*3)+int(n.y*5)); x=x0-r.uniform(0,lengte[1])
        while x<x1:
            L=r.uniform(*lengte); c=sbox(x+voeg/2,ya+voeg/2,x+L-voeg/2,yb-voeg/2); x+=L
            if P.contains(c): ps=[c]
            elif P.intersects(c):
                c=c.intersection(P.buffer(-4) if False else P); ps=[g for g in getattr(c,'geoms',[c]) if g.geom_type=='Polygon' and g.area>1500]
            else: continue
            h=hoogte+r.uniform(-7,7)*(hoogte>12); t=min(len(uitv)-1,int(r.triangular(0,len(uitv),tint)))
            for g in ps:
                g=shapely.set_precision(g,.5) if g is not None else g
                if g.is_empty or g.geom_type!='Polygon': continue
                co=np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; m=len(co)
                q=O_+np.outer(co[:,0],Un)+np.outer(co[:,1],Vn); a=q-N*2; b=q+N*h
                if m==4 or g.convex_hull.area-g.area<1: tr=[(b[0],b[i],b[i+1]) for i in range(1,m-1)]
                else:
                    tr=[]
                    for d in shapely.constrained_delaunay_triangles(g).geoms:
                        k=np.array(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; tr.append(tuple(O_+np.outer(k[:,0],Un)+np.outer(k[:,1],Vn)+N*h))
                for i in range(m): j=(i+1)%m; tr+=[(a[i],a[j],b[j]),(a[i],b[j],b[i])]
                uitv[t]+=tr
def tegel_uv(face,uitv,rij=190,lengte=(240,520),voeg=14,h=16):
    """stenen op een gebogen of geregeld vlak: cellen in het parametervlak"""
    u0,u1,v0,v1=face.ParameterRange; f=face.valueAt; um,vm=(u0+u1)/2,(v0+v1)/2
    lu=sum((f(u0+(u1-u0)*(k+1)/8,vm)-f(u0+(u1-u0)*k/8,vm)).Length for k in range(8)); lv=sum((f(um,v0+(v1-v0)*(k+1)/8)-f(um,v0+(v1-v0)*k/8)).Length for k in range(8))
    ruil=lv>lu                                  # rijen langs de langste richting (boogprofiel / dagkant)
    a0,a1,b0,b1,la,lb=(v0,v1,u0,u1,lv,lu) if ruil else (u0,u1,v0,v1,lu,lv)
    if la<150 or lb<60: return
    uv=(lambda a,b:(b,a)) if ruil else (lambda a,b:(a,b)); N=max(1,round(la/rij)); r=random.Random(int(la)+int(face.Area))
    for i in range(N):
        n0=0
        while n0<lb-20:
            L=r.uniform(*lengte); L=lb-n0 if lb-n0-L<120 else L
            aa=[a0+(a1-a0)*(i*la/N+voeg/2)/la,a0+(a1-a0)*((i+1)*la/N-voeg/2)/la]; bb=[b0+(b1-b0)*(n0+voeg/2)/lb,b0+(b1-b0)*(n0+L-voeg/2)/lb]; n0+=L
            c=[uv(aa[0],bb[0]),uv(aa[1],bb[0]),uv(aa[1],bb[1]),uv(aa[0],bb[1])]
            if not all(face.isPartOfDomain(*q) for q in c): continue
            p=[f(*q) for q in c]; n=[face.normalAt(*q) for q in c]; hh=h+r.uniform(-6,6)
            if (p[1]-p[0]).cross(p[3]-p[0]).dot(n[0])<0: p.reverse(); n.reverse()
            A=[np.array(x-y*2) for x,y in zip(p,n)]; Q=[np.array(x+y*hh) for x,y in zip(p,n)]; t=min(len(uitv)-1,int(r.triangular(0,len(uitv),2.2)))
            uitv[t]+=[(Q[0],Q[1],Q[2]),(Q[0],Q[2],Q[3])]
            for k in range(4): m=(k+1)%4; uitv[t]+=[(A[k],A[m],Q[m]),(A[k],Q[m],Q[k])]
# Vlakken die na een kwartslag om de torenas gelijk zijn, krijgen een keer stenen; die mesh wordt per gevel geplaatst.
KL=5; klas=[]                                     # [vlak gedraaid naar de zuidkant, hoekpunten, zwaartepunt, {kwartslagen}]
for s_ in(romp,bw):
    for f in s_.Faces:
        if f.Area<6e4: continue
        c=f.CenterOfMass; vlak=f.Surface.TypeId=='Part::GeomPlane'
        if max(abs(c.x),abs(c.y))<=3560: continue
        n=f.normalAt(0,0) if vlak else c
        if vlak and(n.z>.93 or n.z<-.05): continue
        k=int(((math.degrees(math.atan2(n.y,n.x))+136)%360)//90)     # 0 = zuid, 1 = oost, 2 = noord, 3 = west
        g=_tr(f,kwart(-k)); c=np.array(g.CenterOfMass); p=np.array([tuple(q.Point) for q in g.Vertexes])
        for h in klas:
            if k in h[3] or abs(h[2]-c).max()>1 or len(h[1])!=len(p) or abs(h[0].Area-g.Area)>1e-4*g.Area: continue
            if max(np.linalg.norm(h[1]-q,axis=1).min() for q in p)<1: h[3].add(k); break
        else: klas.append([g,p,c,{k}])
sets={}
for h in klas: sets.setdefault(frozenset(h[3]),[]).append(h)
GEV='ZONW'; deel={}                               # naam -> (stenen per tint, plaatsingen)
opp={s_:sum(h[0].Area for h in l)*(len(s_)-1) for s_,l in sets.items()}; besp=sum(opp.values())
vast=sorted((s_ for s_ in sets if len(s_)>1 and opp[s_]>.07*besp and len(s_) in(2,4)),key=lambda q:(-len(q),-opp[q]))   # weinig, grote verzamelingen; de rest wordt daarin opgesplitst
def stenen(nm,g,mats=None):
    st=deel.setdefault(nm,([[] for _ in range(KL)],mats))[0]
    if g.Surface.TypeId!='Part::GeomPlane': tegel_uv(g,st)
    else: tegel(g,lagen if abs(g.normalAt(0,0).z)<.02 else [i*170 for i in range(0,400)],(240,560),14,16,st,2.2)
for g,_,_,ks_ in klas:
    rest=set(ks_)
    for v in vast:
        if v<=rest: rest-=v; stenen('gevels '+'+'.join(GEV[k] for k in sorted(v)),g,[kwart(k) for k in sorted(v)])
    for k in sorted(rest): stenen('overig',_tr(g,kwart(k)))
nms=['licht','geel','midden','grijs','donker']; tot=0
MES={}
def mesh(naam,t,groep,kleur,mats=None): 
    global tot; MES[naam]=np.array(t,dtype=np.float32); OB[naam]=(None,groep,kleur); tot+=len(t)
    if mats: IN[naam]=(mats,None)
for d_,(st,mats) in deel.items():
    for i,t in enumerate(st): mesh('Stenen %s - %s'%(d_,nms[i]),t,'1 Romp/Metselwerk/Stenen '+d_,'steen%d'%i,mats)
for o_,kn,g_ in(('Dichtzetting baksteen','bak',GV),('Oostzijde - bakstenen dakmoeten','rbak','1 Romp/Oostzijde')):
    bs=[[],[]]
    for f in OB[o_][0].Faces:
        n=f.normalAt(0,0); c=f.CenterOfMass
        if f.Surface.TypeId=='Part::GeomPlane' and abs(n.z)<.01 and n.dot(V(c.x,c.y,0))>3000: tegel(f,[i*63 for i in range(0,700)],(195,215),9,7,bs,1)
    for i,t in enumerate(bs): mesh('%s - stenen %d'%(o_,i+1),t,g_,'%s%d'%(kn,i),IN[o_][0] if o_ in IN else None)
le=[[],[],[]]
for f in OB['Koepel - dakvlakken'][0].Faces:
    if not -23<(math.degrees(math.atan2(f.CenterOfMass.y,f.CenterOfMass.x))+180)%360-180<67: continue      # een kwart, vier keer geplaatst
    if f.Surface.TypeId!='Part::GeomPlane':
        w=f.OuterWire.OrderedVertexes; f=Part.Face(Part.makePolygon([q.Point for q in w]+[w[0].Point])) if len(w)==4 else f
    if f.Surface.TypeId=='Part::GeomPlane' and .02<abs(f.normalAt(0,0).z)<.9985: 
        if f.normalAt(0,0).z<0: f.reverse()
        tegel(f,[i*115 for i in range(0,2700)],(190,215),5,9,le,1.5)
for i,t in enumerate(le): mesh('Leien koepel (kwart) %d'%(i+1),t,'6 Koepel en lantaarn/Koepel','lei%d'%i,KW)
log('%d driehoeken in stenen/leien getekend, %d in beeld'%(tot,sum(len(m)*len(IN[k][0]) if k in IN else len(m) for k,m in MES.items())))

# ---------------------------------------------------------------- kerk erbij (KERK=1)
KERK=os.environ.get('KERK')=='1'; NAAM='Sint-Gertrudiskerk' if KERK else 'Peperbus'
if KERK: exec(compile(open(ROOT+'/scripts/kerk.py').read(),'kerk.py','exec'))

# ---------------------------------------------------------------- controle en opslaan
fout=[k for k,(s_,_,_) in OB.items() if s_ is not None and not s_.isValid()]
print('ongeldige vormen:',fout)
bb=comp([s_ for k,(s_,_,_) in OB.items() if s_ is not None and k not in IN]).BoundBox; print('omvang',bb)
KLEUR=json.load(open(ROOT+'/scripts/kleuren.json'))
doc=App.newDocument(NAAM.replace('-','')); doc.License='CC BY-NC 4.0'; doc.LicenseURL='https://creativecommons.org/licenses/by-nc/4.0/'; gr={}; BIB='0 Onderdelen (1x getekend, verborgen)'
import re, unicodedata
def intern(s): return ''.join(w[:1].upper()+w[1:] for w in re.findall('[A-Za-z0-9]+',unicodedata.normalize('NFKD',s)))
def groep(pad):
    """geneste groep 'hoofd/sub', wordt zo nodig gemaakt"""
    if pad not in gr:
        ouder,_,nm=pad.rpartition('/'); o=doc.addObject('App::DocumentObjectGroup','Groep_'+intern(pad)); o.Label=nm; gr[pad]=o
        if ouder: groep(ouder).addObject(o)
    return gr[pad]
for g in [BIB]+sorted({g for _,g,_ in OB.values()}): groep(g)
for k,(s_,g,kl) in OB.items():
    if s_ is None and not len(MES[k]): continue
    d_='Def_' if k in IN else ''
    if s_ is not None: o=doc.addObject('Part::Feature',d_+intern(k)); o.Shape=s_
    else: o=doc.addObject('Mesh::Feature',d_+intern(k)); o.Mesh=Mesh.Mesh(MES[k].reshape(-1,3).tolist())
    o.addProperty('App::PropertyString','Kleur','Peperbus','Kleurnaam uit scripts/kleuren.json'); o.Kleur=kl
    if k not in IN: o.Label=k; groep(g).addObject(o); continue
    mats,sch=IN[k]; o.Label='Onderdeel - '+k; groep(BIB+'/Onderdelen '+g.split('/')[0]).addObject(o)
    l=doc.addObject('App::Link',intern(k)); l.Label='%s (%dx)'%(k,len(mats)); l.LinkedObject=o; l.ShowElement=False; l.ElementCount=len(mats)
    l.PlacementList=[App.Placement(m) for m in mats]
    if sch: l.ScaleList=sch
    groep(g).addObject(l)
doc.recompute(); doc.saveAs(os.environ.get('UIT',ROOT+'/model/%s.FCStd'%NAAM)); log('opgeslagen: %d objecten'%len(doc.Objects))
# scene voor de Blender-render: vorm een keer, met plaatsingen (4x4, mm)
d={}; meta=[]
for i,(k,(s_,g,kl)) in enumerate(OB.items()):
    if s_ is None: a=MES[k].reshape(-1,3); fc=np.arange(len(a)).reshape(-1,3)
    else: p,t=s_.tessellate(12 if k!='Carillon - klok' else 4); a=np.array([tuple(x) for x in p],dtype=np.float32); fc=np.array(t)
    mats,sch=IN.get(k,([App.Matrix()],None)); m=np.array([x.A for x in mats]).reshape(-1,4,4)
    if sch: m[:,:3,:3]*=np.array([tuple(x) for x in sch])[:,None,:]
    d['v%d'%i]=a; d['f%d'%i]=fc.astype(np.int32); d['m%d'%i]=m; meta.append([k,kl])
np.savez_compressed(ROOT+'/renders/%s.npz'%('scene_kerk' if KERK else 'scene'),meta=json.dumps(meta),**d); log('klaar')
