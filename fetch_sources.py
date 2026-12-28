#!/usr/bin/env python3
"""Download the pinned upstream fonts into sources/ (stdlib only).

Source: the Nerd Fonts build of Monaspace ("Monaspice"). The archive is
checked against a pinned SHA-256 before anything is extracted, and only the
Xenon and Radon files that build_xr.py needs are kept.
"""

import hashlib
import io
import os
import sys
import tarfile
import urllib.request
from pathlib import Path

NERD_FONTS_VERSION = "3.5.1"
URL = os.environ.get(
    "MONOMASH_SOURCE_URL",
    f"https://github.com/ryanoasis/nerd-fonts/releases/download/v{NERD_FONTS_VERSION}/Monaspace.tar.xz",
)
SHA256 = os.environ.get(
    "MONOMASH_SOURCE_SHA256",
    "7cdb44b7cd3855a231641b3cc4cf38f434d615d12e1c475eb86232868c667dc0",
)
WANTED = ("MonaspiceXeNerdFont", "MonaspiceRnNerdFont")  # also matches ...Mono / ...Propo


def main() -> None:
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "sources")
    dest.mkdir(parents=True, exist_ok=True)
    print(f"downloading {URL}")
    with urllib.request.urlopen(URL) as resp:
        data = resp.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        sys.exit(f"checksum mismatch: expected {SHA256}, got {digest}")

    count = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:xz") as tar:
        for member in tar:
            name = Path(member.name).name  # flatten; never trust archive paths
            if member.isfile() and name.startswith(WANTED) and name.endswith(".otf"):
                (dest / name).write_bytes(tar.extractfile(member).read())
                count += 1
    if not count:
        sys.exit("archive contained none of the expected font files")
    print(f"extracted {count} files to {dest}/")


if __name__ == "__main__":
    main()
