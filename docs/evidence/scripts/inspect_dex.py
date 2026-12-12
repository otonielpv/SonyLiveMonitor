#!/usr/bin/env python
import sys, struct
sys.path.insert(0, r'D:\Project\SonyCamera\analysis_430\ui')
from dexparse import Dex, OPCODE_LEN
# Correct instruction widths in the reusable parser for standard DEX 035.
OPCODE_LEN.update({0x04:1, 0x05:2, 0x06:3, 0x07:1, 0x08:2, 0x09:3,
                   0x1d:1, 0x1e:1, 0x21:1, 0x26:3, 0x52:2})

P = r'D:\Project\SonyCamera\analysis_430\netstack\apk\classes.dex'
d = Dex(P)

def u16(b, p): return struct.unpack_from('<H', b, p)[0]
def u32(b, p): return struct.unpack_from('<I', b, p)[0]

def method_entries():
    for c in d.classes:
        if not c['class_data_off']: continue
        for mi, af, co, kind in d.parse_class_data(c['class_data_off'])['methods']:
            yield c['class'], mi, af, co

def find_class_method(cls, name):
    for c, mi, af, co in method_entries():
        m=d.methods[mi]
        if c==cls and m['name']==name:
            return m, co
    raise KeyError((cls,name))

def fmt_code(cls, name):
    m, co=find_class_method(cls,name)
    print('\n###', m['sig'], 'code_off=',hex(co))
    if not co: return
    code=d.code_item(co); b=code['insns']; n=code['insns_size']; i=0
    while i<n:
        pc,op,w0,ln=next(x for x in d.iter_instructions(code) if x[0]==i)
        vals=[u16(b,2*j) for j in range(i,min(i+ln,n))]
        extra=''
        if op in (0x1a,):
            si=vals[1]; extra=' string='+repr(d.strings[si])
        elif op==0x1b:
            si=vals[1] | (vals[2]<<16); extra=' string='+repr(d.strings[si])
        elif 0x6e<=op<=0x72 or 0x74<=op<=0x78:
            mid=vals[1]; extra=' method='+d.methods[mid]['sig']
        elif 0x52<=op<=0x6d:
            fi=vals[1]; extra=' field='+d.field_id(fi)['sig']
        elif op in (0x22,):
            ti=vals[1]; extra=' type='+d.types[ti]
        elif op in (0x1c,0x1d,0x1e,0x1f,0x20,0x21,0x23):
            if len(vals)>1: extra=' type='+d.types[vals[1]]
        print('%04x: op=%02x units=%s%s' % (i,op,','.join('%04x'%x for x in vals),extra))
        i+=ln

classes = [
('Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;','<init>'),
('Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;','getIpAddress'),
('Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;','startServer'),
('Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;','writeDescription'),
('Lcom/sony/scalar/lib/ssdpdevice/ServerConf;','<init>'),
('Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;','getIpAddress'),
('Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;','runStart'),
('Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;','writeDescription'),
('Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;','<init>'),
('Lcom/sony/imaging/app/srctrl/network/dd/DeviceDescription;','<init>'),
('Lcom/sony/imaging/app/srctrl/network/dd/DeviceDescription;','getDescription'),
('Lcom/sony/imaging/app/srctrl/network/dd/DigitalImagingDeviceInfo;','createDigitalImagingDeviceInfoFile'),
('Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerJb;','checkStationConnected'),
('Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerJb;','startGo'),
('Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerJb;','removeGroup'),
('Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerJb;','setDirectEnabled'),
('Lcom/sony/imaging/app/srctrl/webapi/service/OrbAndroidServiceEx;','onBind'),
('Lcom/sony/imaging/app/srctrl/webapi/service/OrbAndroidServiceEx;','serverShutdown'),
('Lcom/sony/imaging/app/srctrl/SRCtrlRootState;','onResume'),
('Lcom/sony/imaging/app/srctrl/SRCtrlRootState;','handleGroupCreateSuccess'),
('Lcom/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription;','<init>'),
('Lcom/sony/mexi/orb/server/leza/ServerBuilder;','<init>'),
('Lcom/sony/mexi/orb/server/leza/ServerBuilder;','build'),
('Lcom/sony/mexi/orb/server/leza/Server;','<init>'),
('Lcom/sony/mexi/server/jni/HttpServerJni;','open'),
('Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice$2;','run'),
]
for cls,name in classes:
    try: fmt_code(cls,name)
    except Exception as e: print('ERROR',cls,name,e)

print('\n### CALLS to SSDP/P2P constructors and server methods')
terms=['Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;','Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;','Lcom/sony/scalar/lib/ssdpdevice/ServerConf;','Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;','startServer','runStart','startGo','removeGroup','setDirectEnabled','checkStationConnected']
for cls,mi,af,co in method_entries():
    if not co: continue
    m=d.methods[mi]; code=d.code_item(co)
    for pc,op,mid in d.decode_invokes(code):
        if mid >= len(d.methods):
            continue
        sig=d.methods[mid]['sig']
        if any(t in sig for t in terms):
            print(cls, '::', m['name'], 'pc',hex(pc), '->',sig)
