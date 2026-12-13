#!/usr/bin/env python3
"""Build the mod's container for one platform from that platform's own game files.
build.py <Paks dir> <platform> <work dir> <out dir>    platform: Windows | WindowsServer | LinuxServer
<work dir> holds retoc.exe (UE5.8 fork) and oo2core_9_win64.dll. Takes the original zen chunk, changes only
ShouldMountWhenInteract, copies the original import list into the container header, and verifies the result."""
import sys,os,re,struct,shutil,subprocess,json,shlex
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from asset import A
import dis
paks,plat,work,out=map(os.path.abspath,(sys.argv[1],'.',sys.argv[3],sys.argv[4])); plat=sys.argv[2]
NPC='/Content/Characters/BaseNPC.uasset'; CHUNK='869e5c4f4e94c96900000001'; PID=7622786908361105030
def retoc(*a,p=paks):
    r=subprocess.run(['bash',HERE+'/box.sh',*a],env=dict(os.environ,WORK=work,PAKS=p),capture_output=True,text=True)
    if r.returncode: sys.exit('retoc %s failed: %s'%(a[0],r.stderr[-800:]))
    return r.stdout
def w(*p): return os.path.join(work,plat,*p)
def z(*p): return 'Z:\\work\\'+plat+'\\'+'\\'.join(p)
shutil.rmtree(w(),ignore_errors=True); os.makedirs(w('raw','chunks')); os.makedirs(out,exist_ok=True)
# 1. original asset in legacy form (to find the function), and its raw chunk
retoc('to-legacy','Z:\\paks',z('orig'),'--no-shaders','-f','/Characters/BaseNPC')
base=w('orig','ConanSandbox','Content','Characters','BaseNPC')
for n in sorted(os.listdir(paks)):
    if not n.endswith('.utoc') or n=='global.utoc': continue
    ls=retoc('list','Z:\\paks\\'+n,'--path')
    if NPC in ls: break
else: sys.exit('BaseNPC not found')
hdr_id=[l.split()[1] for l in ls.splitlines() if 'ContainerHeader' in l][0]
retoc('get','Z:\\paks\\'+n,CHUNK,z('vanilla.chunk')); retoc('get','Z:\\paks\\'+n,hdr_id,z('vanilla.hdr'))
# 2. the change: store the result in a scratch local instead of the return value, so it stays false
a=A(base); e=[e for e in a.exports if e['name']=='ShouldMountWhenInteract'][0]
p,mem,sc,st=a.script(e)
m,off,ln,sz,tok=[s for s in st if dis.dis(a,sc,s[1]).startswith('out.Value = ')][0]
s=sc[off:off+ln]; assert ln==35 and s[0]==0x14 and s[1]==0x48 and s[18]==0x00, s.hex()
new=bytearray(s); new[1:18]=s[18:35]
old_fn=a.x[e['off']:e['off']+e['size']]; assert old_fn.count(s)==1
van=open(w('vanilla.chunk'),'rb').read(); assert van.count(old_fn)==1
patched=van.replace(old_fn,old_fn.replace(s,bytes(new)))
assert len(patched)==len(van)
# 3. container header: one package, with the original's imported package list
d=open(w('vanilla.hdr'),'rb').read()
cnt=struct.unpack_from('<I',d,16)[0]; ids=struct.unpack_from('<%dQ'%cnt,d,20); i=ids.index(PID)
q=20+8*cnt+4+16*i; nimp,o,nsh,_=struct.unpack_from('<IIII',d,q); assert nsh==0
imps=d[q+o:q+o+8*nimp]
t=open(HERE+'/header.bin','rb').read()   # header of a one-package container written by retoc to-zen
L=struct.unpack_from('<I',t,28)[0]; so=struct.unpack_from('<I',t,44)[0]
hdr=t[:28]+struct.pack('<IIIII',16+len(imps),nimp,16,0,so)+imps+t[32+L:]
open(w('raw','chunks',CHUNK),'wb').write(patched)
open(w('raw','chunks','953c07956413af3500000006'),'wb').write(hdr)
json.dump({"chunk_paths":{CHUNK:"../../../ConanSandbox"+NPC},"version":"ReplaceIoChunkHashWithIoHash","mount_point":"../../../"},open(w('raw','manifest.json'),'w'))
name='MountInventorySwap-'+plat
def pack(): retoc('pack-raw',z('raw'),z(name+'.utoc'),'--container-name',name)
pack()
# the header chunk must carry this container's own id, which retoc derives from the name (utoc offset 56)
cid=open(w(name+'.utoc'),'rb').read()[56:64]
os.remove(w('raw','chunks','953c07956413af3500000006'))
open(w('raw','chunks',cid.hex()+'00000006'),'wb').write(hdr[:8]+cid+hdr[16:])
pack()
subprocess.run([sys.executable,'-I',HERE+'/pad.py',w(name+'.utoc'),w(name+'.ucas')],check=True)
# 4. check: verify the container and read the asset back
assert cid.hex()+'00000006' in retoc('list',z(name+'.utoc'))
retoc('verify',z(name+'.utoc'))
retoc('get',z(name+'.utoc'),CHUNK,z('back.chunk'))
back=open(w('back.chunk'),'rb').read()
print(plat,'from',n,'imports',nimp,'bytes changed',sum(x!=y for x,y in zip(back,van)),'size same',len(back)==len(van))
for x in ('utoc','ucas'): shutil.copy(w(name+'.'+x),out)
