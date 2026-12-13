import struct,sys
from kismet import statements
class A:
    def __init__(s,base):
        h=s.h=open(base+'.uasset','rb').read(); s.x=open(base+'.uexp','rb').read()
        p=48; n=struct.unpack_from('<i',h,p)[0]; p+=4+20*n
        l=struct.unpack_from('<i',h,p)[0]; p+=4+l
        v=struct.unpack_from('<24i',h,p); s.sum=(p,v)
        s.nc,s.no=v[1],v[2]
        q=s.no; s.names=[]
        for _ in range(s.nc):
            l=struct.unpack_from('<i',h,q)[0]; q+=4
            if l<0: s.names.append(h[q:q-2*l-2].decode('utf-16le')); q+=-2*l
            else: s.names.append(h[q:q+l-1].decode('latin1')); q+=l
            q+=4
        ec,eo,ic,io=v[7],v[8],v[9],v[10]
        nm=lambda o: s.nm(o)
        s.imports=[]
        for i in range(ic):
            q=io+32*i; s.imports.append((s.nm(q+20), struct.unpack_from('<i',h,q+16)[0]))
        s.exports=[]
        for i in range(ec):
            q=eo+112*i; cls,sup,tpl,outer=struct.unpack_from('<4i',h,q)
            size,off=struct.unpack_from('<qq',h,q+28)
            s.exports.append(dict(name=s.nm(q+16),cls=cls,outer=outer,size=size,off=off-len(h)))
    def nm(s,q):
        i,n=struct.unpack_from('<ii',s.h,q); return s.names[i]+(f'_{n-1}' if n else '')
    def obj(s,i):
        if i>0: return s.exports[i-1]['name']
        if i<0: return s.imports[-i-1][0]
        return 'None'
    def script(s,e):
        d=s.x[e['off']:e['off']+e['size']]
        for p in range(len(d)-8):
            mem,disk=struct.unpack_from('<ii',d,p)
            if 0<disk<=len(d)-p-8 and 0<mem<disk*4 and d[p+8+disk-1]==0x53:
                try:
                    st=statements(d[p+8:p+8+disk],0)
                    if sum(x[3] for x in st)==mem and st[-1][1]+st[-1][2]==disk: return p,mem,d[p+8:p+8+disk],st
                except Exception: pass
