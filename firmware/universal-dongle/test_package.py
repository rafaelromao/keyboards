"""Exercise the firmware entrypoint with an isolated Git repo and fake in-container compiler."""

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
        (self.firmware / "patches").mkdir()
        (self.root / "scripts").mkdir()
        for script in ["b.sh", "universal-dongle.sh"]:
            shutil.copy2(ROOT / "scripts" / script, self.root / "scripts" / script)
        for file in ["verify_uf2.py", "pairing_window.h"]:
            shutil.copy2(ROOT / "firmware/universal-dongle" / file, self.firmware)
        # Build a tiny upstream fixture. The real script must apply a real Git
        # patch and copy the header before invoking the fake in-container compiler.
        upstream = self.root / "upstream.git"
        upstream.mkdir()
        (upstream / "firmware-bluetooth/src").mkdir(parents=True)
        source = upstream / "firmware-bluetooth/src/main.cc"
        source.write_text("stock\n")
        self.git(upstream, "init", "-q")
        self.git(upstream, "add", ".")
        self.git(upstream, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "fixture")
        sha = self.git(upstream, "rev-parse", "HEAD").strip()
        source.write_text("patched\n")
        patch = self.git(upstream, "diff", "--binary", "HEAD")
        (self.firmware / "patches/0001-reset-button-pairing.patch").write_text(patch)
        self.git(upstream, "restore", "firmware-bluetooth/src/main.cc")
        (self.firmware / "upstream.env").write_text(
            f"UPSTREAM_REPO={self.root / 'upstream'}\n"
            f"UPSTREAM_COMMIT={sha}\n"
            "UPSTREAM_ASSET=remapper_nice_nano.uf2\n"
        )
        self.data = block()
        self.fixture = self.root / "fixture.uf2"
        self.fixture.write_bytes(self.data)
        # Stub only the expensive SDK compilation. A regression that tries
        # Docker or Podman from inside the container must fail the test.
        helper = self.root / "scripts/universal-dongle-build.sh"
        helper.write_text(
            '#!/bin/bash\nset -euo pipefail\n'
            'cd "$1"\n'
            'grep -qx patched src/main.cc\n'
            'test -f src/pairing_window.h\n'
            'mkdir -p artifacts\n'
            'cp "$UF2_FIXTURE" artifacts/remapper_nice_nano.uf2\n'
        )
        helper.chmod(0o755)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for name in ("docker", "podman"):
            engine = bin_dir / name
            engine.write_text('#!/bin/bash\necho "Nested container runtime called" >&2\nexit 99\n')
            engine.chmod(0o755)
        self.env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}",
                        UF2_FIXTURE=str(self.fixture))
        self.artifact = self.root / "build/artifacts/universal-dongle.uf2"
        self.source = self.root / "build/universal-dongle/source"

    @staticmethod
    def git(cwd, *args):
        return subprocess.run(
            ["git", "-C", str(cwd), *args], capture_output=True,
            check=True, text=True,
        ).stdout

    def run_target(self, *args, target="universal-dongle"):
        return subprocess.run(
            ["bash", "scripts/b.sh", target, *args],
            cwd=self.root, env=self.env, capture_output=True, text=True,
        )

    def assert_clean_source(self):
        self.assertEqual(self.git(self.source, "status", "--porcelain", "--untracked-files=no"), "")
        self.assertFalse((self.source / "firmware-bluetooth/src/pairing_window.h").exists())

    def test_build_entrypoint_publishes_patched_image_and_reuses_cache(self):
        for target, args in [("universal-dongle", ()), ("u", ()),
                             ("u", ("-p", "-v")), ("universal-dongle", ("--source",))]:
            result = self.run_target(*args, target=target)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.artifact.read_bytes(), self.data)
            self.assert_clean_source()

    def test_bad_build_cannot_replace_good_firmware(self):
        self.assertEqual(self.run_target().returncode, 0)
        self.fixture.write_bytes(b"corrupt")
        result = self.run_target()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid firmware", result.stderr)
        self.assertEqual(self.artifact.read_bytes(), self.data)
        self.assertEqual(list(self.artifact.parent.iterdir()), [self.artifact])
        self.assert_clean_source()

    def test_unknown_option_rejected(self):
        self.assertEqual(self.run_target("--invalid").returncode, 2)
        self.assertFalse(self.artifact.exists())


if __name__ == "__main__":
    unittest.main()
