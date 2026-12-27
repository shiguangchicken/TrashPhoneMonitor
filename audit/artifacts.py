"""Check original package, delivered binaries, build products and meshes."""
import base64, hashlib, json, re, struct, zipfile
from pathlib import Path
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
out=Path('output')
for rev in ('A0','A1'):
    with zipfile.ZipFile('TPM-'+rev+'.zip') as z:
        assert z.testzip() is None
        print(rev, 'valid zip, entries',len(z.namelist()))
        if rev=='A1':
            sums = out/'SHA256SUMS'
            names = {str(sums)}
            for line in sums.read_text().splitlines():
                sha,name=line.split('  ')
                names.add(name)
                assert digest(Path(name))==sha, name
            assert sorted(names)==sorted(z.namelist())
            assert all(z.read(n)==Path(n).read_bytes() for n in names)
            print('A1 manifest and working tree match')
html=(out/'review.html').read_text()
meshes=json.loads(re.search('const raw=(.*);',html)[1])
assert len(meshes)==104
for g,n,c,p,v,i in meshes:
    v,i=map(base64.b64decode,(v,i))
    assert len(v)%12==len(i)%6==0 and max(struct.unpack('<%dH'%(len(i)//2),i))<len(v)//12,n
print('preview meshes',len(meshes))
for role in ('camera','viewer'):
    delivered=out/('TPM-'+role+'-debug.apk')
    built=Path('android/app/build/outputs/apk')/role/'debug'/('app-'+role+'-debug.apk')
    with zipfile.ZipFile(delivered) as a, zipfile.ZipFile(built) as b:
        assert sorted(a.namelist())==sorted(b.namelist())
        assert all(a.read(n)==b.read(n) for n in a.namelist())
    print(role,'all extracted entries match; same APK bytes:',digest(delivered)==digest(built))
assert digest(out/'TPM-esp32-app.bin')==digest(Path('.cache/audit/piobuild/esp32dev/firmware.bin'))
print('app partition byte-identical')
