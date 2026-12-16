#!/usr/bin/env python3
"""Validate a nice!nano-compatible nRF52840 application UF2 before publishing."""

import argparse
import hashlib
import struct
from pathlib import Path

BLOCK_SIZE = 512
MAGIC_START = (0x0A324655, 0x9E5D5157)
MAGIC_END = 0x0AB16F30
FAMILY_PRESENT = 0x2000
NOT_MAIN_FLASH = 0x1
NRF52840 = 0xADA52840
APP_START = 0x26000
APP_END = 0xEC000  # settings partition starts here; never overwrite it


def verify(data: bytes, expected_sha256: str | None = None) -> str:
    digest = hashlib.sha256(data).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError("SHA-256 does not match the pinned release")
    if not data or len(data) % BLOCK_SIZE:
        raise ValueError("Incomplete or empty UF2")

    total = len(data) // BLOCK_SIZE
    seen = set()
    ranges = []
    for offset in range(0, len(data), BLOCK_SIZE):
        block = data[offset : offset + BLOCK_SIZE]
        m0, m1, flags, address, size, number, count, family = struct.unpack_from(
            "<8I", block
        )
        if (m0, m1) != MAGIC_START or struct.unpack_from("<I", block, 508)[0] != MAGIC_END:
            raise ValueError("Invalid UF2 block magic")
        if flags & NOT_MAIN_FLASH:
            raise ValueError("Unexpected non-flash block")
        if flags & FAMILY_PRESENT and family != NRF52840:
            raise ValueError("UF2 targets a different MCU family")
        if count != total or number >= total or number in seen:
            raise ValueError("Inconsistent or duplicate UF2 block number")
        seen.add(number)
        if not 0 < size <= 476 or address < APP_START or address + size > APP_END:
            raise ValueError("UF2 payload is outside the nice!nano application partition")
        ranges.append((address, address + size))

    ranges.sort()
    if ranges[0][0] != APP_START:
        raise ValueError("UF2 does not begin at the nice!nano application address")
    if any(end > next_start for (_, end), (next_start, _) in zip(ranges, ranges[1:])):
        raise ValueError("Overlapping UF2 payloads")
    return digest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    try:
        digest = verify(args.file.read_bytes(), args.sha256)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Invalid firmware: {error}\n")
    print(f"Verified nice!nano application UF2 (SHA-256: {digest})")


if __name__ == "__main__":
    main()
