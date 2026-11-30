#!/usr/bin/env python3
"""List every file under a local folder with its size and SHA-256, without copying any data.

Usage:  python3 record/tools/local_manifest.py /path/to/YangMills record/local-manifest.csv
Commit the CSV so the record can point at local evidence. Review the file names first.
Hidden files and folders are skipped. Reading about 12 GB takes several minutes.
"""
import csv, hashlib, os, sys

def main(root, out):
    if not os.path.isdir(root):
        sys.exit(f'not a folder: {root}')
    rows = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
        for name in sorted(files):
            path = os.path.join(base, name)
            if name.startswith('.') or os.path.islink(path):
                continue
            h = hashlib.sha256()
            with open(path, 'rb') as f:
                for block in iter(lambda: f.read(1 << 20), b''):
                    h.update(block)
            rows.append((os.path.relpath(path, root).replace(os.sep, '/'), os.path.getsize(path), h.hexdigest()))
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['relative_path', 'size_bytes', 'sha256'])
        w.writerows(rows)
    print(f'{len(rows)} files, {sum(r[1] for r in rows)} bytes -> {out}')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
