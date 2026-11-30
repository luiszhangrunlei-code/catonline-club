"""Refine the licensed static tabby and author an animated seated GLB.
Run: blender -b -t 4 --python tools/refine_cat.py
"""
import bpy,math,json,pathlib,sys
import numpy as np
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'dist/models/tabby-house-cat-refined.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT/'dist/models/tabby-house-cat.glb'))
cat=next(o for o in bpy.context.scene.objects if o.type=='MESH');cat.name='RefinedTabby'
# Keep the existing UVs, face layout and PBR detail; the edited atlas adds body stripes.
material=cat.data.materials[0];bsdf=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
base=bsdf.inputs['Base Color'];base.links[0].from_node.image=bpy.data.images.load(str(ROOT/'source-assets/tabby-albedo-refined.png'))
bsdf.inputs['Metallic'].default_value=0
for link in list(bsdf.inputs['Metallic'].links):material.node_tree.links.remove(link)
bsdf.inputs['Roughness'].default_value=.9
# Work in glTF coordinates: X across the body, Y up, +Z toward the nose.
p=np.array([(v.co.x,v.co.z,-v.co.y) for v in cat.data.vertices],dtype=float)
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
curve=np.array([[0,-.77,-.5],[-.035,-.82,-.69],[.0,-.83,-.82],[.19,-.83,-.79],[.33,-.83,-.63],[.39,-.82,-.39],[.40,-.82,-.1],[.38,-.82,.19],[.31,-.82,.42],[.16,-.82,.54],[-.02,-.80,.55],[-.16,-.80,.50]])
length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))];length/=length[-1]
def at(t):return np.stack([np.interp(t,length,curve[:,k]) for k in range(3)],axis=-1)
samples=np.linspace(0,1,501);centers=at(samples)
dist=np.linalg.norm(p[:,None,:]-centers[None,:,:],axis=2);nearest=np.argmin(dist,axis=1);t=samples[nearest];d=dist[np.arange(len(p)),nearest]
# Limit the edit to the low, curled tail; leave legs, paws and hip silhouette fixed.
weight=(1-smooth(.10,.175,d))*(1-smooth(-.74,-.66,p[:,1]))
# Protect front paws, which lie inside the curve of the tail.
paw=(1-smooth(.13,.23,np.abs(p[:,0])))*smooth(-.02,.12,p[:,2])*(1-smooth(.40,.49,p[:,2]));weight*=1-paw
# A smooth lower-body lattice shortens the curled tail without cutting the
# fused tail/paw contacts in this single-piece source mesh. Keep floor height.
refined=p.copy()
compression=1-.22*(1-smooth(-.76,-.48,p[:,1]))
refined[:,2]*=compression
for v,q in zip(cat.data.vertices,refined):v.co=(q[0],-q[2],q[1])
cat.data.update()
curve[:,2]*=1-.22*(1-smooth(-.76,-.48,curve[:,1]))
centers=at(samples)
dist=np.linalg.norm(refined[:,None,:]-centers[None,:,:],axis=2);nearest=np.argmin(dist,axis=1);t=samples[nearest];d=dist[np.arange(len(refined)),nearest]
weight=(1-smooth(.10,.17,d))*(1-smooth(-.74,-.66,refined[:,1]))
paw=(1-smooth(.27,.31,np.abs(refined[:,0])))*smooth(-.01,.04,refined[:,2])*(1-smooth(.32,.38,refined[:,2]));weight*=1-paw
cat.shape_key_add(name='Basis')
head=smooth(.08,.43,refined[:,1]);neckPivot=np.array([-.025,.13,.37])
chest=np.exp(-((refined[:,1]+.08)/.48)**2)*np.exp(-((refined[:,2]-.03)/.48)**2)*(1-weight)
chest*=smooth(-.65,-.28,refined[:,1])
def rotate(points,pivot,angle,axis):
 v=points-pivot;c=math.cos(angle);s=math.sin(angle);out=v.copy()
 if axis=='Y':out[:,0]=v[:,0]*c+v[:,2]*s;out[:,2]=-v[:,0]*s+v[:,2]*c
 elif axis=='X':out[:,1]=v[:,1]*c-v[:,2]*s;out[:,2]=v[:,1]*s+v[:,2]*c
 elif axis=='Z':out[:,0]=v[:,0]*c-v[:,1]*s;out[:,1]=v[:,0]*s+v[:,1]*c
 return out+pivot
shapes={}
for name,angle,axis in [('LookLeft',.13,'Y'),('LookRight',-.13,'Y'),('SoftNod',.065,'X')]:
 target=rotate(refined,neckPivot,angle,axis);shapes[name]=refined+(target-refined)*head[:,None]
breath=refined.copy();breath[:,0]+=refined[:,0]*chest*.017;breath[:,2]+=(refined[:,2]-.02)*chest*.021;breath[:,1]+=chest*.005;shapes['Breath']=breath
# Tail-only poses keep its base attached and paws motionless.
for name,direction in [('TailLeft',1),('TailRight',-1)]:
 q=refined.copy();falloff=smooth(.06,.72,t)*weight;q[:,0]+=direction*.045*falloff;q[:,1]+=.022*falloff;shapes[name]=q
for name,side in [('EarLeft',-1),('EarRight',1)]:
 ear=smooth(.66,.88,refined[:,1])*smooth(.05,.18,refined[:,0]*side)
 target=rotate(refined,np.array([side*.20,.66,.59]),side*.10,'Z');shapes[name]=refined+(target-refined)*ear[:,None]
for name,vertices in shapes.items():
 key=cat.shape_key_add(name=name)
 for v,q in zip(key.data,vertices):v.co=(q[0],-q[2],q[1])
# Export a portable 12-second idle loop, not just runtime object transforms.
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=360
for frame in range(0,361,6):
 t=frame/30;look=math.sin(2*math.pi*t/12)*.68;tail=math.sin(2*math.pi*t/4+.3)*.8
 vals={'LookLeft':max(0,look),'LookRight':max(0,-look),'SoftNod':(.5-.5*math.cos(2*math.pi*t/6))*.5,'Breath':.5-.5*math.cos(2*math.pi*t/4),'TailLeft':max(0,tail),'TailRight':max(0,-tail),'EarLeft':math.exp(-((t-3.8)/.24)**2)*.7,'EarRight':math.exp(-((t-8.4)/.24)**2)*.65}
 for name,value in vals.items():
  key=cat.data.shape_keys.key_blocks[name];key.value=value;key.keyframe_insert(data_path='value',frame=frame)
cat.data.shape_keys.animation_data.action.name='CatIdleSeated'
scene.frame_set(0)
bpy.ops.object.select_all(action='DESELECT');cat.select_set(True);bpy.context.view_layer.objects.active=cat
OUT.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=True,export_morph=True,export_morph_normal=True,export_image_format='JPEG',export_jpeg_quality=94,export_copyright='Tabby House Cat by Mint, CC0 1.0. Coat, tail geometry and morph animation modified for Cat Online.')
print('REFINEMENT',json.dumps({'vertices':len(p),'tail_weighted_vertices':int(np.count_nonzero(weight>.1)),'tail_depth_compression':.22,'morph_targets':list(shapes),'output':str(OUT)}))
# Save an authoring checkpoint and simple front/back render frames for inspection.
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source-assets/tabby-refined.blend'))
if '--render' in sys.argv:
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False
 scene.render.resolution_x=650;scene.render.resolution_y=650;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65
 for loc,energy,size in [((3,-4,5),300,4),((-3,-1,2),160,3),((0,3,4),240,3)]:
  bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=energy;l.data.size=size;l.rotation_euler=(Vector((0,0,0))-l.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();camera=bpy.context.object;camera.data.type='ORTHO';camera.data.ortho_scale=2.6;scene.camera=camera
 scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
 for name,loc,frame in [('refined-front',(3,-5,2),0),('refined-back',(-3,5,2),0),('refined-side',(4,0,1.5),0),('refined-motion',(3,-5,2),90)]:
  scene.frame_set(frame);camera.location=loc;camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath='/workspace/scratch/46f26477951f/cat-refinement/'+name+'.png';bpy.ops.render.render(write_still=True)
