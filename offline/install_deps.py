import argparse
import hashlib
import logging
import os
from pathlib import Path
import platform
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def verify(folder):
    files = []
    errors = []
    for line in (ROOT / 'dependencies.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        if not re.fullmatch('[a-f0-9]{64}', digest) or not re.fullmatch(r'[A-Za-z0-9+.%_~-]+\.deb', name):
            raise ValueError('Invalid manifest entry ' + name)
        path = folder / name
        if path.is_symlink() or not path.is_file():
            errors.append('Missing or linked ' + name)
            continue
        actual = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1048576), b''):
                actual.update(block)
        if actual.hexdigest() != digest:
            errors.append('Checksum mismatch ' + name)
        files.append(str(path))
    if errors or len(set(files)) != 74:
        raise ValueError('\n'.join(errors) or 'Expected 74 distinct packages')
    logging.info('Verified %d packages', len(files))
    return files


def preflight():
    info = platform.freedesktop_os_release()
    if (info['ID'], info['VERSION_ID'], platform.machine(), platform.release()) != (
            'ubuntu', '24.04', 'x86_64', '7.0.0-44-generic'):
        raise ValueError('Requires Ubuntu 24.04 x86_64 kernel 7.0.0-44-generic')
    for path in ['/opt/StreamHub', '/etc/streamhub', '/var/lib/hero-license']:
        if os.path.lexists(path):
            raise ValueError('Existing installation detected ' + path)
    devices = {(p.read_text().strip(), p.with_name('device').read_text().strip())
               for p in Path('/sys/bus/pci/devices').glob('*/vendor')}
    for pair, label in [(('0x10de', '0x2d05'), 'RTX 5060'), (('0xbdbd', '0xa140'), 'DeckLink Duo 2')]:
        if pair not in devices:
            raise ValueError('Reference device missing ' + label)


def apt(files, apply=False):
    args = ['apt-get', '--no-download', '--no-remove', '--no-install-recommends',
            '-o', 'Dir::Etc::sourcelist=/dev/null', '-o', 'Dir::Etc::sourceparts=-',
            '-o', 'Dir::Cache::pkgcache=', '-o', 'Dir::Cache::srcpkgcache=',
            '-y' if apply else '-s', 'install', *files]
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    logging.info('%s', result.stdout)
    if result.returncode:
        raise ValueError('APT failed, review log for unmet dependencies')


def main():
    parser = argparse.ArgumentParser(description='HeroStream offline dependency installation')
    parser.add_argument('debs', type=Path)
    parser.add_argument('mode', nargs='?', default='check', choices=['verify', 'check', 'install'])
    args = parser.parse_args()
    with tempfile.NamedTemporaryFile(prefix='herostream-', suffix='.log', delete=False) as log:
        logfile = log.name
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                        handlers=[logging.FileHandler(logfile), logging.StreamHandler()])
    logging.info('Mode %s log %s', args.mode, logfile)
    try:
        files = verify(args.debs.resolve())
        if args.mode != 'verify':
            preflight()
            apt(files)
        if args.mode == 'install':
            if os.geteuid() != 0:
                raise ValueError('Run install as root')
            apt(files, True)
        logging.info('Completed %s', args.mode)
    except (OSError, ValueError, AttributeError) as exc:
        logging.error('%s', exc)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
