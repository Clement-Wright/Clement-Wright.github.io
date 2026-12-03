#!/usr/bin/env python3
"""Verify the committed runtime package before extracting it for GitHub Pages."""

import hashlib
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile


MAX_FILES = 512
MAX_BYTES = 128 * 1024 * 1024
RUNTIME_SUFFIXES = {'.html', '.js', '.css', '.json', '.txt', '.woff2', '.webp', '.png', '.jpg', '.jpeg', '.svg', '.mp4', '.glb', '.gz', '.pdf'}
ROOT_FILES = {'index.html', '.nojekyll', 'styles.css', '404.html', 'robots.txt'}


def extract_verified(archive_path, checksum_path, destination):
    archive_path, checksum_path, destination = map(Path, (archive_path, checksum_path, destination))
    checksum = re.fullmatch(r'([0-9a-f]{64})  site\.zip\n?', checksum_path.read_text())
    if checksum is None:
        raise ValueError('Invalid checksum file: expected one SHA-256 entry for site.zip')
    if destination.exists() or destination.is_symlink():
        raise ValueError('Extraction destination must not already exist')

    with archive_path.open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
        if digest != checksum.group(1):
            raise ValueError('Archive checksum mismatch')
        source.seek(0)
        with zipfile.ZipFile(source) as archive:
            members = archive.infolist()
            if not 1 <= len(members) <= MAX_FILES or sum(member.file_size for member in members) > MAX_BYTES:
                raise ValueError('Runtime archive exceeds deployment limits')
            seen = set()
            for member in members:
                name = member.filename
                parts = name.split('/')
                if (name != member.orig_filename or len(name) > 512 or not re.fullmatch(r'[A-Za-z0-9_./-]+', name)
                        or name.startswith('/') or any(part in {'', '.', '..'} or len(part) > 255 for part in parts)
                        or any(part.startswith('.') for part in parts) and name != '.nojekyll'):
                    raise ValueError(f'Unsafe archive path: {name!r}')
                if name.casefold() in seen:
                    raise ValueError(f'Duplicate archive path: {name}')
                seen.add(name.casefold())
                mode = stat.S_IFMT(member.external_attr >> 16)
                if member.is_dir() or mode not in {0, stat.S_IFREG} or member.flag_bits & 1:
                    raise ValueError(f'Archive member must be an unencrypted regular file: {name}')
                if name not in ROOT_FILES and (parts[0] not in {'assets', 'js', 'vendor'} or PurePosixPath(name).suffix not in RUNTIME_SUFFIXES):
                    raise ValueError(f'Non-runtime file in deployment archive: {name}')
            for name in seen:
                parts = name.split('/')
                if any('/'.join(parts[:index]) in seen for index in range(1, len(parts))):
                    raise ValueError(f'Archive file/directory path conflict: {name}')
            if not {'index.html', '.nojekyll'} <= seen:
                raise ValueError('Runtime archive must contain index.html and .nojekyll')
            if archive.testzip() is not None:
                raise ValueError('Archive member checksum mismatch')

            destination.mkdir(parents=True)
            for member in members:
                target = destination.joinpath(*member.filename.split('/'))
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as data, target.open('xb') as output:
                    while chunk := data.read(1024 * 1024):
                        output.write(chunk)
            return len(members)


if __name__ == '__main__':
    try:
        if len(sys.argv) != 4:
            raise ValueError('Usage: verify-site.py site.zip site.sha256 OUTPUT_DIRECTORY')
        count = extract_verified(*sys.argv[1:])
        print(f'Verified archive SHA-256 and safely extracted {count} runtime files.')
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as error:
        print(f'Deployment package rejected: {error}', file=sys.stderr)
        sys.exit(1)
