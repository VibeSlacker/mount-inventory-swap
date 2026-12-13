import sys,struct
sys.path.insert(0, __file__.rsplit("/",1)[0])
from asset import A
# pretty-printer over kismet tokens
def dis(a,b,p):
    def i32():
        nonlocal p; v=struct.unpack_from('<i',b,p)[0]; p+=4; return v
    def name():
        nonlocal p; i,n=struct.unpack_from('<ii',b,p); p+=8; return a.names[i] if 0<=i<len(a.names) else '?'
    def fpath():
        n=i32(); l=[name() for _ in range(n)]; i32(); return '.'.join(l) or '-'
    def ptr(): return a.obj(i32())
    def E():
        nonlocal p
        t=b[p]; p+=1
        def until(end):
            nonlocal p
            l=[]
            while b[p]!=end: l.append(E())
            p+=1; return ', '.join(l)
        if t in (0,1,2,0x48,0x49): return {0:'',1:'self.',2:'def.',0x48:'out.',0x49:''}[t]+fpath()
        if t==0x0F: f=fpath(); x=E(); y=E(); return f'{x} = {y}'
        if t in (0x14,0x5F,0x60,0x43,0x44): x=E(); return f'{x} = {E()}'
        if t==0x16: return ')'
        if t==0x17: return 'Self'
        if t==0x27: return 'true'
        if t==0x28: return 'false'
        if t==0x2A: return 'NoObject'
        if t==0x2D: return 'NoInterface'
        if t==0x25: return '0'
        if t==0x26: return '1'
        if t==0x0B: return 'Nothing'
        if t==0x53: return 'END'
        if t==0x51: return E()
        if t in (0x19,0x1A,0x12): o=E(); i32(); fpath(); return f'{o}{"?" if t==0x1A else ""}->{E()}'
        if t in (0x1C,0x68,0x46): f=ptr(); return f'{f}({until(0x16)})'
        if t in (0x1B,0x45): f=name(); return f'{f}({until(0x16)})'
        if t==0x1D: return str(i32())
        if t==0x1E: v=struct.unpack_from('<f',b,p)[0]; p+=4; return str(v)
        if t==0x37: v=struct.unpack_from('<d',b,p)[0]; p+=8; return str(v)
        if t==0x20: return 'obj:'+ptr()
        if t==0x21: return "n'"+name()+"'"
        if t in (0x24,0x2C): p+=1; return str(b[p-1])
        if t==0x5B: return f'skip:{i32()}'
        if t==0x06: return f'JUMP {i32()}'
        if t==0x4C: return f'PUSH {i32()}'
        if t==0x07: o=i32(); return f'IFNOT({E()}) JUMP {o}'
        if t==0x4F: return f'POPIFNOT({E()})'
        if t==0x4D: return 'POP'
        if t==0x04: return f'return {E()}'
        if t==0x4E: return f'JUMPTO({E()})'
        if t in (0x2E,0x13,0x52,0x54,0x55): c=ptr(); return f'cast<{c}>({E()})'
        if t==0x38: p+=1; return f'conv({E()})'
        if t==0x42 or t==0x64: f=fpath(); return f'{E()}.{f}'
        if t==0x6B: x=E(); return f'{x}[{E()}]'
        if t==0x61: n=name(); d=E(); return f'bind({n},{d},{E()})'
        if t==0x5C: x=E(); return f'{x} += {E()}'
        if t==0x62: x=E(); return f'{x} -= {E()}'
        if t in (0x5D,0x67,0x6D): return f'op{t:x}({E()})'
        if t==0x4B: return "d'"+name()+"'"
        if t==0x63: f=ptr(); return f'broadcast {f}({until(0x16)})'
        if t==0x4E: return f'JUMPTO({E()})'
        if t==0x69:
            n=struct.unpack_from('<H',b,p)[0]; p+=2; i32(); x=E(); c=[]
            for _ in range(n): k=E(); i32(); c.append(f'{k}:{E()}')
            return f'switch({x})[{"; ".join(c)}; default {E()}]'
        if t==0x65: fpath(); i32(); return f'[{until(0x66)}]'
        if t==0x2F: f=ptr(); i32(); return f'{f}{{{until(0x30)}}}'
        if t in (0x22,0x23): p+=24; return 'vec/rot'
        if t==0x29:
            k=b[p]; p+=1
            if k==4: ptr()
            return 'text('+', '.join(E() for i in range({0:0,1:3,2:1,3:1,4:2}[k]))+')'
        if t==0x1F:
            s=p
            while b[p]: p+=1
            p+=1; return repr(b[s:p-1])
        if t==0x31: v=E(); return f'{v}=[{until(0x32)}]'
        raise Exception('tok %#x'%t)
    return E()
if __name__=='__main__':
    a=A(sys.argv[1])
    for e in a.exports:
        if a.obj(e['cls'])!='Function': continue
        r=a.script(e)
        if not r: continue
        p,mem,sc,st=r
        if len(sys.argv)>2 and e['name'] not in sys.argv[2:]: continue
        print('==',e['name'],len(sc))
        for m,off,ln,sz,tok in st:
            try: print(' ',m,dis(a,sc,off))
            except Exception as ex: print(' ',m,'??',ex)
