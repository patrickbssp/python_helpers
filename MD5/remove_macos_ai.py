#!/usr/bin/env python3
"""
remove_macosx.py - Remove the __MACOSX folder from ZIP archives "in place".

Python's zipfile module cannot delete entries from an existing archive, so the
script copies every entry except __MACOSX into a temporary ZIP in the same
folder and then replaces the original with it. The data is streamed, so large
archives are fine. Compression method, timestamps and the archive comment are
preserved.

Usage:
    python remove_macosx.py archive.zip [more.zip ...]
"""

import os
import shutil
import sys
import tempfile
import zipfile


def is_macosx(name: str) -> bool:
    """True for __MACOSX itself and everything inside it, at any depth."""
    return "__MACOSX" in name.split("/")


def remove_macosx(path: str) -> int:
    """Remove __MACOSX entries from the ZIP at path. Returns how many were removed."""
    with zipfile.ZipFile(path) as zin:
        items = zin.infolist()
        keep = [i for i in items if not is_macosx(i.filename)]
        removed = len(items) - len(keep)
        if removed == 0:
            return 0  # nothing to do, leave the file untouched

        # Temp file in the same directory, so os.replace() is an atomic rename
        fd, tmp_path = tempfile.mkstemp(suffix=".zip", dir=os.path.dirname(os.path.abspath(path)))
        os.close(fd)
        try:
            with zipfile.ZipFile(tmp_path, "w") as zout:
                zout.comment = zin.comment
                for item in keep:
                    if item.is_dir():
                        zout.writestr(item, b"")
                        continue
                    # Reusing the ZipInfo keeps name, date and compression type
                    with zin.open(item) as src, zout.open(item, "w", force_zip64=True) as dst:
                        shutil.copyfileobj(src, dst, 1024 * 1024)
        except BaseException:
            os.remove(tmp_path)
            raise

    os.replace(tmp_path, path)  # only reached if the new archive was written completely
    return removed


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"Usage: {sys.argv[0]} archive.zip [more.zip ...]")
    for zip_path in sys.argv[1:]:
        count = remove_macosx(zip_path)
        print(f"{zip_path}: removed {count} entr{'y' if count == 1 else 'ies'}")
