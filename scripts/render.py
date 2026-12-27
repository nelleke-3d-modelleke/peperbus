"""Render van renders/scene.npz met Blender/Cycles. Gebruik: scripts/render.sh --pos x,y,z --doel x,y,z --hoek 40 --uit naam.png (m)"""
import argparse,json,math,os,bpy,numpy as np
from mathutils import Vector, Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAM={'kerk_foto2014':((34.495, -48.582, 2.498),(34.15,-23.5,15),54.7),'markt':((-95,3,1.6),(-5,0,31.5),39),'zuidwest':((-52,-42,1.7),(0,0,33),52),'zuidoost':((48,-55,14),(0,0,36),44),'noordwest':((-55,60,6),(0,0,32),46),
 'achtkant':((-26,-15,41),(0,0,43.2),36),'portaal':((-20,1.0,1.7),(-5,0,8.3),58),'steunbeer':((-20,-14,20),(-5,-5,20.5),38),'top':((-16,-9,53),(0,0,55.3),42),'kerk_zuid':((30,-68,3.2),(24,0,17),62),'kerk_oost':((108,6,2.2),(56,1,10),36),'kerk_lucht_zo':((112,-88,62),(28,0,13),42),'kerk_lucht_nw':((-50,92,58),(28,0,14),44),'kerk_portaal':((34,-52,2.4),(34,-24,12.5),52),
 'kerk_oostwand':((82,-20,2.2),(57,-13,7.5),50),'galm':((-22,-9,27),(-5,0,28.6),42)}
FOTO={'kerk_foto2014':(1.71084, 0.37390, -0.00044, 1388.6)}
P=lambda t:tuple(map(float,t.split(',')))
a=argparse.ArgumentParser(); a.add_argument('--camera',default='zuidwest',choices=CAM); a.add_argument('--pos',type=P); a.add_argument('--doel',type=P); a.add_argument('--hoek',type=float); a.add_argument('--samples',type=int,default=48); a.add_argument('--formaat',default='1000x1400'); a.add_argument('--zon',type=P,default=(235,38)); a.add_argument('--uit'); a.add_argument('--kerk',action='store_true',help='toren met kerk (scene_kerk.npz)'); A=a.parse_args()
pos,doel,hoek=CAM[A.camera]; pos=A.pos or pos; doel=A.doel or doel; hoek=A.hoek or hoek
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
K=json.load(open(R+'/scripts/kleuren.json')); Z=np.load(R+'/renders/scene%s.npz'%('_kerk' if A.kerk or A.camera.startswith('kerk') else '')); lin=lambda c:[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]; M={}
def mat(k):
    if k in M: return M[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(K[k]),1)
    metal={'goud':.95,'brons':.6}.get(k,0); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value={'goud':.28,'brons':.5,'glas':.12,'lood':.5,'zwart':.35,'koper':.5}.get(k,.85)
    if k.startswith(('steen','voeg','lijst','bak','rbak','kbak','lood','koper','voet')):
        nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.35 ; n.inputs['Detail'].default_value=12; n.inputs['Roughness'].default_value=.68
        c=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(c.outputs['Position'],n.inputs['Vector']); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.32; r.inputs[2].default_value=.68; r.inputs[3].default_value=.66; r.inputs[4].default_value=1.14
        nt.links.new(n.outputs['Fac'],r.inputs[0]); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*lin(K[k]),1); nt.links.new(r.outputs[0],h.inputs['Value']); nt.links.new(h.outputs[0],b.inputs['Base Color'])
    M[k]=m; return m
for i,(naam,k) in enumerate(json.loads(str(Z['meta']))):
    v,f=Z['v%d'%i]/1000,Z['f%d'%i]
    if not len(f): continue
    me=bpy.data.meshes.new(naam); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3)); me.update(); me.validate(); me.shade_flat(); me.materials.append(mat(k))
    for m in Z['m%d'%i]:                       # zelfde mesh, meerdere plaatsingen
        m=m.copy(); m[:3,3]/=1000; o=bpy.data.objects.new(naam,me); o.matrix_world=Matrix(m.tolist()); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=600); K['grond']=[.42,.40,.38]; bpy.context.object.data.materials.append(mat('grond'))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; s=nt.nodes.new('ShaderNodeTexSky')
s.sky_type='NISHITA'; s.sun_elevation=math.radians(A.zon[1]); s.sun_rotation=math.radians(A.zon[0]); s.sun_size=math.radians(.6)   # kompasrichting: 0=N, 90=O
nt.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.095
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; o.location=pos; o.rotation_euler=(Vector(doel)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='VERTICAL'; c.angle=math.radians(hoek); c.clip_end=2000
if A.camera in FOTO and A.pos is None:            # exact het standpunt van een foto: richting, kanteling, rol en brandpunt (px bij 1440 hoog)
    ya,pi_,ro,f_=FOTO[A.camera]; o.rotation_euler=(Matrix.Rotation(ya-math.pi/2,4,'Z')@Matrix.Rotation(pi_+math.pi/2,4,'X')@Matrix.Rotation(ro,4,'Z')).to_euler(); c.angle=2*math.atan(720/f_)
x,y=map(int,A.formaat.split('x')); sc.render.resolution_x=x; sc.render.resolution_y=y; sc.render.engine='CYCLES'; sc.cycles.samples=A.samples; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.filepath=A.uit or R+'/renders/%s.png'%A.camera; bpy.ops.render.render(write_still=True)
