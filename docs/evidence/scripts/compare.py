import os,sys
from analyze import Dex,instructions
p=os.path.dirname(__file__)
patterns=['SRCtrlRootState;->onResume','SRCtrlRootState;->handleWifiStateChanged','SRCtrlRootState;->handleDirectStateChanged','SRCtrlRootState;->handleEvent','SRCtrlRootState;->handleGroupCreateFailure','SRCtrlRootState;->startGroupOwner','WifiP2pManagerGb;->startGo','WifiP2pManagerJb;->startGo','RestartingState;->handleGroupTerminate']
def load(n):
 d=Dex(os.path.join(p,n+'.dex')); methods={}
 for c in d.classes:
  if not c['class_data_off']:continue
  for idx,flags,off,_ in d.parse_class_data(c['class_data_off'])['methods']:
   sig=d.method_full(idx)
   if not off or not any(x in sig for x in patterns):continue
   arr=[]
   for pc,op,u in instructions(d.code_item(off)):
    v=list(u); ref=''
    if 0x6e<=op<=0x72 or 0x74<=op<=0x78: ref=d.method_full(v[1]);v[1]=0
    elif 0x52<=op<=0x6d:ref=d.field_id(v[1])['sig'];v[1]=0
    elif op==0x1a:ref=d.strings[v[1]];v[1]=0
    elif op in (0x1c,0x1f,0x20,0x22,0x23,0x24,0x25):ref=d.types[v[1]];v[1]=0
    arr.append((pc,tuple(v),ref))
   methods[sig]=arr
 return methods
a,b=load('original'),load('patched')
with open(os.path.join(p,'comparison.txt'),'w',encoding='utf8') as f:
 for k in sorted(set(a)|set(b)):
  x,y=a.get(k),b.get(k); f.write(k+' '+('equivalent normalized instructions' if x==y else 'DIFF')+'\n')
  if x!=y:
   for i in range(max(len(x or []),len(y or []))):
    u=x[i] if x and i<len(x) else None; v=y[i] if y and i<len(y) else None
    if u!=v:f.write('  %r vs %r\n'%(u,v))
