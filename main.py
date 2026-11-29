#!/usr/bin/env python3
"""news-image-20261128 entry program.

Copies the pre-rendered 28 November 2026 world-news summary image
(entry.png, 1024x1024 PNG) into the make.fun output directory.

Deterministic and stdlib-only: it reads the bundled entry.png, verifies
its integrity (PNG magic bytes, 1024x1024 dimensions, size under 1 MiB,
SHA-256 checksum), and writes an identical copy to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "235a0a4685b94074e08a7434aa0cae75bf5e42f763b4f7ddc3ca2ca534801fbe"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read entry.png: %s" % exc)

    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))

    if data[:8] != PNG_MAGIC:
        fail("entry.png does not start with PNG magic bytes")

    if len(data) < 33:
        fail("entry.png is too short to contain an IHDR chunk")

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("entry.png is %dx%d, expected %dx%d"
             % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("entry.png sha256 mismatch: got %s" % digest)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.png")
    out_dir = os.path.expanduser(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    with open(out_path, "wb") as handle:
        handle.write(data)

    # Write-back verification: re-read what was written and compare
    # byte-for-byte against the verified source data.
    try:
        with open(out_path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("cannot re-read written file: %s" % exc)

    if written != data:
        fail("write-back verification failed: %s differs from entry.png"
             % out_path)

    written_digest = hashlib.sha256(written).hexdigest()
    if written_digest != EXPECTED_SHA256:
        fail("write-back sha256 mismatch: got %s" % written_digest)

    print("verified %s (%d bytes, sha256 %s)" % (out_path, len(written), written_digest))


if __name__ == "__main__":
    main()
