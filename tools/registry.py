# Write an AssetRegistry.bin with no assets, from any cooked mod registry: keep header/name/tag tables, drop entries.
import sys,struct
d=open(sys.argv[1],'rb').read()
m=struct.pack('<I',0x87654321); assert d.count(m)==1
tail=d[-16:]; assert tail==struct.pack('<qii',4,0,0), tail.hex()
open(sys.argv[2],'wb').write(d[:d.index(m)+4]+struct.pack('<i',0)+tail)
