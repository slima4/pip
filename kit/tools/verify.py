"""Check packed textures, pivots, single scene and 2 m grid distances in GLBs."""
from pathlib import Path
import struct,json
paths=sorted((Path(__file__).resolve().parents[1]/'glb').glob('*.glb'))
assert len(paths)==11
for p in paths:
    b=p.read_bytes()
    magic,vers,size,n=struct.unpack_from('<4sIII',b)
    assert size==len(b) and vers==2 and magic==b'glTF'
    g=json.loads(b[20:20+n])
    assert len(g['scenes'])==1 and g['scene']==0
    assert len(g['images'])==1 and 'bufferView' in g['images'][0]
    assert all(s['magFilter']==9728 for s in g['samplers'])
    nodes=g['nodes']
    roots=g['scenes'][0]['nodes']
    if p.stem=='Market_Street':
        assert len(roots)==37 and len(nodes)==39
        tiles=[n['translation'] for n in nodes if n['name'].startswith('LE_Deck')]
        assert sorted(tiles)==sorted([[x,1,z] for x in (-4,-2,0,2) for z in (0,2)]+[[-2,0,z] for z in (6,8)])
    else:
        assert len(roots)==1 and nodes[roots[0]].get('translation',[0]*3)==[0]*3
        if p.stem in ('Wall_Fan','Wall_Door'):
            child=nodes[nodes[roots[0]]['children'][0]]
            assert child['name']=={'Wall_Door':'LE_Door_Hinge','Wall_Fan':'LE_Fan_Rotor'}[p.stem]
    print(p.stem,'OK',len(nodes),'nodes')
