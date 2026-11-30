"""Author the new static orange-and-white cat from modelling primitives.
No previous cat mesh or skeleton is used. Run with Blender's Python.
"""
import bpy,math,random,pathlib
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
RENDERS=ROOT/'dist/cat-review'
random.seed(19)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.fps=30
parts=[]
def ellipsoid(name,center,scale,collect=True,segments=32,rings=20):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=center)
 o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for p in o.data.polygons:p.use_smooth=True
 if collect:parts.append(o)
 return o
def capsule(name,a,b,r1,r2=None):
 a,b=Vector(a),Vector(b);d=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r1,radius2=r1 if r2 is None else r2,depth=d.length,location=(a+b)/2)
 o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();parts.append(o)
 ellipsoid(name+'_A',a,(r1,r1,r1));rr=r1 if r2 is None else r2;ellipsoid(name+'_B',b,(rr,rr,rr))
def curve_mesh(name,pts,radius,material=None,radii=None):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=16;data.bevel_depth=radius;data.bevel_resolution=3
 s=data.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for i,(p,co) in enumerate(zip(s.bezier_points,pts)):
  p.co=co;p.handle_left_type=p.handle_right_type='AUTO';p.radius=radii[i] if radii else 1
 o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o)
 if material:o.data.materials.append(material)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object
 for p in o.data.polygons:p.use_smooth=True
 o.select_set(False);return o
def linear(hexcolor):
 h=hexcolor.lstrip('#');s=[int(h[k:k+2],16)/255 for k in (0,2,4)]
 return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in s)
def mat(name,color,rough=.8):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*linear(color),1);p.inputs['Roughness'].default_value=rough;return m
fur=mat('Short soft orange-and-white fur','#d7a16d');pink=mat('Muted inner ear','#c89086');nosemat=mat('Rose brown nose','#a96d68',.55);mouthmat=mat('Mouth line','#82614e');whiskermat=mat('Fine ivory whiskers','#f3e9d2',.65);eyeliner=mat('Warm eyelid edge','#86613e',.65);eyeballmat=mat('Dark olive eye base','#343723',.16);pupilmat=mat('Vertical pupil','#101b16',.12);glintmat=mat('Eye catchlight','#fff9e7',.08)
# Continuous anatomy with level shoulder/rump line and fuller chest.
ellipsoid('Torso',(0,.025,.272),(.112,.234,.103))
ellipsoid('Shoulder mass',(0,-.125,.277),(.103,.109,.101))
ellipsoid('Pelvis',(0,.175,.263),(.105,.102,.101))
ellipsoid('Neck',(0,-.204,.313),(.073,.097,.087))
ellipsoid('Head',(0,-.292,.360),(.101,.088,.083))
for side in (-1,1):
 ellipsoid('Cheek',(side*.052,-.318,.339),(.055,.060,.054))
 ellipsoid('Whisker pad',(side*.028,-.373,.327),(.034,.030,.025))
ellipsoid('Chin',(0,-.359,.303),(.043,.035,.021))
for side in (-1,1):ellipsoid('Ear root',(side*.067,-.270,.414),(.028,.028,.020))
for side in (-1,1):
 x=side*.074
 ellipsoid('Front shoulder',(x,-.117,.267),(.040,.064,.078))
 capsule('Upper front leg',(x,-.124,.244),(side*.079,-.128,.157),.030,.025)
 capsule('Forearm',(side*.079,-.128,.167),(side*.080,-.145,.057),.025,.020)
 ellipsoid('Front ankle',(side*.080,-.145,.054),(.023,.026,.032))
 ellipsoid('Front paw',(side*.080,-.163,.024),(.032,.043,.022))
 x=side*.082
 ellipsoid('Hind thigh',(x,.169,.232),(.054,.067,.091))
 capsule('Hind upper',(x,.175,.233),(side*.091,.120,.152),.038,.028)
 capsule('Hind shin',(side*.091,.120,.156),(side*.094,.177,.077),.028,.020)
 capsule('Hind ankle',(side*.094,.177,.077),(side*.094,.160,.041),.020,.019)
 ellipsoid('Hind paw',(side*.094,.148,.023),(.032,.045,.021))
tail=curve_mesh('Gently curved tail',[(0,.259,.280),(.010,.321,.281),(.025,.383,.296),(.030,.429,.331),(.021,.450,.375),(.011,.443,.406)],.018,radii=[1,.96,.85,.68,.44,.16]);parts.append(tail)
# Join and fuse overlapping masses into one organic body, not visible spheres.
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();body=bpy.context.object;body.name='Mikan_StaticBody'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
rem=body.modifiers.new('Organic continuous surface','REMESH');rem.mode='VOXEL';rem.voxel_size=.0032;rem.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=rem.name)
sm=body.modifiers.new('Soft anatomical transitions','SMOOTH');sm.factor=.5;sm.iterations=5;bpy.ops.object.modifier_apply(modifier=sm.name)
sub=body.modifiers.new('Smooth silhouette','SUBSURF');sub.levels=1;bpy.ops.object.modifier_apply(modifier=sub.name)
# Recess the eyes into the face. The eyeballs sit behind the socket rim.
for side in (-1,1):
 socket=ellipsoid('Eye socket',(side*.049,-.365,.376),(.027,.027,.018),False)
 bpy.context.view_layer.objects.active=body;bo=body.modifiers.new('Recessed almond eye','BOOLEAN');bo.operation='DIFFERENCE';bo.solver='EXACT';bo.object=socket;bpy.ops.object.modifier_apply(modifier=bo.name);bpy.data.objects.remove(socket,do_unlink=True)
dec=body.modifiers.new('Review mesh optimisation','DECIMATE');dec.ratio=.20;bpy.ops.object.modifier_apply(modifier=dec.name)
for p in body.data.polygons:p.use_smooth=True
body.data.materials.clear();body.data.materials.append(fur)
# Real cup-shaped pinnae: thick fur rim, muted pink concave inner surface.
def ear_surface(name,side,inner=False):
 A=Vector((side*.028,-.288,.405));B=Vector((side*.098,-.269,.389));C=Vector((side*.091,-.258,.480));center=(A+B+C)/3
 if inner:
  A=center+(A-center)*.69;B=center+(B-center)*.69;C=center+(C-center)*.76
 points=[];faces=[];n=9
 ids={}
 for i in range(n+1):
  for j in range(n+1-i):
   u=i/n;v=j/n;w=1-u-v;q=A*w+B*u+C*v;q.y+=math.sin(math.pi*u)*math.sin(math.pi*v)*.020
   if inner:q.y-=.003
   ids[i,j]=len(points);points.append(q)
 for i in range(n):
  for j in range(n-i):
   faces.append((ids[i,j],ids[i+1,j],ids[i,j+1]))
   if j<n-i-1:faces.append((ids[i+1,j],ids[i+1,j+1],ids[i,j+1]))
 faces=[tuple(reversed(f)) for f in faces] if side<0 else faces
 me=bpy.data.meshes.new(name);me.from_pydata(points,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 o.data.materials.append(pink if inner else fur)
 for p in me.polygons:p.use_smooth=True
 solid=o.modifiers.new('Soft ear thickness','SOLIDIFY');solid.thickness=.002 if inner else .007
 bevel=o.modifiers.new('Soft edge','BEVEL');bevel.width=.002;bevel.segments=3
 subdiv=o.modifiers.new('Rounded ear surface','SUBSURF');subdiv.levels=1
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 o.select_set(False);return o
outerears=[]
for side in (-1,1):outerears.append(ear_surface('Outer pinna',side));ear_surface('Inner pinna',side,True)
# Add ears to the fur mesh while preserving their continuous smooth appearance.
bpy.ops.object.select_all(action='DESELECT');body.select_set(True)
for e in outerears:e.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
# Eye geometry with restrained green/hazel iris, vertical pupils and small glints.
irismat=bpy.data.materials.new('Hazel iris colour');irismat.use_nodes=True
vc=irismat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Iris';irismat.node_tree.links.new(vc.outputs['Color'],irismat.node_tree.nodes['Principled BSDF'].inputs['Base Color']);irismat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.21
for side in (-1,1):
 ex=side*.049;ey=-.347;ez=.376;r=.026
 # Only the almond-shaped visible eye cap is exposed, avoiding protruding globes.
 capverts=[(ex,-.368,ez)];capfaces=[]
 for k in range(64):
  a=k/64*math.tau;capverts.append((ex+math.cos(a)*.026,-.367,ez+math.sin(a)*.015))
 for k in range(64):capfaces.append((0,1+(k+1)%64,1+k))
 capmesh=bpy.data.meshes.new('Almond eye cap');capmesh.from_pydata(capverts,[],capfaces);capmesh.update();cap=bpy.data.objects.new('Inset almond eye',capmesh);bpy.context.collection.objects.link(cap);capmesh.materials.append(eyeballmat)
 verts=[];faces=[];rings=9;steps=56
 for j in range(rings+1):
  rr=.0145*j/rings
  for k in range(steps):
   a=k/steps*math.tau;x=math.cos(a)*rr;z=math.sin(a)*rr
   y=-.0235-.002*(1-(rr/.0145)**2)
   verts.append((ex+x,ey+y,ez+z*.89))
 for j in range(rings):
  for k in range(steps):a=j*steps+k;b=j*steps+(k+1)%steps;c=(j+1)*steps+k;d=(j+1)*steps+(k+1)%steps;faces.extend([(a,c,b),(b,c,d)])
 me=bpy.data.meshes.new('Iris detail');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('Hazel iris',me);bpy.context.collection.objects.link(o);me.materials.append(irismat)
 colors=me.color_attributes.new(name='Iris',type='FLOAT_COLOR',domain='POINT')
 for i,co in enumerate(verts):
  dx=co[0]-ex;dz=co[2]-ez;rad=math.hypot(dx,dz)/.0145;a=math.atan2(dz,dx);fleck=.5+.5*math.sin(a*43+rad*17)
  srgb=(.27+.22*(1-rad)+.05*fleck,.31+.17*(1-rad)+.07*fleck,.13+.04*fleck)
  colors.data[i].color=(*(v**2.2 for v in srgb),1)
 for p in me.polygons:p.use_smooth=True
 pupil=ellipsoid('Vertical pupil',(ex,-.374,ez),(.0041,.00065,.0105),False,32,20);pupil.data.materials.append(pupilmat)
 for dx,dz,size in [(-.004,.006,.0022),(.004,-.004,.00085)]:
  q=ellipsoid('Natural eye catchlight',(ex+dx,-.375,ez+dz),(size,.0006,size),False,16,10);q.data.materials.append(glintmat)
 # Upper/lower lids hug the eye opening, framing the iris rather than protruding.
 for upper in (True,False):
  pts=[]
  for k in range(9):
   t=k/8;xx=-.026+.052*t;zz=(.015 if upper else -.013)*math.sin(math.pi*t)
   yy=-.366-.0055*math.sin(math.pi*t)
   pts.append((ex+xx,yy,ez+zz))
  curve_mesh('Upper eyelid' if upper else 'Lower eyelid',pts,.0024 if upper else .0018,eyeliner if upper else whiskermat)
# Small rounded triangular nose and subtle mouth seams.
verts=[(-.011,-.402,.337),(.011,-.402,.337),(0,-.407,.327),(0,-.394,.334)]
me=bpy.data.meshes.new('Nose');me.from_pydata(verts,[],[(0,1,2),(0,3,1),(0,2,3),(1,3,2)]);me.update();no=bpy.data.objects.new('Soft triangular nose',me);bpy.context.collection.objects.link(no);no.data.materials.append(nosemat)
be=no.modifiers.new('Nose rounding','BEVEL');be.width=.002;be.segments=3
bpy.context.view_layer.objects.active=no;bpy.ops.object.modifier_apply(modifier=be.name)
for p in no.data.polygons:p.use_smooth=True
curve_mesh('Philtrum',[(0,-.401,.328),(0,-.402,.320)],.0008,mouthmat)
for side in (-1,1):
 curve_mesh('Mouth corner',[(0,-.401,.320),(side*.012,-.399,.316),(side*.024,-.391,.320)],.00065,mouthmat)
 for k in range(4):
  z=.324+k*.004;curve_mesh('Fine whisker',[(side*.030,-.398,z),(side*.074,-.403,z+.004*(k-1)),(side*(.121+.005*k),-.374,z+.011*(k-1))],.00032,whiskermat,radii=[.75,.55,.08])
 for k in range(0):curve_mesh('Brow whisker',[(side*.045,-.366,.405),(side*.073,-.365,.429),(side*.093,-.340,.440+k*.006)],.00025,whiskermat,radii=[.8,.5,.05])
 for paw_y,paw_x in [(-.164,.080),(.147,.094)]:
  for offset in (-.009,.009):curve_mesh('Toe crease',[(side*paw_x+offset,paw_y-.038,.021),(side*paw_x+offset,paw_y-.035,.029),(side*paw_x+offset,paw_y-.026,.035)],.00055,mouthmat)
# Keep the visible eye surfaces inside the socket rather than in front of the cheek.
for obj in scene.objects:
 if obj.type=='MESH' and obj.name.startswith(('Inset almond eye','Hazel iris','Vertical pupil','Natural eye catchlight','Upper eyelid','Lower eyelid')):obj.location.y+=.005
# Shorten the torso while leaving the head, muzzle and expression unchanged.
for obj in list(scene.objects):
 if obj.type!='MESH':continue
 inv=obj.matrix_world.inverted()
 for vertex in obj.data.vertices:
  co=obj.matrix_world@vertex.co
  if co.y>-.14:co.y=-.14+(co.y+.14)*.83
  vertex.co=inv@co
 obj.data.update()
# Paint colour in object space so markings flow around the body without UV seams.
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
coat=body.data.color_attributes.new(name='Coat',type='FLOAT_COLOR',domain='POINT')
orange=linear('#c58a4b');cream=linear('#eee4cf')
for v in body.data.vertices:
 x,y,z=v.co
 phase=y*85+.65*math.sin(z*29)+.22*math.sin(x*100)
 stripe=smooth(.61,.95,.5+.5*math.sin(phase))
 head=smooth(.30,.37,z)*(1-smooth(-.23,-.18,y))
 forehead=smooth(.39,.42,z)*(1-smooth(-.31,-.27,y))
 stripe=stripe*(1-head)+head*(.35*stripe+.65*smooth(.7,.95,.5+.5*math.sin(x*135+z*42))*forehead)
 base=[c*(1-stripe*.22) for c in orange]
 chest=(1-smooth(-.20,-.135,y))*(1-smooth(.046,.088,abs(x)))*smooth(.13,.21,z)*(1-smooth(.310,.345,z))
 belly=(1-smooth(.183,.23,z))*smooth(-.23,-.16,y)*(1-smooth(.19,.25,y))
 socks=(1-smooth(.060,.086,z))
 muzzle=(1-smooth(-.355,-.325,y))*(1-smooth(.337,.358,z))*(1-smooth(.055,.080,abs(x)))
 white=max(chest,belly,socks,muzzle)
 for i in range(3):base[i]=base[i]*(1-white)+cream[i]*white
 coat.data[v.index].color=(*base,1)
# Bake directional short fur grain and normal detail into portable PBR textures.
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
nodes=fur.node_tree.nodes;links=fur.node_tree.links;bsdf=nodes['Principled BSDF'];out=nodes['Material Output']
color_node=nodes.new('ShaderNodeVertexColor');color_node.layer_name='Coat'
texcoord=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(350,65,350);links.new(texcoord.outputs['Object'],mapping.inputs[0])
noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2;links.new(mapping.outputs['Vector'],noise.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.82,.82,.82,1);ramp.color_ramp.elements[1].color=(1,1,1,1);links.new(noise.outputs['Fac'],ramp.inputs[0])
mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;links.new(color_node.outputs['Color'],mix.inputs[1]);links.new(ramp.outputs['Color'],mix.inputs[2])
emission=nodes.new('ShaderNodeEmission');links.new(mix.outputs[0],emission.inputs['Color']);links.new(emission.outputs[0],out.inputs['Surface'])
base_img=bpy.data.images.new('Round cat fur colour',width=2048,height=2048,alpha=False);target=nodes.new('ShaderNodeTexImage');target.image=base_img;nodes.active=target
scene.cycles.samples=8;scene.render.bake.margin=12;bpy.ops.object.bake(type='EMIT')
base_img.filepath_raw=str(ROOT/'source-assets/round-cat-coat.png');base_img.file_format='PNG';base_img.save()
links.new(bsdf.outputs[0],out.inputs['Surface']);links.new(target.outputs['Color'],bsdf.inputs['Base Color'])
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.0006;links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
normal_img=bpy.data.images.new('Short fur normal',width=1024,height=1024,alpha=False);normal_img.colorspace_settings.name='Non-Color';normal_target=nodes.new('ShaderNodeTexImage');normal_target.image=normal_img;nodes.active=normal_target;bpy.ops.object.bake(type='NORMAL')
normal_img.filepath_raw=str(ROOT/'source-assets/round-cat-normal.png');normal_img.file_format='PNG';normal_img.save()
normal_node=nodes.new('ShaderNodeNormalMap');links.new(normal_target.outputs['Color'],normal_node.inputs['Color']);links.new(normal_node.outputs['Normal'],bsdf.inputs['Normal'])
# Export only the cat, then add the studio around it for the review renders.
cat_objects=list(scene.objects)
bpy.ops.object.select_all(action='DESELECT')
for o in cat_objects:o.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.export_scene.gltf(filepath=str(ROOT/'dist/models/round-cat-static.glb'),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=94,export_copyright='Original static orange-and-white cat geometry, procedural coat and detailing created for Cat Online. No earlier cat mesh used.')
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source-assets/round-cat-static.blend'))
# Neutral ground and consistent studio lighting, rendered from the actual mesh.
groundmat=mat('Warm review floor','#ddd8cc',.9)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0));ground=bpy.context.object;ground.name='Review floor';ground.data.materials.append(groundmat)
scene.world=bpy.data.worlds.new('Review studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(*linear('#e6e3dc'),1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
for loc,energy,size in [((1,-1.3,1.6),40,1.6),((-1,-.3,.8),20,1.3),((.3,1,1.2),30,1)]:
 bpy.ops.object.light_add(type='AREA',location=loc);light=bpy.context.object;light.data.energy=energy;light.data.size=size;light.rotation_euler=(Vector((0,0,.23))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();camera=bpy.context.object;camera.data.type='ORTHO';camera.data.ortho_scale=.95;scene.camera=camera
scene.render.resolution_x=1000;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.cycles.samples=32
scene.view_settings.view_transform='AgX';scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
for name,loc,target_point in [('hero',(1,-1.35,.75),(0,-.015,.23)),('front',(0,-1.4,.52),(0,-.07,.23)),('side',(1.3,-.02,.50),(0,.015,.23)),('back',(0,1.4,.52),(0,.04,.23))]:
 camera.location=loc;camera.rotation_euler=(Vector(target_point)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(RENDERS/(name+'.png'));bpy.ops.render.render(write_still=True)
print('ROUND_CAT_COMPLETE',len(body.data.vertices),len(body.data.polygons))
