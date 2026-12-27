"""Only package reviewed hardware files. No phone software, machine configuration or private keys."""
from pathlib import Path
import hashlib,zipfile,re,posixpath,csv
D=Path(__file__).resolve().parents[1]
common=['README.md','docs/*.md','docs/*.csv','mechanical/details.txt','electrical/E0?.svg',
        'electrical/pins.csv','electrical/nets.csv','electrical/example.cir','release/CAD/*.step','release/CAD/*.dxf',
        'release/review.html','release/buy.html','release/images/*-factory-0x0.bin']
common += ['results/'+s for s in ('Mi10.csv S20FE.csv sweep.csv fit.csv arms.csv arm-options.csv motor.csv gears.csv power-initial.csv power.csv '
                                   'reserve.csv precharge.txt controller.txt check.txt flash.txt assembly.png').split()]
src=['alternatives/STUDY_*.step','复现.md','electrical/net.py','mechanical/*.py','mechanical/review.in.html','firmware/src/*.cpp',
     'firmware/src/Logic.h','firmware/test/check.cpp','firmware/platformio.ini']
src+=['qa/'+s for s in 'arm_options.py buy.py motor.py arms.py fit.py check.py firmware-test.sh flash-images.sh power.py release.py reserve.py sweep.py'.split()]
def sha(b):return hashlib.sha256(b).hexdigest()
assert len(list(csv.DictReader((D/'results/arms.csv').open())))==15
assert 'no errors or fixes' in (D/'results/check.txt').read_text()
assert (D/'results/flash.txt').read_text().count('(valid)')==4
for factory in (False,True):
    data={}
    for pattern in common+([] if factory else src):
        files=sorted(D.glob(pattern))
        assert files,pattern
        for f in files:
            assert f.is_file() and not f.is_symlink() and f.stat().st_size>0
            data[f.relative_to(D).as_posix()]=f.read_bytes()
    for k,b in data.items():
        if k.endswith('.md'):
            for link in re.findall(r'\]\(([^)]+)\)',b.decode()):
                if '://' not in link:
                    assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in data,(k,link)
    sums=''.join(f'{sha(data[k])}  {k}\n' for k in sorted(data)).encode()
    if not factory:(D/'SHA256SUMS').write_bytes(sums)
    data['SHA256SUMS']=sums
    dest=D.parent/('TPM-A2-CN1'+('-factory' if factory else '')+'.zip')
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for k,b in sorted(data.items()):z.writestr('A2-CN/'+k,b)
    with zipfile.ZipFile(dest) as z:
        assert not z.testzip() and len(z.namelist())==len(data)
        for line in z.read('A2-CN/SHA256SUMS').decode().splitlines():
            digest,name=line.split('  ',1)
            assert sha(z.read('A2-CN/'+name))==digest
    print(dest.name,len(data),dest.stat().st_size,sha(dest.read_bytes()))
