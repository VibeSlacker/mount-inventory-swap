import sys,struct,shutil,os;sys.path.insert(0,__file__.rsplit("/",1)[0])
from asset import A
from kismet import statements
import dis
src,dst=sys.argv[1:3]
a=A(src)
e=[e for e in a.exports if e['name']=='ShouldMountWhenInteract'][0]
p,mem,sc,st=a.script(e)
# the single "out.Value = <result>" statement
tgt=[s for s in st if dis.dis(a,sc,s[1]).startswith('out.Value = ')]
assert len(tgt)==1
m,off,ln,sz,tok=tgt[0]
# 0F <path of destination> 48 <path Value> 00 <path local>: write into the scratch local instead, so out.Value stays false
s=sc[off:off+ln]
assert ln==35 and s[0]==0x14 and s[1]==0x48 and s[18]==0x00, (ln,s.hex())
new=bytearray(s); new[1:18]=s[18:35]
new=sc[:off]+bytes(new)+sc[off+ln:]
x=bytearray(a.x); at=e['off']+p+8
assert x[at:at+len(sc)]==sc
x[at:at+len(sc)]=new
open(dst+'.uexp','wb').write(x); shutil.copy(src+'.uasset',dst+'.uasset')
for s in statements(new,0): print(' ',s[0],dis.dis(a,new,s[1]))
print('changed bytes:',sum(i!=j for i,j in zip(a.x,x)))
