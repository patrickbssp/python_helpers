#!/usr/bin/env python3
"""
archive_md5.py - Compute MD5 checksums of all files inside ZIP or RAR archives.

The files are read directly from the archive (streamed in chunks), so nothing
is extracted to disk and large files don't need to fit in memory.

Requirements:
    - ZIP: Python standard library only.
    - RAR: pip install rarfile
           plus one of these backends on your PATH: unrar, unar, 7z, or bsdtar
           (Windows: install WinRAR or 7-Zip and make sure UnRAR.exe / 7z.exe
           is on the PATH)

Usage examples:
    python archive_md5.py archive.zip
    python archive_md5.py archive.rar another.zip
    python archive_md5.py secret.zip --password mypass
    python archive_md5.py archive.rar --output checksums.md5
    python archive_md5.py archive.zip --csv --output checksums.csv
"""

import argparse
import csv
import hashlib
import sys
import zipfile
from pathlib import Path

CHUNK_SIZE = 1024 * 1024  # 1 MB

ZIP_MAGIC = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")
RAR_MAGIC = (b"Rar!\x1a\x07\x00", b"Rar!\x1a\x07\x01\x00")  # RAR4, RAR5


def detect_archive_type(path: Path) -> str:
    """Detect archive type by file signature, falling back to the extension."""
    with open(path, "rb") as f:
        header = f.read(8)
    if header.startswith(ZIP_MAGIC):
        return "zip"
    if header.startswith(RAR_MAGIC):
        return "rar"
    ext = path.suffix.lower()
    if ext == ".zip":
        return "zip"
    if ext == ".rar":
        return "rar"
    raise ValueError(f"Unrecognised archive format: {path}")


def md5_of_stream(stream) -> str:
    """Return the hex MD5 digest of a file-like object, read in chunks."""
    h = hashlib.md5()
    for chunk in iter(lambda: stream.read(CHUNK_SIZE), b""):
        h.update(chunk)
    return h.hexdigest()


def open_archive(path: Path, kind: str, password: str | None):
    """Return an opened archive object (zipfile.ZipFile or rarfile.RarFile)."""
    if kind == "zip":
        archive = zipfile.ZipFile(path)
        if password:
            archive.setpassword(password.encode())
        return archive

    try:
        import rarfile
    except ImportError:
        sys.exit("RAR support requires the 'rarfile' package: pip install rarfile")
    archive = rarfile.RarFile(path)
    if password:
        archive.setpassword(password)
    return archive


def checksums_for_archive(path: Path, password: str | None = None):
    """
    Yield (member_name, md5_hex, size, error) for every file in the archive.
    Directories are skipped. If a member can't be read, md5_hex is None and
    error holds the reason.
    """
    kind = detect_archive_type(path)
    with open_archive(path, kind, password) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            name = info.filename
            size = info.file_size
            try:
                with archive.open(info) as member:
                    yield name, md5_of_stream(member), size, None
            except Exception as exc:  # wrong password, corrupt data, etc.
                yield name, None, size, f"{type(exc).__name__}: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute MD5 checksums of all files inside ZIP/RAR archives."
    )
    parser.add_argument("archives", nargs="+", type=Path, help="ZIP or RAR file(s)")
    parser.add_argument("-s", "--size", action="store_true", help="Add size to console output")
    parser.add_argument("-p", "--password", help="Password for encrypted archives")
    parser.add_argument("-o", "--output", type=Path, help="Write results to this file")
    parser.add_argument(
        "--csv", action="store_true",
        help="Output CSV (archive, file, size, md5) instead of md5sum format",
    )
    args = parser.parse_args()

    out = open(args.output, "w", newline="", encoding="utf-8") if args.output else sys.stdout
    writer = csv.writer(out) if args.csv else None
    if writer:
        writer.writerow(["archive", "file", "size", "md5"])

    errors = 0
    multiple = len(args.archives) > 1
    try:
        for archive_path in args.archives:
            if not archive_path.is_file():
                print(f"Error: file not found: {archive_path}", file=sys.stderr)
                errors += 1
                continue
            try:
                results = list(checksums_for_archive(archive_path, args.password))
                # Sort list of results by filename (first item)
                #results.sort(key=lambda r: r[0])
                results.sort(key=lambda r: r[1]) # sort by checksum
            except Exception as exc:
                print(f"Error reading {archive_path}: {exc}", file=sys.stderr)
                errors += 1
                continue

            if multiple and not writer:
                print(f"# {archive_path}", file=out)

            for name, digest, size, err in results:
                if err:
                    print(f"Error: {archive_path}:{name}: {err}", file=sys.stderr)
                    errors += 1
                    continue
                if writer:
                    writer.writerow([str(archive_path), name, size, digest])
                else:
                    if args.size:
                        print(f"{digest}  {size} {name}", file=out)
                    else:
                        # Same format as the `md5sum` tool: "<hash>  <filename>"
                        print(f"{digest}  {name}", file=out)


            # Print table to console
            #print(results)

    finally:
        if args.output:
            out.close()

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
