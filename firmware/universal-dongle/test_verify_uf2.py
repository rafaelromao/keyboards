import hashlib
import struct
import unittest

from verify_uf2 import APP_END, APP_START, FAMILY_PRESENT, NRF52840, verify


def block(address=APP_START, number=0, count=1, family=NRF52840, size=256):
    result = bytearray(512)
    struct.pack_into(
        "<8I", result, 0, 0x0A324655, 0x9E5D5157, FAMILY_PRESENT,
        address, size, number, count, family,
    )
    struct.pack_into("<I", result, 508, 0x0AB16F30)
    return bytes(result)


class VerifyUF2Test(unittest.TestCase):
    def test_valid_release_and_source(self):
        data = block()
        checksum = hashlib.sha256(data).hexdigest()
        self.assertEqual(verify(data, checksum), checksum)
        self.assertEqual(verify(data), checksum)

    def test_valid_out_of_order_blocks(self):
        verify(block(APP_START + 256, 1, 2) + block(APP_START, 0, 2))

    def test_rejects_invalid_images(self):
        cases = {
            "empty": b"",
            "truncated": block()[:-1],
            "magic": b"X" + block()[1:],
            "wrong family": block(family=0xE48BFF56),
            "bootloader/softdevice": block(address=0x1000),
            "settings": block(address=APP_END),
            "crosses settings boundary": block(address=APP_END - 128),
            "missing app start": block(address=APP_START + 256),
            "invalid payload": block(size=477),
            "missing blocks": block(count=2),
            "duplicate number": block(count=2) + block(APP_START + 256, 0, 2),
            "overlap": block(count=2) + block(APP_START + 128, 1, 2),
        }
        for label, data in cases.items():
            with self.subTest(label=label), self.assertRaises(ValueError):
                verify(data)

    def test_rejects_wrong_checksum(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify(block(), "0" * 64)


if __name__ == "__main__":
    unittest.main()
