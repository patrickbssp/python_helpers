import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as z:
    files = [info.filename for info in z.infolist() if not info.is_dir()]

for name in files:
    print(name)
print(f"{len(files)} files")
