"""Create the orange-and-white garden resident from the credited rigged source.
Run: blender -b -t 4 --python tools/build_walking_cat.py
"""
import bpy,math,pathlib,sys
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT/'source-assets/orange-tabby-rigged-source.glb'))
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('Orange_Tabby'))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
# Paint a soft white bib, belly and socks in the existing vertex-colour coat.
color=body.data.color_attributes.get('Color')
fur_faces=[p for p in body.data.polygons if p.material_index==0]
for face in fur_faces:
 for li in face.loop_indices:
  v=body.data.vertices[body.data.loops[li].vertex_index].co;x,y,z=v
  front=1-smooth(-.11,-.055,y)
  bib=front*(1-smooth(.025,.052,abs(x)))*smooth(.11,.17,z)*(1-smooth(.225,.25,z))
  belly=(1-smooth(.148,.19,z))*(1-smooth(.035,.065,abs(x)))*smooth(-.15,-.07,y)*(1-smooth(.09,.145,y))
  frontpaw=(1-smooth(.032,.055,z))*smooth(-.15,-.12,y)*(1-smooth(-.035,-.005,y))
  backpaw=(1-smooth(.032,.055,z))*smooth(.10,.13,y)*(1-smooth(.195,.215,y))
  white=max(bib,belly,frontpaw,backpaw)
  rgba=color.data[li].color
  color.data[li].color=tuple(rgba[k]*(1-white)+(.86,.83,.75)[k]*white for k in range(3))+(rgba[3],)
# Slightly smaller irises soften the toy-like wide-eyed expression.
eye_ids=set()
for f in body.data.polygons:
 if body.data.materials[f.material_index].name.startswith('Eye'):
  eye_ids.update(f.vertices)
for side in [-1,1]:
 ids=[i for i in eye_ids if body.data.vertices[i].co.x*side>0]
 if ids:
  center=sum((body.data.vertices[i].co for i in ids),Vector())/len(ids)
  for i in ids:body.data.vertices[i].co=center+(body.data.vertices[i].co-center)*.92
body.data.update()
# Compact the silhouette uniformly across the mesh and its skeleton.
wrapper=bpy.data.objects.new('Chestnut_Cat',None);bpy.context.collection.objects.link(wrapper)
arm.parent=wrapper
if body.parent is None:body.parent=wrapper
wrapper.scale=(1.04,.95,1)
for material in body.data.materials:
 if material.use_nodes:
  for node in material.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':node.inputs['Metallic'].default_value=0;node.inputs['Roughness'].default_value=.82 if 'Eye' not in material.name else .3
# Keep the supplied named animation tracks, skin weights and bones.
for a in bpy.data.actions:
 if a.name.endswith('_Armature'):a.name=a.name[:-9]
bpy.ops.object.select_all(action='DESELECT')
for o in [wrapper,arm,body]:o.select_set(True)
bpy.context.view_layer.objects.active=arm
props=bpy.ops.export_scene.gltf.get_rna_type().properties
options={}
if 'export_animation_mode' in props:
 values=[i.identifier for i in props['export_animation_mode'].enum_items]
 if 'NLA_TRACKS' in values:options['export_animation_mode']='NLA_TRACKS'
bpy.ops.export_scene.gltf(filepath=str(ROOT/'dist/models/chestnut-rigged-cat.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_copyright='Orange Tabby by vinish.dev, CC BY 4.0. Orange-and-white coat, eye size and silhouette modified for Cat Online.',**options)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source-assets/chestnut-rigged-cat.blend'))
if '--render' in sys.argv:
 # Render the imported animations through the actual armature, on the CPU.
 for tr in arm.animation_data.nla_tracks:tr.mute=True
 arm.animation_data.action=bpy.data.actions.get('Idle')
 scene=bpy.context.scene;scene.frame_set(0);scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False
 scene.render.resolution_x=800;scene.render.resolution_y=600;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.55,.55,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.6
 for loc,energy,size in [((1,-2,2),120,2),((-2,-1,1),65,2),((0,2,2),100,2)]:
  bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=energy;l.data.size=size;l.rotation_euler=(Vector((0,0,.15))-l.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();camera=bpy.context.object;camera.data.type='ORTHO';camera.data.ortho_scale=.78;scene.camera=camera;scene.view_settings.view_transform='Standard'
 for name,loc,action,frame in [('walking-cat-front',(.65,-1,.48),'Idle',0),('walking-cat-side',(.9,-.1,.38),'Idle',0),('walking-cat-step',(.65,-1,.48),'Walk',7)]:
  arm.animation_data.action=bpy.data.actions.get(action);scene.frame_set(frame);camera.location=loc;camera.rotation_euler=(Vector((0,0,.15))-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath='/workspace/scratch/46f26477951f/model-research/'+name+'.png';bpy.ops.render.render(write_still=True)
