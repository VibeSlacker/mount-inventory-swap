# The game reads each block rounded up to 16 bytes; retoc pack-raw leaves the last one short. Pad the .ucas.
import struct,sys
utoc,ucas=sys.argv[1:3]
t=open(utoc,'rb').read(); n=struct.unpack_from('<I',t,24)[0]; nblk=struct.unpack_from('<I',t,28)[0]
size=struct.unpack_from('<I',t,20)[0]
# block table: 12 bytes each, after ids, offset/lengths and hash seeds
def blocks(start): return [(int.from_bytes(t[start+12*i:start+12*i+5],'little'), int.from_bytes(t[start+12*i+5:start+12*i+8],'little')) for i in range(nblk)]
L=len(open(ucas,'rb').read())
cand=[b for s in range(144,len(t)-12*nblk+1) for b in [blocks(s)] if b[0][0]==0 and all(o+c<=L and c>0 for o,c in b) and max(o+c for o,c in b)==L]
assert cand and all(c==cand[0] for c in cand), len(cand)
need=max(o+(c+15)//16*16 for o,c in cand[0])
print('blocks',cand[0],'file',L,'needs',need)
if need>L: open(ucas,'ab').write(b'\0'*(need-L))
