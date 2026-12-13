#!/usr/bin/env python3
"""package.py <mods dir holding the 9 container files and modinfo.json>: write manifest.json."""
import sys,json,hashlib,xxhash
P=sys.argv[1]+'/'
files=[f'MountInventorySwap-{p}.{x}' for p in ('Windows','WindowsServer','LinuxServer') for x in ('pak','utoc','ucas')]+['modinfo.json']
rd=lambda f:open(P+f,'rb').read()
man={'<xxh128>':{f:xxhash.xxh3_128(rd(f)).hexdigest() for f in files}}
man.update({f:hashlib.md5(rd(f)).hexdigest() for f in files})
open(P+'manifest.json','w').write(json.dumps(man,indent='\t'))
