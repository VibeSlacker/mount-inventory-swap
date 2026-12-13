import struct
PID=7622786908361105030
def entry(f):
    d=open(f,'rb').read()
    n=struct.unpack_from('<I',d,16)[0]; ids=struct.unpack_from('<%dQ'%n,d,20); i=ids.index(PID)
    p=20+8*n; L=struct.unpack_from('<I',d,p)[0]; base=p+4+16*i
    c,o,sc,so=struct.unpack_from('<IIII',d,base)
    imp=list(struct.unpack_from('<%dQ'%c,d,base+o)) if c else []
    return dict(n=n,i=i,storelen=L,imports=imp,shaders=sc,rest=len(d)-p-4-L,d=d,base=base,off=o)
