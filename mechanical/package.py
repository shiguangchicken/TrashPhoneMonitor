"""Assemble verified A1 project sources and outputs, excluding all build caches."""
from pathlib import Path as P
import zipfile,hashlib,csv,re
files=[P(x) for x in ('README.md','.gitignore','android/gradlew','android/gradlew.bat','android/settings.gradle','android/app/build.gradle','firmware/platformio.ini')]
for root in ['android/gradle','android/app/src','mechanical','docs','firmware/src','firmware/test','output']:
    files.extend(f for f in P(root).rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name!='SHA256SUMS' and 'A0' not in f.name)
for f in files:
    if f.suffix=='.md':
        for link in re.findall(r'\]\(([^)]+)\)',f.read_text()):
            if not link.startswith('https://'):
                path=(f.parent/link).resolve()
                assert path.is_dir() or path in [x.resolve() for x in files],link
assert all(len(row)==5 for row in csv.reader(open('docs/BOM-A1.csv')))
checks=P('output/SHA256SUMS')
checks.write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in sorted(files)))
with zipfile.ZipFile('TPM-A1.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for f in sorted(files+[checks]):z.write(f)
with zipfile.ZipFile('TPM-A1.zip') as z:
    assert not z.testzip()
    print(len(z.namelist()),'files')
