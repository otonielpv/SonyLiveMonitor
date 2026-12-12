#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Minimal binary AndroidManifest (AXML) parser."""
import struct, sys

def parse_axml(path):
    data = open(path,'rb').read()
    assert struct.unpack_from('<H', data, 0)[0] == 0x0003, 'not axml'
    header_size = struct.unpack_from('<H', data, 2)[0]
    total = struct.unpack_from('<I', data, 4)[0]
    pos = header_size
    strings = []
    resmap = []
    events = []
    def read_len_prefixed_str(pool, off):
        # utf16 length (with high-bit encoding)
        (n,) = struct.unpack_from('<H', pool, off); off += 2
        utf8 = (n & 0x8000) != 0
        if n & 0x8000:
            (n2,) = struct.unpack_from('<H', pool, off); off += 2
            n = ((n & 0x7fff) << 16) | n2
        if utf8:
            # utf8 flag: then utf16 length
            pass
        return off, n, utf8
    while pos < total and pos + 8 <= len(data):
        ctype, chsize, csize = struct.unpack_from('<HHI', data, pos)
        if ctype == 0x0001:  # string pool
            scount, styleCount, flags, sstart, stystart = struct.unpack_from('<IIIII', data, pos+8)
            utf8 = (flags & 0x100) != 0
            offs = [struct.unpack_from('<I', data, pos+28+i*4)[0] for i in range(scount)]
            base = pos + sstart
            for o in offs:
                p = base + o
                if utf8:
                    # u8 utf16len, u8 utf8bytelen
                    # (skip two varint-ish, apk uses simple)
                    l16 = data[p]; p += 1
                    if l16 & 0x80:
                        p += 1
                    l8 = data[p]; p += 1
                    if l8 & 0x80:
                        l8 = ((l8 & 0x7f) << 8) | data[p]; p += 1
                    s = data[p:p+l8].decode('utf-8', 'replace')
                else:
                    (ln,) = struct.unpack_from('<H', data, p); p += 2
                    if ln & 0x8000:
                        (ln2,) = struct.unpack_from('<H', data, p); p += 2
                        ln = ((ln & 0x7fff) << 16) | ln2
                    s = data[p:p+ln*2].decode('utf-16-le','replace')
                strings.append(s)
        elif ctype == 0x0180:  # resource map
            cnt = (csize - 8)//4
            resmap = [struct.unpack_from('<I', data, pos+8+i*4)[0] for i in range(cnt)]
        elif ctype == 0x0102:  # START_ELEMENT
            line, comment, ns, name, attrStart, attrSize, attrCount = struct.unpack_from('<IIIIHHH', data, pos+8)
            nm = strings[name]
            attrs = []
            ap = pos + 16 + attrStart
            for i in range(attrCount):
                ans, aname, araw, asize, ares0, atyp, adata = struct.unpack_from('<IIIHBBI', data, ap)
                ap += 20
                anode = strings[aname] if aname < len(strings) else str(aname)
                if araw != 0xffffffff:
                    aval = strings[araw]
                else:
                    if atyp == 0x03:  # string
                        aval = strings[adata] if adata < len(strings) else str(adata)
                    elif atyp == 0x12:  # boolean
                        aval = 'true' if adata else 'false'
                    elif atyp == 0x10:  # int dec
                        aval = str(struct.unpack('<i', struct.pack('<I', adata))[0])
                    elif atyp == 0x11:  # int hex
                        aval = hex(adata)
                    else:
                        aval = '0x%x' % adata
                attrs.append((anode, aval))
            events.append(('start', nm, attrs, pos))
        elif ctype == 0x0103:  # END_ELEMENT
            line, comment, ns, name = struct.unpack_from('<IIII', data, pos+8)
            events.append(('end', strings[name], [], pos))
        pos += csize
    return events, strings

if __name__ == '__main__':
    events, strings = parse_axml(sys.argv[1])
    depth = 0
    for kind, name, attrs, _ in events:
        if kind == 'start':
            a = ' '.join('%s="%s"' % (k,v) for k,v in attrs)
            print('  '*depth + '<%s %s>' % (name, a))
            depth += 1
        else:
            depth -= 1
