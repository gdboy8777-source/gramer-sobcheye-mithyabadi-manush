"""Check the vendored library subset against vendor/library/SHA256SUMS.

    python scripts/check_vendor.py

Every file under vendor/library must be listed with its sha256, and every listed file must exist: no missing file,
no extra file. Exit code 1 on any difference.
"""
import hashlib
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "vendor" / "library"


def main():
    listed = {}
    for line in (LIB / "SHA256SUMS").read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            listed[name.strip()] = digest
    on_disk = sorted(str(p.relative_to(LIB)) for p in LIB.rglob("*") if p.is_file() and p.name not in ("SHA256SUMS", "SOURCE.md"))
    bad = []
    for name in on_disk:
        if name not in listed:
            bad.append(f"not listed: {name}")
        elif hashlib.sha256((LIB / name).read_bytes()).hexdigest() != listed[name]:
            bad.append(f"sha256 differs: {name}")
    for name in listed:
        if name not in on_disk:
            bad.append(f"missing: {name}")
    print(f"vendor/library: {len(on_disk)} files, {len(listed)} listed")
    for b in bad:
        print("PROBLEM", b)
    print(f"problems: {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
