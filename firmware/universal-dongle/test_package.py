"""Exercise the build entrypoint without requiring network access."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_verify_uf2 import block

ROOT = Path(__file__).resolve().parents[2]


class PackageTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.firmware = self.root / "firmware/universal-dongle"
        self.firmware.mkdir(parents=True)
        (self.root / "scripts").mkdir()
        for script in ["b.sh", "universal-dongle.sh"]:
            shutil.copy2(ROOT / "scripts" / script, self.root / "scripts" / script)
        shutil.copy2(ROOT / "firmware/universal-dongle/verify_uf2.py", self.firmware)
        self.data = block()
        (self.firmware / "upstream.env").write_text(
            "UPSTREAM_REPO=https://example.invalid/upstream\n"
            "UPSTREAM_TAG=test\n"
            "UPSTREAM_ASSET=test.uf2\n"
            f"UPSTREAM_SHA256={hashlib.sha256(self.data).hexdigest()}\n"
        )
        self.fixture = self.root / "fixture.uf2"
        self.fixture.write_bytes(self.data)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        curl = bin_dir / "curl"
        curl.write_text(
            '#!/bin/bash\n'
            'while (( $# )); do\n'
            '  if [[ "$1" == --output ]]; then\n'
            '    cp "$UF2_FIXTURE" "$2"; exit $?\n'
            '  fi\n'
            '  shift\n'
            'done\nexit 1\n'
        )
        curl.chmod(0o755)
        self.env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}",
                        UF2_FIXTURE=str(self.fixture))
        self.artifact = self.root / "build/artifacts/universal-dongle-supermini.uf2"

    def run_target(self, *args):
        return subprocess.run(
            ["bash", "scripts/b.sh", "universal-dongle", *args],
            cwd=self.root, env=self.env, capture_output=True, text=True,
        )

    def test_build_entrypoint_publishes_verified_image(self):
        result = self.run_target()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.artifact.read_bytes(), self.data)

    def test_bad_download_cannot_replace_good_firmware(self):
        self.assertEqual(self.run_target().returncode, 0)
        self.fixture.write_bytes(b"corrupt")
        result = self.run_target()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SHA-256", result.stderr)
        self.assertEqual(self.artifact.read_bytes(), self.data)
        self.assertEqual(list(self.artifact.parent.iterdir()), [self.artifact])

    def test_unknown_option_rejected(self):
        self.assertEqual(self.run_target("--invalid").returncode, 2)
        self.assertFalse(self.artifact.exists())


if __name__ == "__main__":
    unittest.main()
