"""Generate immutable release expectations and verify public bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urljoin
from urllib.request import Request, urlopen

PUBLIC_PATHS = (
    'index.html', 'ru/index.html',
    'maxim-brashenko-resume_en.md', 'maxim-brashenko-resume_ru.md',
    'maxim-brashenko-resume_en.pdf', 'maxim-brashenko-resume_ru.pdf',
    'favicon.svg',
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_manifest(site: Path) -> dict[str, str]:
    actual = {p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()}
    if actual != set(PUBLIC_PATHS):
        raise ValueError(f'Unexpected public files: missing={set(PUBLIC_PATHS)-actual}, extra={actual-set(PUBLIC_PATHS)}')
    return {name: digest((site / name).read_bytes()) for name in PUBLIC_PATHS}


def public_url(base: str, path: str) -> str:
    # Verify the URLs visitors actually open, not only index.html aliases.
    path = {'index.html': '', 'ru/index.html': 'ru/'}.get(path, path)
    return urljoin(base.rstrip('/') + '/', path)


def fetch(url: str, timeout: float) -> bytes:
    # No cache-busting query: verify ordinary public URLs.
    request = Request(url, headers={'User-Agent': 'ResumeReleaseVerifier/1.0', 'Accept-Encoding': 'identity'})
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise ValueError(f'HTTP {response.status}')
        return response.read()


def check(manifest: dict[str, str], base: str, deadline: float) -> list[str]:
    errors = []
    for path, expected in manifest.items():
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            errors.append('Verification deadline exceeded')
            break
        try:
            actual = digest(fetch(public_url(base, path), min(15, remaining)))
            if actual != expected:
                errors.append(f'{path}: SHA-256 mismatch (expected {expected[:12]}, got {actual[:12]})')
        except (OSError, ValueError) as exc:
            errors.append(f'{path}: {exc}')
    return errors


def verify(manifest: dict[str, str], base: str, timeout: float, interval: float = 15) -> None:
    if set(manifest) != set(PUBLIC_PATHS):
        raise ValueError('Invalid manifest: unexpected file set')
    deadline = time.monotonic() + timeout
    while True:
        errors = check(manifest, base, deadline)
        if not errors:
            print('VERIFIED: all public artifacts match SHA-256 expectations', flush=True)
            return
        print('Not yet verified: ' + '; '.join(errors), flush=True)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise SystemExit('Public release verification timed out')
        time.sleep(min(interval, remaining))


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='command', required=True)
    generate = commands.add_parser('manifest')
    generate.add_argument('site', type=Path)
    generate.add_argument('output', type=Path)
    smoke = commands.add_parser('verify')
    smoke.add_argument('manifest', type=Path)
    smoke.add_argument('base')
    smoke.add_argument('--timeout', type=float, default=1440)
    args = parser.parse_args()
    if args.command == 'manifest':
        args.output.write_text(json.dumps(make_manifest(args.site), indent=2) + '\n', encoding='utf-8')
    else:
        verify(json.loads(args.manifest.read_text(encoding='utf-8')), args.base, args.timeout)


if __name__ == '__main__':
    main()
