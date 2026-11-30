"""Validate the static review asset and its matching image deliverables."""
import json,struct,pathlib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];path=ROOT/'dist/models/round-cat-static.glb';b=path.read_bytes();size=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+size]);blob=b[28+size:]
assert not doc.get('skins') and not doc.get('animations'),'This review stage must stay static'
def read(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];return np.ndarray((a['count'],components),dtype=dtype,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(dtype).itemsize*components),np.dtype(dtype).itemsize)).copy()
triangles=0
for m in doc['meshes']:
 for p in m['primitives']:
  pos=read(p['attributes']['POSITION']);normal=read(p['attributes']['NORMAL']);assert np.isfinite(pos).all() and np.isfinite(normal).all();assert np.max(np.abs(pos))<2;triangles+=read(p['indices']).size//3
assert 30000<triangles<250000
assert all('bufferView' in image and 'uri' not in image for image in doc['images'])
assert not any('Review floor' in n.get('name','') for n in doc['nodes'])
for name in ['hero','front','side','back']:
 image=ROOT/f'dist/cat-review/{name}.png';assert image.stat().st_size>20000
assert (ROOT/'source-assets/round-cat-static.blend').exists()
print(json.dumps({'static':True,'triangles':triangles,'bytes':len(b),'embedded_images':len(doc['images']),'matching_views':['hero','front','side','back'],'studio_excluded':True},ensure_ascii=False))
