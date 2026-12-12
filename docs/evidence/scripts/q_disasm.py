#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Lightweight DEX method disassembler for evidence gathering."""
import sys, struct
sys.path.insert(0,'.')
from dexparse import Dex, OPCODE_LEN, uleb128, sleb128

dx = Dex('apk/classes.dex')

# mnemonic table
NAMES = {0x00:'nop',0x01:'move',0x02:'move/from16',0x03:'move/16',0x04:'move-wide',0x05:'move-wide/from16',0x06:'move-wide/16',
0x07:'move-object',0x08:'move-object/from16',0x09:'move-object/16',0x0a:'move-result',0x0b:'move-result-wide',0x0c:'move-result-object',
0x0d:'move-exception',0x0e:'return-void',0x0f:'return',0x10:'return-wide',0x11:'return-object',0x12:'const/4',0x13:'const/16',
0x14:'const',0x15:'const/high16',0x16:'const-wide/16',0x17:'const-wide/32',0x18:'const-wide',0x19:'const-wide/high16',
0x1a:'const-string',0x1b:'const-string/jumbo',0x1c:'const-class',0x1d:'monitor-enter',0x1e:'monitor-exit',0x1f:'check-cast',
0x20:'instance-of',0x21:'array-length',0x22:'new-instance',0x23:'new-array',0x24:'filled-new-array',0x25:'filled-new-array/range',
0x26:'fill-array-data',0x27:'throw',0x28:'goto',0x29:'goto/16',0x2a:'goto/32',0x2b:'packed-switch',0x2c:'sparse-switch',
0x2d:'cmpl-float',0x2e:'cmpg-float',0x2f:'cmpl-double',0x30:'cmpg-double',0x31:'cmp-long',
0x32:'if-eq',0x33:'if-ne',0x34:'if-lt',0x35:'if-ge',0x36:'if-gt',0x37:'if-le',0x38:'if-eqz',0x39:'if-nez',0x3a:'if-ltz',
0x3b:'if-gez',0x3c:'if-gtz',0x3d:'if-lez',
0x44:'aget',0x45:'aget-wide',0x46:'aget-object',0x47:'aget-boolean',0x48:'aget-byte',0x49:'aget-char',0x4a:'aget-short',
0x4b:'aput',0x4c:'aput-wide',0x4d:'aput-object',0x4e:'aput-boolean',0x4f:'aput-byte',0x50:'aput-char',0x51:'aput-short',
0x52:'iget',0x53:'iget-wide',0x54:'iget-object',0x55:'iget-boolean',0x56:'iget-byte',0x57:'iget-char',0x58:'iget-short',
0x59:'iput',0x5a:'iput-wide',0x5b:'iput-object',0x5c:'iput-boolean',0x5d:'iput-byte',0x5e:'iput-char',0x5f:'iput-short',
0x60:'sget',0x61:'sget-wide',0x62:'sget-object',0x63:'sget-boolean',0x64:'sget-byte',0x65:'sget-char',0x66:'sget-short',
0x67:'sput',0x68:'sput-wide',0x69:'sput-object',0x6a:'sput-boolean',0x6b:'sput-byte',0x6c:'sput-char',0x6d:'sput-short',
0x6e:'invoke-virtual',0x6f:'invoke-super',0x70:'invoke-direct',0x71:'invoke-static',0x72:'invoke-interface',
0x74:'invoke-virtual/range',0x75:'invoke-super/range',0x76:'invoke-direct/range',0x77:'invoke-static/range',0x78:'invoke-interface/range',
0x7b:'neg-int',0x7c:'not-int',0x7d:'neg-long',0x7e:'not-long',0x7f:'neg-float',0x80:'neg-double',0x81:'int-to-long',
0x82:'int-to-float',0x83:'int-to-double',0x84:'long-to-int',0x85:'long-to-float',0x86:'long-to-double',0x87:'float-to-int',
0x88:'float-to-long',0x89:'float-to-double',0x8a:'double-to-int',0x8b:'double-to-long',0x8c:'double-to-float',0x8d:'int-to-byte',
0x8e:'int-to-char',0x8f:'int-to-short',
0x90:'add-int',0x91:'sub-int',0x92:'mul-int',0x93:'div-int',0x94:'rem-int',0x95:'and-int',0x96:'or-int',0x97:'xor-int',
0x98:'shl-int',0x99:'shr-int',0x9a:'ushr-int',0x9b:'add-long',0x9c:'sub-long',0x9d:'mul-long',0x9e:'div-long',0x9f:'rem-long',
0xa0:'and-long',0xa1:'or-long',0xa2:'xor-long',0xa3:'shl-long',0xa4:'shr-long',0xa5:'ushr-long',0xa6:'add-float',0xa7:'sub-float',
0xa8:'mul-float',0xa9:'div-float',0xaa:'rem-float',0xab:'add-double',0xac:'sub-double',0xad:'mul-double',0xae:'div-double',
0xaf:'rem-double',0xb0:'add-int/2addr',0xb1:'sub-int/2addr',0xb2:'mul-int/2addr',0xb3:'div-int/2addr',0xb4:'rem-int/2addr',
0xb5:'and-int/2addr',0xb6:'or-int/2addr',0xb7:'xor-int/2addr',0xb8:'shl-int/2addr',0xb9:'shr-int/2addr',0xba:'ushr-int/2addr',
0xbb:'add-long/2addr',0xbc:'sub-long/2addr',0xbd:'mul-long/2addr',0xbe:'div-long/2addr',0xbf:'rem-long/2addr',0xc0:'and-long/2addr',
0xc1:'or-long/2addr',0xc2:'xor-long/2addr',0xc3:'shl-long/2addr',0xc4:'shr-long/2addr',0xc5:'ushr-long/2addr',0xc6:'add-float/2addr',
0xc7:'sub-float/2addr',0xc8:'mul-float/2addr',0xc9:'div-float/2addr',0xca:'rem-float/2addr',0xcb:'add-double/2addr',
0xcc:'sub-double/2addr',0xcd:'mul-double/2addr',0xce:'div-double/2addr',0xcf:'rem-double/2addr',
0xd0:'add-int/lit16',0xd1:'rsub-int',0xd2:'mul-int/lit16',0xd3:'div-int/lit16',0xd4:'rem-int/lit16',0xd5:'and-int/lit16',
0xd6:'or-int/lit16',0xd7:'xor-int/lit16',0xd8:'add-int/lit8',0xd9:'rsub-int/lit8',0xda:'mul-int/lit8',0xdb:'div-int/lit8',
0xdc:'rem-int/lit8',0xdd:'and-int/lit8',0xde:'or-int/lit8',0xdf:'xor-int/lit8',0xe0:'shl-int/lit8',0xe1:'shr-int/lit8',
0xe2:'ushr-int/lit8',0xfa:'invoke-polymorphic',0xfb:'invoke-polymorphic/range',0xfc:'invoke-custom',0xfd:'invoke-custom/range',
0xfe:'const-method-handle',0xff:'const-method-type'}

def decode_operands(op, units):
    # units: list of 16-bit values for this instruction (len=OPCODE_LEN)
    s=''
    # returns string of operands + optional note
    if op==0x1a:  # const-string vAA, string@BBBB
        reg=(units[0]>>8)&0xff; sidx=units[1]
        return 'v%d, "%s"'%(reg, dx.strings[sidx] if sidx<len(dx.strings) else sidx)
    if op==0x1b:
        reg=(units[0]>>8)&0xff; sidx=units[1]|(units[2]<<16)
        return 'v%d, "%s"'%(reg, dx.strings[sidx] if sidx<len(dx.strings) else sidx)
    if op in (0x6e,0x6f,0x70,0x71,0x72):
        cnt=(units[0]>>12)&0xf; midx=units[1]
        return '%s'%(dx.methods[midx]['sig'] if midx<len(dx.methods) else midx)
    if op in (0x74,0x75,0x76,0x77,0x78):
        midx=units[1]
        return '%s'%(dx.methods[midx]['sig'] if midx<len(dx.methods) else midx)
    if op in (0x52,0x53,0x54,0x55,0x56,0x57,0x58,0x59,0x5a,0x5b,0x5c,0x5d,0x5e,0x5f,0x60,0x61,0x62,0x63,0x64,0x65,0x66,0x67,0x68,0x69,0x6a,0x6b,0x6c,0x6d):
        reg=(units[0]>>8)&0xff; fidx=units[1]
        try: return 'v%d, %s'%(reg, dx.field_id(fidx)['sig'])
        except: return 'v%d, field@%d'%(reg,fidx)
    if op==0x1c:  # const-class
        reg=(units[0]>>8)&0xff; tidx=units[1]
        return 'v%d, %s'%(reg, dx.type_name(tidx))
    if op==0x22:  # new-instance
        reg=(units[0]>>8)&0xff; tidx=units[1]
        return 'v%d, %s'%(reg, dx.type_name(tidx))
    if op==0x12:  # const/4
        reg=(units[0]>>8)&0xf; lit=units[0]&0xf; lit = lit-16 if lit>=8 else lit
        return 'v%d, #%d'%(reg,lit)
    if op==0x13:
        reg=(units[0]>>8)&0xff; lit=units[1]; lit=lit-0x10000 if lit>=0x8000 else lit
        return 'v%d, #%d'%(reg,lit)
    if op==0x14:
        reg=(units[0]>>8)&0xff; lit=units[1]|(units[2]<<16)
        return 'v%d, #%d'%(reg,lit)
    if op==0x15:
        reg=(units[0]>>8)&0xff; lit=units[1]<<16
        return 'v%d, #0x%x'%(reg,lit)
    if op==0x28:  # goto 10t
        off=units[0]>>8; off=off-256 if off>=128 else off
        return '-> %+d'%off
    if op==0x29:  # goto/16
        off=units[1]; off=off-0x10000 if off>=0x8000 else off
        return '-> %+d'%off
    if op in (0x32,0x33,0x34,0x35,0x36,0x37):  # if-test 22t
        a=(units[0]>>8)&0xf; b=(units[0]>>12)&0xf; off=units[1]; off=off-0x10000 if off>=0x8000 else off
        return 'v%d, v%d, -> %+d'%(a,b,off)
    if op in (0x38,0x39,0x3a,0x3b,0x3c,0x3d):  # if-testz 21t
        a=(units[0]>>8)&0xff; off=units[1]; off=off-0x10000 if off>=0x8000 else off
        return 'v%d, -> %+d'%(a,off)
    if op in (0x2b,0x2c):  # switch 31t
        off=units[1]|(units[2]<<16)
        return 'payload@%d'%off
    return ''
    return '?'


def disasm(sig):
    # find method idx by sig
    midx=None
    for i,m in enumerate(dx.methods):
        if m['sig']==sig:
            midx=i; break
    if midx is None:
        print("not found", sig); return
    # find code off
    codeoff=None
    for c in dx.classes:
        if c['class_data_off']:
            cd=dx.parse_class_data(c['class_data_off'])
            for (mi,afl,co,kind) in cd['methods']:
                if mi==midx and co!=0:
                    codeoff=co; break
            if codeoff: break
    if not codeoff:
        print("no code"); return
    code=dx.code_item(codeoff)
    insns=code['insns']; n=code['insns_size']
    print("SIG:",sig)
    print("registers=%d ins=%d outs=%d units=%d"%(code['registers_size'],code['ins_size'],code['outs_size'],n))
    # collect switch payloads
    i=0
    while i<n:
        w0=struct.unpack_from('<H',insns,i*2)[0]
        op=w0&0xff
        ln=OPCODE_LEN.get(op,1)
        units=[struct.unpack_from('<H',insns,(i+k)*2)[0] for k in range(ln) if i+k<n]
        # branch target absolute = i + off
        extra=decode_operands(op,units)
        tgt=''
        if op in (0x28,0x29,0x2a):
            if op==0x28: off=units[0]>>8; off=off-256 if off>=128 else off
            elif op==0x29: off=units[1]; off=off-0x10000 if off>=0x8000 else off
            else: off=units[1]|(units[2]<<16); off=off-0x100000000 if off>=0x80000000 else off
            tgt=' (abs %d)'%(i+off)
        elif op in (0x32,0x33,0x34,0x35,0x36,0x37,0x38,0x39,0x3a,0x3b,0x3c,0x3d):
            off=units[1]; off=off-0x10000 if off>=0x8000 else off
            tgt=' (abs %d)'%(i+off)
        print("%5d: %-22s %s%s"%(i,NAMES.get(op,'op%02x'%op),extra,tgt))
        i+=ln
    # dump payloads
    print("--- switch payloads ---")
    i=0
    payloads={}
    while i<n:
        w0=struct.unpack_from('<H',insns,i*2)[0]
        if w0==0x0100:  # packed-switch payload
            size=struct.unpack_from('<H',insns,(i+1)*2)[0]
            first=struct.unpack_from('<i',insns,(i+2)*2)[0]
            targets=[struct.unpack_from('<i',insns,(i+4+k)*2)[0] for k in range(size)]
            print("packed-switch @%d size=%d first=%d"%(i,size,first))
            for k,t in enumerate(targets):
                print("    case %d -> abs %d"%(first+k, i+t))
            i+=size+4
        elif w0==0x0200:  # sparse-switch payload
            size=struct.unpack_from('<H',insns,(i+1)*2)[0]
            keys=[struct.unpack_from('<i',insns,(i+2+2*k)*2)[0] for k in range(size)]
            targets=[struct.unpack_from('<i',insns,(i+2+2*size+2*k)*2)[0] for k in range(size)]
            print("sparse-switch @%d size=%d"%(i,size))
            for k in range(size):
                print("    case %d -> abs %d"%(keys[k], i+targets[k]))
            i+=2+4*size
        else:
            i+=OPCODE_LEN.get(w0&0xff,1)

if __name__=='__main__':
    for s in sys.argv[1:]:
        disasm(s)
        print()
