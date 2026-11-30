"""Validate the exported quadruped skin, coat and limb animation tracks."""
import json,pathlib,struct,numpy as np
path=pathlib.Path(__file__).resolve().parents[1]/'dist/models/chestnut-rigged-cat.glb';b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+n]);blob=b[28+n:]
def read(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];stride=v.get('byteStride',np.dtype(dtype).itemsize*components);r=np.ndarray((a['count'],components),dtype=dtype,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(stride,np.dtype(dtype).itemsize)).copy()
 if a.get('normalized') and a['componentType']!=5126:r=r/np.iinfo(r.dtype).max
 return r
skin=doc['skins'][0];assert len(skin['joints'])>=30;assert np.isfinite(read(skin['inverseBindMatrices'])).all()
triangles=0
for m in doc['meshes']:
 for p in m['primitives']:
  attr=p['attributes'];assert {'JOINTS_0','WEIGHTS_0','COLOR_0','TEXCOORD_0'}<=attr.keys();w=read(attr['WEIGHTS_0']);j=read(attr['JOINTS_0']);assert np.isfinite(w).all();assert np.max(abs(w.sum(1)-1))<.002;assert j.max()<len(skin['joints']);triangles+=read(p['indices']).size//3
clips={a['name']:a for a in doc['animations']};assert {'Idle','Walk','Trot','Run','Sit','Meow'}<=clips.keys()
limbs=set()
for channel in clips['Walk']['channels']:
 target=channel['target'];name=doc['nodes'][target['node']]['name'];sampler=clips['Walk']['samplers'][channel['sampler']];times=read(sampler['input']);values=read(sampler['output']);assert np.isfinite(values).all();assert times[-1]>times[0]
 if target['path']=='rotation' and ('Paw' in name or 'Lower' in name) and np.ptp(values,axis=0).max()>.02:limbs.add(name)
assert any('Front' in x for x in limbs) and any('Hind' in x for x in limbs)
print(json.dumps({'triangles':triangles,'joints':len(skin['joints']),'clips':list(clips),'animated_limb_tracks':sorted(limbs),'skin_weights':'passed','coat_vertex_colors':'passed'},ensure_ascii=False))
