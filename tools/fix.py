import struct,sys,shutil; sys.path.insert(0,__file__.rsplit('/',1)[0]); sys.path.insert(0,__file__.rsplit('/',1)[0]+'/tool')
from asset import A
from hdr import entry
a=A('rt/out/ConanSandbox/Content/Characters/BaseNPC'); b=A('mod/legacy/ConanSandbox/Content/Characters/BaseNPC')
e=[e for e in a.exports if e['name']=='ShouldMountWhenInteract'][0]
x=a.x[e['off']:e['off']+e['size']]; y=b.x[e['off']:e['off']+e['size']]
z=open('rt/vanilla.chunk','rb').read(); assert z.count(x)==1 and len(x)==len(y)
new=z.replace(x,y); assert len(new)==len(z)
print('bytes changed:',sum(i!=j for i,j in zip(z,new)))
open('rt/raw/chunks/869e5c4f4e94c96900000001','wb').write(new)
van=entry('rt/van.hdr')['imports']; m=entry('rt/my.hdr'); d=m['d']; n=len(van)
assert m['n']==1
cnt,off,sc,so=struct.unpack_from('<IIII',d,m['base']); assert off==16 and sc==0
hdr=d[:28]+struct.pack('<I',16+8*n)+struct.pack('<IIII',n,16,0,so)+struct.pack('<%dQ'%n,*van)+d[28+4+m['storelen']:]
open('rt/raw/chunks/953c07956413af3500000006','wb').write(hdr)
