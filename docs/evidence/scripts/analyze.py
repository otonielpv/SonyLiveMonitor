import sys, zipfile, struct, os, collections, hashlib
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ui')))
from dexparse import Dex, OPCODE_LEN
# Correct standard DEX instruction widths.
for op in (0x04,0x07,0x1d,0x1e,0x21): OPCODE_LEN[op]=1
for op in (0x02,0x05,0x08,0x1a,0x1c,0x1f,0x20,0x22,0x23,0x29,0x52): OPCODE_LEN[op]=2
for op in (0x03,0x06,0x09,0x14,0x17,0x24,0x25,0x26,0x2a,0x2b,0x2c): OPCODE_LEN[op]=3
OPCODE_LEN[0x18]=5
for op in range(0x44,0x6e): OPCODE_LEN[op]=2

def instructions(code):
    b=code['insns']; n=code['insns_size']; p=0
    while p<n:
        w=struct.unpack_from('<H',b,p*2)[0]; op=w&255
        if w==0x100: length=4+struct.unpack_from('<H',b,(p+1)*2)[0]*2
        elif w==0x200: length=2+struct.unpack_from('<H',b,(p+1)*2)[0]*4
        elif w==0x300:
            width=struct.unpack_from('<H',b,(p+1)*2)[0]; size=struct.unpack_from('<I',b,(p+2)*2)[0]; length=4+(width*size+1)//2
        else: length=OPCODE_LEN.get(op,1)
        if p+length>n: raise ValueError((p,n,w,length))
        units=struct.unpack_from('<'+'H'*length,b,p*2)
        yield p,op,units
        p+=length

def run(label,path):
    out=os.path.dirname(__file__)
    with zipfile.ZipFile(path) as z:
        print(label,'dex files',[x for x in z.namelist() if x.endswith('.dex')])
        data=z.read('classes.dex')
    dexpath=os.path.join(out,label+'.dex'); open(dexpath,'wb').write(data)
    d=Dex(dexpath); defs={}; calls=collections.defaultdict(list); rev=collections.defaultdict(list)
    for c in d.classes:
        if not c['class_data_off']: continue
        for idx,flags,off,kind in d.parse_class_data(c['class_data_off'])['methods']:
            if not off: continue
            code=d.code_item(off); sig=d.method_full(idx); defs[sig]=(code,off)
            for pc,op,u in instructions(code):
                if 0x6e<=op<=0x72 or 0x74<=op<=0x78:
                    callee=d.method_full(u[1]); calls[sig].append((pc,callee)); rev[callee].append((sig,pc))
    targets=[s for s in rev if 'Lcom/sony/wifi/direct/DirectManager;' in s or 'startGo' in s or 'startGroupOwner' in s]
    print('\n',label,'targets',len(targets))
    for t in targets:
        print('TARGET',t)
        for s,pc in rev[t]: print(' ',hex(pc),s)
    with open(os.path.join(out,label+'_edges.txt'),'w',encoding='utf8') as f:
        for s in sorted(calls):
            for pc,t in calls[s]: f.write('%s @%04x -> %s\n'%(s,pc,t))
    with open(os.path.join(out,label+'_methods.txt'),'w',encoding='utf8') as f:
        for s,(code,off) in sorted(defs.items()):
            f.write('%s code_off=%08x sha256=%s\n'%(s,off,hashlib.sha256(code['insns']).hexdigest()))
    return d,defs,calls,rev

if __name__=='__main__':
    base='D:/Project/SonyCamera/SonyLiveMonitor/camera-patches/'
    for label,name in [('original','SmartRemote-a6000-original-v4.30.apk'),('patched','SonyLiveMonitor-a6000-avcontent.apk')]: run(label,base+name)
