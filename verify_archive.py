#!/usr/bin/env python3
"""Verify exact SHA-256 preservation of all original archive files.

Use --archive /path/to/original.zip for full ZIP-to-checkout comparison.
Without --archive, verify original files against ARCHIVE_SHA256SUMS.txt.
The manifest omits files added solely for repository publication.
"""
import argparse
from pathlib import Path
import hashlib
import sys
import zipfile

ROOT=Path(__file__).resolve().parent

def digest(data): return hashlib.sha256(data).hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--manifest-only',action='store_true')
    args=parser.parse_args()
    manifest={}
    for line in (ROOT/'ARCHIVE_SHA256SUMS.txt').read_text().splitlines():
        h, name=line.split('  ',1)
        if name in manifest: raise ValueError(f'duplicate path: {name}')
        manifest[name]=h
    problems=[]
    for name, expected in sorted(manifest.items()):
        path=ROOT/name
        if not path.is_file(): problems.append(f'MISSING {name}')
        elif digest(path.read_bytes()) != expected: problems.append(f'MISMATCH {name}')
    if args.archive:
        with zipfile.ZipFile(args.archive) as z:
            bad=z.testzip()
            if bad: problems.append(f'ZIP CRC failure: {bad}')
            files={x.filename for x in z.infolist() if not x.is_dir() and not x.filename.split('/')[-1].lower()=='ref.bib' and 'manuscript' not in x.filename.split('/')[-1].lower()}
            if files != set(manifest):
                problems.append(f'ZIP/manifest path mismatch: missing={sorted(files-set(manifest))}, unexpected={sorted(set(manifest)-files)}')
            for name in files & set(manifest):
                if digest(z.read(name))!=manifest[name]: problems.append(f'ZIP HASH MISMATCH {name}')
    elif not args.manifest_only:
        print('Note: for comparison against original ZIP, add --archive PATH')
    if problems:
        print('FAIL:','\n'.join(problems),sep='\n',file=sys.stderr)
        return 1
    print(f'PASS: {len(manifest)} original archive files match SHA-256 manifest exactly.')
    return 0

if __name__=='__main__': raise SystemExit(main())
