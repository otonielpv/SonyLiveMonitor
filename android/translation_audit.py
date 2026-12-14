# -*- coding: utf-8 -*-
"""Audit Strings.t() keys against es/zh translation maps."""
import io
import re

FILES = [
    'app/src/main/java/com/otoniel/sonylivemonitor/MainActivity.kt',
    'app/src/main/java/com/otoniel/sonylivemonitor/SonyCamera.kt',
    'app/src/main/java/com/otoniel/sonylivemonitor/CameraHostRewriter.kt',
]

keys = set()
for path in FILES:
    kt = io.open(path, encoding='utf-8').read()
    for m in re.finditer(r'Strings\.t(?:f)?\(\s*"((?:[^"\\]|\\.)*)"', kt):
        keys.add(m.group(1))

st = io.open('app/src/main/java/com/otoniel/sonylivemonitor/Strings.kt', encoding='utf-8').read()
for m in re.finditer(r'"((?:[^"\\]|\\.)*)"\s*to\s*"', st):
    keys.add(m.group(1))


def mapkeys(name):
    i = st.index('private val %s = mapOf(' % name)
    j = st.index('\n    )', i)
    seg = st[i:j]
    return set(m.group(1) for m in re.finditer(r'"((?:[^"\\]|\\.)*)"\s*to\s*"', seg))


es = mapkeys('es')
zh = mapkeys('zh')
print('total keys:', len(keys))
print('== missing in ES ==')
for k in sorted(keys - es):
    print('  ', repr(k))
print('== missing in ZH ==')
for k in sorted(keys - zh):
    print('  ', repr(k))
