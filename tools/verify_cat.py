"""Check the refined GLB topology, finite morphs and seamless idle loop."""
import json,struct,pathlib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(path):
 b=path.read_bytes();length=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+length]);blob=b[28+length:]
 def accessor(index):
  a=doc['accessors'][index];components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  result=np.zeros((a['count'],components),dtype=dtype)
  if 'bufferView' in a:
   v=doc['bufferViews'][a['bufferView']];offset=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',np.dtype(dtype).itemsize*components);result=np.ndarray((a['count'],components),dtype=dtype,buffer=blob,offset=offset,strides=(stride,np.dtype(dtype).itemsize)).copy()
  if 'sparse' in a:
   sparse=a['sparse'];i=sparse['indices'];v=doc['bufferViews'][i['bufferView']];ids=np.frombuffer(blob,dtype={5121:'u1',5123:'<u2',5125:'<u4'}[i['componentType']],count=sparse['count'],offset=v.get('byteOffset',0)+i.get('byteOffset',0));s=sparse['values'];v=doc['bufferViews'][s['bufferView']];values=np.frombuffer(blob,dtype=dtype,count=sparse['count']*components,offset=v.get('byteOffset',0)+s.get('byteOffset',0)).reshape(-1,components);result[ids]=values
  return result
 return doc,accessor
old,read_old=load(ROOT/'dist/models/tabby-house-cat.glb');doc,read=load(ROOT/'dist/models/tabby-house-cat-refined.glb')
mesh=doc['meshes'][0];primitive=mesh['primitives'][0];pos=read(primitive['attributes']['POSITION']);assert np.isfinite(pos).all()
triangles=read(primitive['indices']).size//3;assert triangles==read_old(old['meshes'][0]['primitives'][0]['indices']).size//3
names=mesh['extras']['targetNames'];assert len(names)==8
for target in primitive['targets']:
 delta=read(target['POSITION']);assert np.isfinite(delta).all();assert np.max(np.linalg.norm(delta,axis=1))<.15
 # Paw soles should stay planted while the cat breathes and looks around.
 feet=(np.abs(pos[:,0])<.22)&(pos[:,1]<-.72)&(pos[:,2]>.08)&(pos[:,2]<.29)
 assert np.max(np.linalg.norm(delta[feet],axis=1),initial=0)<.02
animation=doc['animations'][0];sampler=animation['samplers'][0];times=read(sampler['input']).ravel();values=read(sampler['output']).reshape(-1,len(names));
if sampler.get('interpolation')=='CUBICSPLINE':values=values.reshape(-1,3,len(names))[:,1,:]
assert abs(times[-1]-times[0]-12)<.01;assert np.allclose(values[0],values[-1],atol=1e-4);assert np.max(values[:,names.index('LookLeft')])>.5;assert np.max(values[:,names.index('TailLeft')])>.5
print(json.dumps({'triangles':triangles,'morph_targets':names,'clip':animation['name'],'duration_seconds':float(times[-1]-times[0]),'loop_seam':'passed','paws_stay_planted':'passed'},ensure_ascii=False))
