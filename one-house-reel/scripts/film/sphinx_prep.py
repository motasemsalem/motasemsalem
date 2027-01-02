import bpy,numpy as np,math
from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='sphinx2.glb')
ms=[o for o in bpy.data.objects if o.type=='MESH']
for o in ms:
    mw=o.matrix_world.copy(); o.parent=None; o.data.transform(mw); o.matrix_world=Matrix()
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active=ms[0]; bpy.ops.object.join(); o=ms[0]; o.name='sphinx'
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
import bmesh
b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); b.to_mesh(o.data); b.free()
g=lambda:np.array([v.co for v in o.data.vertices])
# straighten the plinth: its long axis comes from the lowest ring
o.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')); P=g(); lo=P[P[:,2]<P[:,2].min()+.15*(np.ptp(P[:,2]))]; ys=np.linspace(lo[:,1].min()*.0+np.percentile(lo[:,1],15),np.percentile(lo[:,1],75),12); mid=[]
for y in ys: q=lo[abs(lo[:,1]-y)<.03*np.ptp(lo[:,1])]; mid.append((q[:,0].min()+q[:,0].max())/2)
a=math.atan(np.polyfit(ys,mid,1)[0]); print('yaw',math.degrees(a)); o.data.transform(Matrix.Rotation(a,4,'Z')); P=g()
s=8/np.ptp(P[:,2]); lo=P[P[:,2]<P[:,2].min()+.15*np.ptp(P[:,2])]
o.data.transform(Matrix.Scale(s,4)@Matrix.Translation((-(lo[:,0].min()+lo[:,0].max())/2,0,-P[:,2].min()))); P=g(); o.data.transform(Matrix.Translation((0,-P[:,1].min(),0))); P=g()
print('bounds',P.min(0).round(2),P.max(0).round(2),len(o.data.polygons))
for z in np.arange(4,8,.15):
    q=P[(abs(P[:,2]-z)<.06)&(abs(P[:,0])<1)]; i=q[:,1].argmin(); print(round(z,2),q[i].round(2),end=' | ')
print()
for y in (.3,1,2,3,4):
    q=P[(abs(P[:,1]-y)<.1)]; h=[round(float(q[abs(q[:,0]-x)<.1][:,2].max()),2) if (abs(q[:,0]-x)<.1).any() else None for x in np.arange(-2,2.1,.4)]; print('y',y,h)
bpy.ops.wm.save_as_mainfile(filepath='assets/ph/sphinx/sphinx.blend',compress=True)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1)
s=bpy.data.lights.new('s','SUN'); s.energy=3; so=bpy.data.objects.new('s',s); so.rotation_euler=(.9,0,-.7); sc.collection.objects.link(so)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; c.ortho_scale=3; sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.render.resolution_x=sc.render.resolution_y=600
i=P[(P[:,2]>5.5)&(abs(P[:,0])<.6)]; y0=i[:,1].min()
for n,a,t in (('0',(0,-5,6),(0,0,6)),('1',(12,y0+1,6),(0,y0+1,6))):
    a,t=Vector(a),Vector(t); co.location=a; co.rotation_euler=(t-a).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'assets/ph/sphinx/f-{n}.png'; bpy.ops.render.render(write_still=True)
print('profile view: y from',y0-.5,'to',y0+2.5)
