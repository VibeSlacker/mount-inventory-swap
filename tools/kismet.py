import struct
class P:
    def __init__(s,b,pos): s.b=b; s.p=pos
    def u8(s): v=s.b[s.p]; s.p+=1; return v
    def i32(s): v=struct.unpack_from('<i',s.b,s.p)[0]; s.p+=4; return v
    def skip(s,n): s.p+=n
def path(r):   # FField path: count + names + owner ; mem 8
    n=r.i32(); r.skip(8*n); r.i32(); return 8
SPANS=[]
def expr(r):
    a0=r.p
    m=_expr(r)
    SPANS.append((a0,r.p,r.b[a0]))
    return m
def _expr(r):
    t=r.u8(); m=1
    if t in (0x00,0x01,0x02,0x48,0x49): m+=path(r)
    elif t==0x0F: m+=path(r); m+=expr(r); m+=expr(r)
    elif t in (0x14,0x5F,0x60,0x43,0x44): m+=expr(r); m+=expr(r)
    elif t in (0x16,0x17,0x27,0x28,0x2A,0x2D,0x25,0x26,0x0B,0x32,0x30,0x15,0x66,0x4D,0x53,0x5A,0x5E,0x50): pass
    elif t==0x19 or t==0x1A:
        m+=expr(r); r.skip(4); m+=4; m+=path(r); m+=expr(r)
    elif t==0x12: m+=expr(r); r.skip(4); m+=4; m+=path(r); m+=expr(r)
    elif t in (0x1C,0x68,0x46):  # final/math/localfinal: ptr, params..., end
        r.skip(4); m+=8
        while r.b[r.p]!=0x16: m+=expr(r)
        r.u8(); m+=1
    elif t in (0x1B,0x45):
        r.skip(8); m+=12
        while r.b[r.p]!=0x16: m+=expr(r)
        r.u8(); m+=1
    elif t==0x1D: r.skip(4); m+=4
    elif t==0x1E: r.skip(4); m+=4
    elif t==0x37: r.skip(8); m+=8
    elif t==0x20: r.skip(4); m+=8
    elif t==0x21: r.skip(8); m+=12
    elif t==0x24 or t==0x2C: r.skip(1); m+=1
    elif t in (0x06,0x4C,0x5B): r.skip(4); m+=4
    elif t==0x07: r.skip(4); m+=4; m+=expr(r)
    elif t in (0x4F,0x4E,0x51): m+=expr(r)
    elif t==0x04: m+=expr(r)
    elif t in (0x2E,0x13,0x52,0x54,0x55): # cast: class ptr then expr  (DynamicCast ptr+expr; MetaCast ptr+expr; CastToInterface kinds: 0x52.. ptr+expr)
        r.skip(4); m+=8; m+=expr(r)
    elif t==0x38: # Cast: conversion byte + expr
        r.skip(1); m+=1; m+=expr(r)
    elif t==0x31: # SetArray: var expr, elements..., EndArray
        m+=expr(r)
        while r.b[r.p]!=0x32: m+=expr(r)
        r.u8(); m+=1
    elif t==0x65:
        m+=path(r); r.skip(4); m+=4
        while r.b[r.p]!=0x66: m+=expr(r)
        r.u8(); m+=1
    elif t==0x23 or t==0x22: r.skip(24); m+=24
    elif t==0x2F:
        r.skip(4); m+=8; r.skip(4); m+=4
        while r.b[r.p]!=0x30: m+=expr(r)
        r.u8(); m+=1
    elif t==0x42 or t==0x64: m+=path(r); m+=expr(r)
    elif t==0x6B: m+=expr(r); m+=expr(r)
    elif t==0x61: r.skip(8); m+=12; m+=expr(r); m+=expr(r)
    elif t in (0x5C,0x62): m+=expr(r); m+=expr(r)
    elif t==0x5D or t==0x67 or t==0x6D: m+=expr(r)
    elif t==0x4B: r.skip(8); m+=12
    elif t==0x63:
        r.skip(4); m+=8
        while r.b[r.p]!=0x16: m+=expr(r)
        r.u8(); m+=1
    elif t==0x69:
        n=struct.unpack_from('<H',r.b,r.p)[0]; r.skip(2); m+=2; r.skip(4); m+=4; m+=expr(r)
        for i in range(n): m+=expr(r); r.skip(4); m+=4; m+=expr(r)
        m+=expr(r)
    elif t==0x29:
        k=r.u8(); m+=1
        if k==4: r.skip(4); m+=8
        for i in range({0:0,1:3,2:1,3:1,4:2}[k]): m+=expr(r)
    elif t==0x1F:
        while r.u8(): m+=1
        m+=1
    else: raise Exception('token %#x at %d'%(t,r.p-1))
    return m
def statements(b,start,memsize=None,maxn=10000):
    r=P(b,start); mem=0; out=[]
    while True:
        a=r.p; tok=b[a]; m=expr(r); out.append((mem,a,r.p-a,m,tok)); mem+=m
        if tok==0x53: break
    return out
