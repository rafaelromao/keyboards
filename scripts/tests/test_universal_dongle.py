"""Verify lazy submodule checkout and the existing b u build contract."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
MODULE = "modules/rafaelromao/universal-dongle"


class UniversalDongleIntegrationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.remote = base / "dongle-source"
        self.root = base / "keyboards"
        self.env = dict(os.environ, GIT_ALLOW_PROTOCOL="file")
        for repo in (self.remote, self.root):
            repo.mkdir()
            self.git(repo, "init", "-q")
            self.git(repo, "config", "user.name", "Fixture")
            self.git(repo, "config", "user.email", "fixture@example.invalid")
        build = self.remote / "build.sh"
        build.write_text(
            '#!/bin/bash\nset -euo pipefail\n'
            'test "$UNIVERSAL_DONGLE_BUILD_DIR" = "$PWD/build/universal-dongle"\n'
            'test "$UNIVERSAL_DONGLE_ARTIFACT_DIR" = "$PWD/build/artifacts"\n'
            'mkdir -p "$UNIVERSAL_DONGLE_BUILD_DIR" "$UNIVERSAL_DONGLE_ARTIFACT_DIR"\n'
            '[[ "${1:-}" != --fail ]] || exit 42\n'
            'printf "%s\\n" "$@" > "$UNIVERSAL_DONGLE_ARTIFACT_DIR/universal-dongle.uf2"\n'
        )
        build.chmod(0o755)
        self.git(self.remote, "add", "build.sh")
        self.git(self.remote, "commit", "-qm", "Pinned build")
        self.pin = self.git(self.remote, "rev-parse", "HEAD").strip()
        self.git(self.root, "submodule", "add", str(self.remote), MODULE)
        (self.root / "scripts").mkdir()
        for file in ("b.sh", "universal-dongle.sh"):
            shutil.copy2(ROOT / "scripts" / file, self.root / "scripts" / file)
        self.git(self.root, "add", ".")
        self.git(self.root, "commit", "-qm", "Consumer pins submodule")
        self.git(self.root, "submodule", "deinit", "-f", MODULE)
        # A new upstream commit must not silently replace the selected pin.
        build.write_text("#!/bin/bash\nexit 99\n")
        self.git(self.remote, "add", "build.sh")
        self.git(self.remote, "commit", "-qm", "Unpinned future build")

    def git(self, cwd, *args):
        return subprocess.run(
            ["git", "-C", str(cwd), *args], env=self.env,
            check=True, capture_output=True, text=True,
        ).stdout

    def build(self, target, *args):
        return subprocess.run(
            ["bash", "scripts/b.sh", target, *args], cwd=self.root,
            env=self.env, capture_output=True, text=True,
        )

    def test_both_aliases_use_pinned_submodule_and_original_paths(self):
        module = self.root / MODULE
        self.assertFalse((module / "build.sh").exists())
        for target in ("u", "universal-dongle"):
            result = self.build(target, "-p", "-v")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.git(module, "rev-parse", "HEAD").strip(), self.pin)
            self.assertEqual(
                (self.root / "build/artifacts/universal-dongle.uf2").read_text(), "-p\n-v\n"
            )
            self.assertTrue((self.root / "build/universal-dongle").is_dir())
        self.assertFalse((module / "build").exists())
        self.assertEqual(self.git(self.root, "status", "--porcelain", "--untracked-files=no"), "")

    def test_build_failure_propagates(self):
        result = self.build("u", "--fail")
        self.assertEqual(result.returncode, 42)
        self.assertFalse((self.root / "build/artifacts/universal-dongle.uf2").exists())


if __name__ == "__main__":
    unittest.main()
