"""IRAN AZAD: shrink the Windows installer.

material-icons-extended is ~37 MB, but the app uses only ~40 icons.
This copies just the icon classes our compiled code references into a small jar.
Usage: python trim_icons.py <classes_dir> <full_icons_jar> <out_jar>
"""
import os, re, sys, zipfile

classes_dir, src_jar, out_jar = sys.argv[1:4]
pat = re.compile(rb'androidx/compose/material/icons/(?:[a-z]+/)+[A-Za-z0-9_]+Kt')
used = set()
for root, _, files in os.walk(classes_dir):
    for f in files:
        if f.endswith('.class'):
            used.update(m.decode() for m in pat.findall(open(os.path.join(root, f), 'rb').read()))
print(f'{len(used)} icon classes referenced')
kept = 0
with zipfile.ZipFile(src_jar) as zin, zipfile.ZipFile(out_jar, 'w', zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        n = info.filename
        base = n[:-6].split('$')[0] if n.endswith('.class') else None
        if n.startswith('META-INF/') or (base and base in used):
            zout.writestr(info, zin.read(n)); kept += 1
print(f'kept {kept} entries: {os.path.getsize(src_jar)} -> {os.path.getsize(out_jar)} bytes')
if len(used) == 0:
    sys.exit('no icons found - refusing to produce an empty jar')
