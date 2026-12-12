#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Minimal pure-Python DEX parser for static analysis (no external deps)."""
import struct, sys, json

def uleb128(data, off):
    result = 0; shift = 0
    while True:
        b = data[off]; off += 1
        result |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return result, off

def sleb128(data, off):
    result = 0; shift = 0
    while True:
        b = data[off]; off += 1
        result |= (b & 0x7f) << shift
        shift += 7
        if not (b & 0x80):
            if b & 0x40:
                result |= -(1 << shift)
            break
    return result, off

def decode_mutf8(b):
    # modified UTF-8
    out = []
    i = 0; n = len(b)
    while i < n:
        c = b[i]
        if c < 0x80:
            out.append(c); i += 1
        elif (c & 0xe0) == 0xc0:
            if i+1 < n:
                c2 = b[i+1]
                out.append(((c & 0x1f) << 6) | (c2 & 0x3f))
            i += 2
        elif (c & 0xf0) == 0xe0:
            if i+2 < n:
                c2 = b[i+1]; c3 = b[i+2]
                out.append(((c & 0x0f) << 12) | ((c2 & 0x3f) << 6) | (c3 & 0x3f))
            i += 3
        else:
            i += 1
    # combine surrogates
    res = []
    j = 0
    while j < len(out):
        v = out[j]
        if 0xD800 <= v <= 0xDBFF and j+1 < len(out) and 0xDC00 <= out[j+1] <= 0xDFFF:
            code = 0x10000 + ((v - 0xD800) << 10) + (out[j+1] - 0xDC00)
            res.append(chr(code)); j += 2
        else:
            res.append(chr(v)); j += 1
    return ''.join(res)

class Dex:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.data = f.read()
        d = self.data
        assert d[:4] == b'dex\n', 'not a dex'
        (self.checksum,) = struct.unpack_from('<I', d, 8)
        self.sha1 = d[12:32]
        (self.file_size,) = struct.unpack_from('<I', d, 32)
        (self.header_size,) = struct.unpack_from('<I', d, 36)
        (self.endian_tag,) = struct.unpack_from('<I', d, 40)
        (self.link_size,) = struct.unpack_from('<I', d, 44)
        (self.link_off,) = struct.unpack_from('<I', d, 48)
        (self.map_off,) = struct.unpack_from('<I', d, 52)
        (self.string_ids_size, self.string_ids_off) = struct.unpack_from('<II', d, 56)
        (self.type_ids_size, self.type_ids_off) = struct.unpack_from('<II', d, 64)
        (self.proto_ids_size, self.proto_ids_off) = struct.unpack_from('<II', d, 72)
        (self.field_ids_size, self.field_ids_off) = struct.unpack_from('<II', d, 80)
        (self.method_ids_size, self.method_ids_off,
         self.class_defs_size, self.class_defs_off,
         self.data_size, self.data_off) = struct.unpack_from('<IIIIII', d, 88)
        self._strings = None
        self._types = None
        self._methods = None
        self._fields = None
        self._classes = None

    def u32(self, off):
        return struct.unpack_from('<I', self.data, off)[0]
    def u16(self, off):
        return struct.unpack_from('<H', self.data, off)[0]

    def string(self, idx):
        off = self.u32(self.string_ids_off + idx*4)
        ln, p = uleb128(self.data, off)
        end = p
        while self.data[end] != 0:
            end += 1
        return decode_mutf8(self.data[p:end])

    @property
    def strings(self):
        if self._strings is None:
            self._strings = [self.string(i) for i in range(self.string_ids_size)]
        return self._strings

    def type_name(self, idx):
        # idx may be NO_INDEX (0xffffffff)
        if idx == 0xffffffff: return None
        return self.string(self.u32(self.type_ids_off + idx*4))

    @property
    def types(self):
        if self._types is None:
            self._types = [self.type_name(i) for i in range(self.type_ids_size)]
        return self._types

    def type_list(self, off):
        if off == 0: return []
        size = self.u32(off)
        res = []
        p = off + 4
        for i in range(size):
            res.append(self.type_name(self.u16(p + i*2)))
        return res

    def proto(self, idx):
        off = self.proto_ids_off + idx*12
        shorty_idx = self.u32(off)
        return_type = self.u32(off+4)
        params_off = self.u32(off+8)
        return (self.type_name(return_type), self.type_list(params_off))

    def method_id(self, idx):
        off = self.method_ids_off + idx*8
        class_idx = self.u16(off)
        proto_idx = self.u16(off+2)
        name_idx = self.u32(off+4)
        ret, params = self.proto(proto_idx)
        cls = self.type_name(class_idx)
        ps = ','.join(p for p in params if p)
        return {
            'idx': idx,
            'class': cls,
            'name': self.string(name_idx),
            'ret': ret,
            'params': params,
            'sig': '%s->%s(%s)%s' % (cls, self.string(name_idx), ps, ret)
        }

    @property
    def methods(self):
        if self._methods is None:
            self._methods = [self.method_id(i) for i in range(self.method_ids_size)]
        return self._methods

    def method_full(self, idx):
        m = self.methods[idx]
        return m['sig']

    def field_id(self, idx):
        off = self.field_ids_off + idx*8
        class_idx = self.u16(off); type_idx = self.u16(off+2); name_idx = self.u32(off+4)
        return {'class': self.type_name(class_idx), 'type': self.type_name(type_idx),
                'name': self.string(name_idx),
                'sig': '%s->%s:%s' % (self.type_name(class_idx), self.string(name_idx), self.type_name(type_idx))}

    def class_def(self, idx):
        off = self.class_defs_off + idx*32
        (class_idx, access_flags, superclass_idx, interfaces_off,
         source_file_idx, annotations_off, class_data_off, static_values_off) = struct.unpack_from('<IIIIIIII', self.data, off)
        return {
            'class': self.type_name(class_idx),
            'access': access_flags,
            'super': self.type_name(superclass_idx),
            'interfaces': self.type_list(interfaces_off),
            'source': self.string(source_file_idx) if source_file_idx != 0xffffffff else None,
            'class_data_off': class_data_off,
        }

    @property
    def classes(self):
        if self._classes is None:
            self._classes = [self.class_def(i) for i in range(self.class_defs_size)]
        return self._classes

    def parse_class_data(self, off):
        d = self.data
        sf, off = uleb128(d, off)
        inf, off = uleb128(d, off)
        dm, off = uleb128(d, off)
        vm, off = uleb128(d, off)
        static_fields = []
        idx = 0
        for _ in range(sf):
            diff, off = uleb128(d, off); idx += diff
            afl, off = uleb128(d, off)
            static_fields.append((idx, afl))
        inst_fields = []
        idx = 0
        for _ in range(inf):
            diff, off = uleb128(d, off); idx += diff
            afl, off = uleb128(d, off)
            inst_fields.append((idx, afl))
        methods = []  # (method_idx, access_flags, code_off, kind)
        idx = 0
        for _ in range(dm):
            diff, off = uleb128(d, off); idx += diff
            afl, off = uleb128(d, off)
            code_off, off = uleb128(d, off)
            methods.append((idx, afl, code_off, 'direct'))
        idx = 0
        for _ in range(vm):
            diff, off = uleb128(d, off); idx += diff
            afl, off = uleb128(d, off)
            code_off, off = uleb128(d, off)
            methods.append((idx, afl, code_off, 'virtual'))
        return {'static_fields': static_fields, 'instance_fields': inst_fields, 'methods': methods}

    def code_item(self, off):
        d = self.data
        registers_size, ins_size, outs_size, tries_size = struct.unpack_from('<HHHH', d, off)
        debug_info_off = self.u32(off+8)
        insns_size = self.u32(off+12)
        insns_off = off + 16
        return {
            'registers_size': registers_size, 'ins_size': ins_size,
            'outs_size': outs_size, 'tries_size': tries_size,
            'insns_off': insns_off, 'insns_size': insns_size,
            'insns': d[insns_off: insns_off + insns_size*2]
        }

    # ---- instruction iteration ----
    def iter_instructions(self, code):
        """Yield (pc, opcode, insns_unit_offset, raw_units_list). pc in bytes from insns start? use code-unit index."""
        insns = code['insns']
        n = code['insns_size']
        i = 0
        while i < n:
            w0 = struct.unpack_from('<H', insns, i*2)[0]
            op = w0 & 0xff
            length = OPCODE_LEN.get(op, 1)
            yield i, op, w0, length
            i += length

    def decode_invokes(self, code):
        """Return list of (pc, opcode, method_idx) for invoke-* instructions."""
        insns = code['insns']; n = code['insns_size']
        res = []
        for i, op, w0, length in self.iter_instructions(code):
            if 0x6e <= op <= 0x72 or op in (0x74, 0x75, 0x76, 0x77, 0x78):
                # format 35c or 3rc: method_idx is second unit (16-bit)
                if i+1 < n:
                    midx = struct.unpack_from('<H', insns, (i+1)*2)[0]
                    res.append((i, op, midx))
        return res

    def decode_const_strings(self, code):
        """Return list of (pc, string_idx) for const-string / const-string/jumbo."""
        insns = code['insns']; n = code['insns_size']
        res = []
        for i, op, w0, length in self.iter_instructions(code):
            if op == 0x1a:  # const-string vAA, string@BBBB (21c)
                if i+1 < n:
                    sidx = struct.unpack_from('<H', insns, (i+1)*2)[0]
                    res.append((i, sidx))
            elif op == 0x1b:  # const-string/jumbo (31c)
                if i+2 < n:
                    sidx = self.u32_from(insns, (i+1)*2)
                    res.append((i, sidx))
        return res

    def decode_field_access(self, code):
        """Return list of (pc, opcode, field_idx) for iget/iput/sget/sput."""
        insns = code['insns']; n = code['insns_size']
        res = []
        for i, op, w0, length in self.iter_instructions(code):
            if (0x52 <= op <= 0x6d):
                if i+1 < n:
                    fidx = struct.unpack_from('<H', insns, (i+1)*2)[0]
                    res.append((i, op, fidx))
        return res

    def u32_from(self, buf, byteoff):
        return struct.unpack_from('<I', buf, byteoff)[0]


# Standard DEX opcode lengths (in 16-bit code units). Default 1.
OPCODE_LEN = {}
def _set(ops, ln):
    for o in ops: OPCODE_LEN[o] = ln
# 2-unit
_set([0x02,0x03,0x05,0x06,0x08,0x09], 2)  # move/from16, move/16, move-wide..., move-object/from16,16
_set([0x13,0x14,0x15,0x16,0x17,0x18,0x19], 2)  # const/16, const-wide/16, const/16... const/high16
_set([0x1a,0x1c,0x1d,0x1e,0x1f,0x20,0x21,0x22,0x23], 2)  # const-string, const-class, monitor, check-cast, new-instance/array, filled-new-array, ...
_set([0x24,0x25], 3)  # filled-new-array/range, filled-new-array/jumbo? actually 0x24=3,0x25=3
_set([0x29,0x2a,0x2b,0x2c], 2)  # goto/16, goto/32(3), packed-switch, sparse-switch
_set([0x2a],3)  # goto/32 is 3 units
_set([0x2c],3) if False else None
# fix: sparse-switch 0x2c is 3 units? No: packed-switch(0x2b) 3 units, sparse-switch(0x2c) 3 units
OPCODE_LEN[0x2b]=3; OPCODE_LEN[0x2c]=3; OPCODE_LEN[0x2a]=3; OPCODE_LEN[0x29]=2
_set([0x2d,0x2e,0x2f,0x30,0x31], 2)  # cmp*
_set([0x32,0x33,0x34,0x35,0x36,0x37], 2)  # if-test
_set([0x38,0x39,0x3a,0x3b,0x3c,0x3d], 2)  # if-testz
_set([0x44,0x45,0x46,0x47,0x48,0x49,0x4a], 2)  # aget/aput /16
_set([0x53,0x54,0x55,0x56,0x57,0x58,0x59,0x5a,0x5b,0x5c,0x5d,0x5e,0x5f,0x60,0x61,0x62,0x63,0x64,0x65,0x66,0x67,0x68,0x69,0x6a,0x6b,0x6c,0x6d], 2)  # iget/iput/sget/sput /16
_set([0x6e,0x6f,0x70,0x71,0x72], 3)  # invoke-* (35c)
_set([0x74,0x75,0x76,0x77,0x78], 3)  # invoke-*/range (3rc)
_set([0x90,0x91,0x92,0x93,0x94,0x95,0x96,0x97,0x98,0x99,0x9a,0x9b,0x9c,0x9d,0x9e,0x9f,0xa0,0xa1,0xa2,0xa3,0xa4,0xa5,0xa6,0xa7,0xa8,0xa9,0xaa], 2)  # binop /lit16 and /lit8? /lit16 are 2 units
# Actually 0xd0-0xd7 binop/lit16 (2 units); 0xd8-0xe2 binop/lit8 (2 units)
_set(list(range(0xd0,0xd8)), 2)
_set(list(range(0xd8,0xe3)), 2)
# 0xfa invoke-polymorphic 45cc (4 units), 0xfb range (4), 0xfc invoke-custom (3), 0xfd range (3)
OPCODE_LEN[0xfa]=4; OPCODE_LEN[0xfb]=4; OPCODE_LEN[0xfc]=3; OPCODE_LEN[0xfd]=3
# const-wide/high16 already covered by 0x16? 0x16 is const-wide/16 (2). 0x17 const-wide/32, 0x18 const-wide (51l) 5 units, 0x19 const-wide/high16
OPCODE_LEN[0x17]=3; OPCODE_LEN[0x18]=5; OPCODE_LEN[0x19]=2
# 0x01 move-wide/from16? Actually 0x04 move-wide/from16 (2), 0x05 move-wide/16 (3), 0x06 move-object/from16 (2), 0x07 move-object/16 (3)
OPCODE_LEN[0x04]=2; OPCODE_LEN[0x05]=3; OPCODE_LEN[0x06]=2; OPCODE_LEN[0x07]=3; OPCODE_LEN[0x09]=3
OPCODE_LEN[0x03]=3
# const/4(0x12)=1; const/16=2(0x13); const=3(0x14); const/high16=2(0x15)
OPCODE_LEN[0x14]=3; OPCODE_LEN[0x15]=2; OPCODE_LEN[0x13]=2; OPCODE_LEN[0x12]=1


if __name__ == '__main__':
    dx = Dex(sys.argv[1])
    print('classes', dx.class_defs_size, 'methods', dx.method_ids_size, 'strings', dx.string_ids_size)
