import sys,struct,os
from analyze import Dex,instructions
p=os.path.dirname(__file__); d=Dex(os.path.join(p,'original.dex'))
patterns=sys.argv[1:] or ['SRCtrlRootState;->onResume','SRCtrlRootState;->handleWifiStateChanged','SRCtrlRootState;->handleDirectStateChanged','SRCtrlRootState;->startGroupOwner','SRCtrlRootState;->handleGroupCreateFailure','WifiP2pManagerGb;->startGo','WifiP2pManagerFactory;->getInstance']
with open(os.path.join(p,'detail.txt'),'w',encoding='utf8') as f:
 for c in d.classes:
  if not c['class_data_off']: continue
  for idx,flags,off,kind in d.parse_class_data(c['class_data_off'])['methods']:
   s=d.method_full(idx)
   if not off or not any(x in s for x in patterns): continue
   code=d.code_item(off); f.write('\n'+s+' code_off='+hex(off)+' registers='+str(code['registers_size'])+' ins='+str(code['ins_size'])+'\n')
   for pc,op,u in instructions(code):
    info=''
    if (0x6e<=op<=0x72 or 0x74<=op<=0x78): info=d.method_full(u[1])
    elif 0x52<=op<=0x6d: info=d.field_id(u[1])['sig']
    elif op==0x1a: info=repr(d.strings[u[1]])
    elif 0x32<=op<=0x3d: info='target='+hex(pc+struct.unpack('<h',struct.pack('<H',u[1]))[0])
    f.write('%04x op=%02x %-23s %s\n'%(pc,op,' '.join('%04x'%v for v in u),info))
