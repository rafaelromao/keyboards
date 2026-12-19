"""scripts/zmk.sh builds selected firmware modules at the revision this repo records.

The script's module loop runs against throwaway repositories that stand in for
GitHub, one per state a build container's module cache can be in. Git settings
reach the processes only through their environment, never through any config
file, so a run cannot change the machine's git configuration.
"""

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(os.environ.get("ZMK_SH", ROOT / "scripts" / "zmk.sh"))


def module_loop():
    """The part of zmk.sh that turns module names into checked-out paths."""
    match = re.search(
        r'^PREFIX="\$PROJECT_DIR/modules/"\n.*?^MODULES=\$TEMP\n',
        SCRIPT.read_text(),
        re.S | re.M,
    )
    if match is None:
        raise AssertionError(f"module loop not found in {SCRIPT}")
    return match.group(0)


def git_env(remote, remote_url):
    """Environment that sends the GitHub URL to `remote` and ignores user config."""
    # A run from a git hook inherits GIT_DIR and friends, which would point
    # every fixture command at the wrong repository.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
        "GIT_CONFIG_COUNT": "2",
        "GIT_CONFIG_KEY_0": f"url.{remote}.insteadOf",
        "GIT_CONFIG_VALUE_0": remote_url,
        "GIT_CONFIG_KEY_1": "protocol.file.allow",
        "GIT_CONFIG_VALUE_1": "always",
    })
    return env


class ModulePinTest(unittest.TestCase):
    module_name = "rafaelromao/zmk-os-detection"

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.tmp = Path(scratch.name)
        self.remote = self.tmp / "remote"
        self.project = self.tmp / "project"
        self.module_path = f"modules/{self.module_name}"
        self.remote_url = f"git@github.com:{self.module_name}"
        self.env = git_env(self.remote, self.remote_url)
        self.module = self.project / self.module_path

        # The module: an old commit, the pin, and a newer default branch, so
        # "the default branch" and "the recorded pin" are different revisions.
        self.remote.mkdir()
        self.git(self.remote, "init", "-q", "-b", "main")
        self.commits = {}
        for name in ("old", "pin", "tip"):
            (self.remote / "zephyr").mkdir(exist_ok=True)
            (self.remote / "zephyr" / "module.yml").write_text(f"name: {self.module_name.split('/')[-1]}\n")
            (self.remote / "VERSION").write_text(name + "\n")
            self.git(self.remote, "add", "-A")
            self.git(self.remote, "commit", "-q", "-m", name)
            self.commits[name] = self.git(self.remote, "rev-parse", "HEAD").strip()

        # The keymap repo records the pin as a submodule.
        self.project.mkdir()
        self.git(self.project, "init", "-q", "-b", "main")
        self.git(self.project, "submodule", "add", "-q", self.remote_url, self.module_path)
        self.git(self.module, "checkout", "-q", self.commits["pin"])
        self.git(self.project, "add", "-A")
        self.git(self.project, "commit", "-q", "-m", "record the pin")

    def git(self, cwd, *args):
        done = subprocess.run(["git", *args], cwd=cwd, env=self.env, text=True,
                              capture_output=True)
        if done.returncode:
            raise AssertionError(f"git {' '.join(args)} failed in {cwd}: {done.stderr}")
        return done.stdout

    def run_loop(self, env=None):
        """Run the module loop in the project; return (status, output, MODULES)."""
        script = self.tmp / "loop.sh"
        script.write_text(
            'cd "$1" || exit 1\n'
            "PROJECT_DIR=$(pwd)\n"
            f"MODULES={self.module_name}\n"
            + module_loop()
            + 'echo "MODULES=$MODULES"\n'
        )
        done = subprocess.run(["bash", str(script), str(self.project)],
                              env=env or self.env, text=True, capture_output=True)
        output = done.stdout + done.stderr
        modules = re.findall(r"^MODULES=(.*)$", done.stdout, re.M)
        return done.returncode, output, modules[-1] if modules else None

    def checked_out(self):
        return self.git(self.module, "rev-parse", "HEAD").strip()

    def assert_on_pin(self, status, output):
        self.assertEqual(status, 0, output)
        self.assertEqual(self.checked_out(), self.commits["pin"], output)
        recorded = self.git(self.project, "ls-files", "-s", "--", self.module_path).split()[1]
        self.assertEqual(recorded, self.commits["pin"], "the recorded pin was overwritten")
        self.assertEqual(self.git(self.project, "diff", "--cached", "--name-only"), "",
                         "the build left staged changes behind")
        self.assertTrue((self.module / "zephyr" / "module.yml").is_file())

    def cut_git_metadata(self):
        """The container's module cache: files kept, gitdir the .git file names gone."""
        shutil.rmtree(self.project / ".git" / "modules" / self.module_path)

    def test_clean_checkout_at_the_pin_is_left_there(self):
        status, output, modules = self.run_loop()
        self.assert_on_pin(status, output)
        self.assertEqual(modules, str(self.module))

    def test_clean_checkout_behind_the_pin_moves_to_it(self):
        self.git(self.module, "checkout", "-q", self.commits["old"])
        self.assert_on_pin(*self.run_loop()[:2])

    def test_missing_module_is_added_at_the_pin_not_the_default_branch(self):
        self.git(self.project, "submodule", "deinit", "-q", "-f", self.module_path)
        shutil.rmtree(self.module, ignore_errors=True)
        shutil.rmtree(self.project / ".git" / "modules" / self.module_path)
        self.assert_on_pin(*self.run_loop()[:2])

    def test_cached_module_whose_git_metadata_is_gone_is_repaired(self):
        # The build container's state: a complete Zephyr module whose .git file
        # points into a repository the container does not have.
        self.cut_git_metadata()
        self.assertTrue((self.module / "zephyr" / "module.yml").is_file())
        self.assertNotEqual(self.git_ok(self.module, "rev-parse", "--git-dir"), 0)
        status, output, _ = self.run_loop()
        self.assert_on_pin(status, output)
        # The repair deletes the copy, and git cannot say whether it had edits.
        self.assertIn("discarded", output)

    def test_cached_module_with_no_git_file_at_all_is_repaired(self):
        # Without a .git of its own, git would climb to the project repository.
        self.cut_git_metadata()
        (self.module / ".git").unlink()
        self.assert_on_pin(*self.run_loop()[:2])

    def test_a_git_failure_that_is_not_missing_metadata_keeps_the_cache(self):
        # Unrecognised trouble is reported by the update and must not delete
        # anything: only the two states where the metadata is not there do.
        (self.project / ".git" / "modules" / self.module_path / "HEAD").write_text("garbage\n")
        (self.module / "VERSION").write_text("edited\n")
        status, output, _ = self.run_loop()
        self.assertNotEqual(status, 0, output)
        self.assertEqual((self.module / "VERSION").read_text(), "edited\n")
        self.assertTrue((self.module / "zephyr" / "module.yml").is_file())

    def test_broken_cached_module_without_module_yml_is_repaired(self):
        self.cut_git_metadata()
        (self.module / "zephyr" / "module.yml").unlink()
        self.assert_on_pin(*self.run_loop()[:2])

    def test_local_edits_to_a_tracked_file_are_kept(self):
        self.git(self.module, "checkout", "-q", self.commits["old"])
        (self.module / "VERSION").write_text("edited\n")
        status, output, modules = self.run_loop()
        self.assertEqual(status, 0, output)
        self.assertIn("uncommitted changes", output)
        self.assertEqual(self.checked_out(), self.commits["old"])
        self.assertEqual((self.module / "VERSION").read_text(), "edited\n")
        self.assertEqual(modules, str(self.module))

    def test_unreachable_remote_keeps_the_cache_and_says_the_pin_is_not_enforced(self):
        self.cut_git_metadata()
        status, output, modules = self.run_loop(git_env(self.tmp / "nowhere", self.remote_url))
        self.assertEqual(status, 0, output)
        self.assertIn("NOT enforced", output)
        self.assertTrue((self.module / "zephyr" / "module.yml").is_file())
        self.assertEqual(modules, str(self.module))

    def test_an_explicit_revision_bypasses_the_pin(self):
        script = self.tmp / "explicit.sh"
        script.write_text(
            'cd "$1" || exit 1\nPROJECT_DIR=$(pwd)\n'
            f"MODULES={self.module_name}:{self.commits['old']}\n"
            + module_loop() + 'echo "MODULES=$MODULES"\n')
        done = subprocess.run(["bash", str(script), str(self.project)], env=self.env,
                              text=True, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.checked_out(), self.commits["old"])

    def git_ok(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, env=self.env,
                              capture_output=True).returncode


class LayerHUDPinTest(ModulePinTest):
    module_name = "rafaelromao/zmk-layer-hud"


if __name__ == "__main__":
    unittest.main()
