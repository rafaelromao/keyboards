"""Build-time layout selection and path isolation contracts."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "scripts/layout.sh"
sys.path.insert(0, str(ROOT / "zmk/tests"))
import native_keymap  # noqa: E402


def run_helper(script):
    return subprocess.run(
        ["bash", "-c", f"source {HELPER}; {script}"],
        text=True,
        capture_output=True,
    )


class LayoutHelperTests(unittest.TestCase):
    def test_romak_is_the_supported_default(self):
        result = run_helper("layout_validate romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_caster_is_supported(self):
        result = run_helper("layout_validate caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_the_qmk_make_variable_selects_only_non_default_layouts(self):
        self.assertEqual(run_helper("layout_qmk_flag caster").stdout, "RR_LAYOUT=caster")
        self.assertEqual(run_helper("layout_qmk_flag romak").stdout, "")

    def test_unknown_layout_is_rejected(self):
        result = run_helper("layout_validate qwerty")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown layout", result.stderr)
        self.assertIn("qwerty", result.stderr)

    def test_missing_layout_is_rejected(self):
        result = run_helper("layout_validate")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing layout value", result.stderr)

    def test_romak_has_no_path_suffix(self):
        result = run_helper("layout_suffix romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_non_default_layout_has_an_isolated_path_suffix(self):
        result = run_helper("layout_suffix caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "-caster")


class ZmkLayoutTests(unittest.TestCase):
    """Run zmk.sh against stub git/west so selection is observed without a build."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/zmk.sh", self.root / "scripts/zmk.sh")
        shutil.copy(HELPER, self.root / "scripts/layout.sh")
        (self.root / "modules/zmkfirmware/zmk").mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.logs = self.root / "logs"
        self.logs.mkdir()
        (self.bin / "git").write_text(
            "#!/bin/bash\n"
            'printf "git %s\\n" "$*" >> "$STUB_LOG_DIR/git.log"\n'
            "case \"$1\" in\n"
            "  rev-parse) printf 'deadbeef\\n' ;;\n"
            "  symbolic-ref) exit 1 ;;\n"
            "esac\n"
            "exit 0\n"
        )
        (self.bin / "west").write_text(
            "#!/bin/bash\n"
            'printf "west %s\\n" "$*" >> "$STUB_LOG_DIR/west.log"\n'
            "if [[ \"$1\" == \"build\" ]]; then\n"
            "  previous=\"\"\n"
            "  for argument in \"$@\"; do\n"
            "    if [[ \"$previous\" == \"--build-dir\" ]]; then\n"
            "      mkdir -p \"$argument/zephyr\"\n"
            "      : > \"$argument/zephyr/zmk.uf2\"\n"
            "    fi\n"
            "    previous=\"$argument\"\n"
            "  done\n"
            "fi\n"
            "exit 0\n"
        )
        for command in ("git", "west"):
            (self.bin / command).chmod(0o755)

    def tearDown(self):
        self.directory.cleanup()

    def run_zmk(self, *args):
        for log in ("west.log", "git.log"):
            (self.logs / log).unlink(missing_ok=True)
        result = subprocess.run(
            ["bash", "scripts/zmk.sh", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PATH": f"{self.bin}:{os.environ['PATH']}",
                "STUB_LOG_DIR": str(self.logs),
            },
        )
        west = (self.logs / "west.log").read_text() if (self.logs / "west.log").exists() else ""
        git = (self.logs / "git.log").read_text() if (self.logs / "git.log").exists() else ""
        artifacts = sorted(path.name for path in (self.root / "build/artifacts").glob("*.uf2"))
        return result, west, git, artifacts

    def test_default_build_and_explicit_romak_are_equivalent(self):
        default, default_west, default_git, default_artifacts = self.run_zmk("rafaelromao/diamond", "cl")
        explicit, explicit_west, explicit_git, explicit_artifacts = self.run_zmk(
            "--layout", "romak", "rafaelromao/diamond", "cl"
        )
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(explicit_west, default_west)
        self.assertEqual(explicit_git, default_git)
        self.assertEqual(explicit_artifacts, default_artifacts)
        self.assertEqual(default_artifacts, ["diamond_central_left-zmk.uf2"])
        self.assertIn("Layout: romak", default.stdout)
        self.assertIn("Layout: romak", explicit.stdout)

    def test_selector_forms_are_accepted_before_and_after_positionals(self):
        forms = [
            ("rafaelromao/diamond", "cl", "--layout", "romak"),
            ("rafaelromao/diamond", "cl", "--layout=romak"),
            ("rafaelromao/diamond", "cl", "-l", "romak"),
            ("--layout", "romak", "rafaelromao/diamond", "cl"),
        ]
        expected = self.run_zmk("rafaelromao/diamond", "cl")[1]
        for args in forms:
            with self.subTest(args=args):
                result, west, _, artifacts = self.run_zmk(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(west, expected)
                self.assertEqual(artifacts, ["diamond_central_left-zmk.uf2"])

    def test_caster_builds_with_the_layout_flag_and_its_own_paths(self):
        result, west, _, artifacts = self.run_zmk("rafaelromao/diamond", "cl", "--layout", "caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("-DDTS_EXTRA_CPPFLAGS=-DLAYOUT_CASTER", west)
        self.assertIn("build/diamond_central_left-caster", west)
        self.assertEqual(artifacts, ["diamond_central_left-caster-zmk.uf2"])
        self.assertIn("Layout: caster", result.stdout)

    def test_caster_builds_print_no_pending_note(self):
        result, _, _, _ = self.run_zmk("rafaelromao/diamond", "cl", "--layout", "caster")
        self.assertNotIn("ZMK only", result.stderr)
        self.assertNotIn("#49", result.stderr)

    def test_romak_builds_carry_no_layout_flag_and_no_warning(self):
        result, west, _, _ = self.run_zmk("rafaelromao/diamond", "cl")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("LAYOUT_CASTER", west)
        self.assertNotIn("caster", result.stderr)

    def test_unknown_and_missing_layouts_fail_before_any_build_side_effect(self):
        for args, message in (
            (("rafaelromao/diamond", "cl", "--layout", "qwerty"), "Unknown layout"),
            (("--layout",), "Missing layout value"),
            (("--layout=",), "Missing layout value"),
        ):
            with self.subTest(args=args):
                result, west, git, artifacts = self.run_zmk(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(west, "")
                self.assertEqual(git, "")
                self.assertEqual(artifacts, [])

    def test_usage_documents_the_selector(self):
        result = subprocess.run(
            ["bash", "scripts/zmk.sh", "-h"], cwd=self.root, text=True, capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--layout", result.stdout)
        self.assertIn("romak", result.stdout)


class BuildEntryPointLayoutTests(unittest.TestCase):
    """b.sh stays self-contained while forwarding the explicit selector."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/b.sh", self.root / "scripts/b.sh")
        (self.root / "scripts/zmk.sh").write_text(
            "#!/bin/bash\n"
            '[[ -n "${STUB_MARKER:-}" ]] && : > "$STUB_MARKER"\n'
            'printf "ZMK %s\\n" "$*"\n'
        )
        (self.root / "scripts/qmk-build.sh").write_text(
            "#!/bin/bash\n"
            'printf "QMK %s\\n" "$*"\n'
        )
        for script in ("zmk.sh", "qmk-build.sh"):
            (self.root / "scripts" / script).chmod(0o755)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        (self.bin / "qmk").write_text("#!/bin/bash\nexit 0\n")
        (self.bin / "qmk").chmod(0o755)
        self.marker = self.root / "zmk-ran"

    def tearDown(self):
        self.directory.cleanup()

    def run_b(self, *args):
        return subprocess.run(
            ["bash", "scripts/b.sh", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PATH": f"{self.bin}:{os.environ['PATH']}",
                "ZMK_DONGLE_DISPLAY_MODULE": "/display-module",
                "STUB_MARKER": str(self.marker),
            },
        )

    def test_default_invocation_does_not_add_a_layout_argument(self):
        result = self.run_b("rommana")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("--layout", result.stdout)
        self.assertNotIn("-l ", result.stdout)

    def test_explicit_romak_is_forwarded_to_zmk(self):
        for args in (
            ("rommana", "--layout", "romak"),
            ("rommana", "--layout=romak"),
            ("--layout", "romak", "rommana"),
            ("rommana", "-l", "romak"),
        ):
            with self.subTest(args=args):
                result = self.run_b(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("--layout romak", result.stdout)
                self.assertEqual(result.stdout.count("ZMK "), 1)

    def test_complete_build_preserves_layout_around_complete_flag(self):
        default = self.run_b("rommana", "-c")
        self.assertEqual(default.returncode, 0, default.stderr)
        default_calls = [line for line in default.stdout.splitlines() if line.startswith("ZMK ")]
        self.assertGreaterEqual(len(default_calls), 1)
        for args in (
            ("rommana", "-c", "--layout", "romak"),
            ("rommana", "-c", "--layout=romak"),
            ("--layout", "romak", "rommana", "-c"),
            ("-l", "romak", "rommana", "-c"),
        ):
            with self.subTest(args=args):
                result = self.run_b(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                explicit_calls = [line for line in result.stdout.splitlines() if line.startswith("ZMK ")]
                self.assertEqual(len(explicit_calls), len(default_calls))
                for line in explicit_calls:
                    self.assertTrue(line.endswith(" --layout romak"), line)
                self.assertEqual(
                    [line[: -len(" --layout romak")] for line in explicit_calls],
                    default_calls,
                )

    def test_caster_is_forwarded_to_zmk_keyboards(self):
        for args in (("rommana", "--layout", "caster"), ("--layout=caster", "rommana"), ("rommana", "-l", "caster")):
            with self.subTest(args=args):
                result = self.run_b(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("--layout caster", result.stdout)

    def test_caster_is_forwarded_to_the_qmk_boards_and_all(self):
        for keyboard in ("bm40", "xd75", "all"):
            with self.subTest(keyboard=keyboard):
                result = self.run_b(keyboard, "--layout", "caster")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("QMK ", result.stdout)
                self.assertIn("--layout caster", result.stdout)

    def test_unknown_layouts_fail_before_zmk_runs(self):
        self.marker.unlink(missing_ok=True)
        result = self.run_b("rommana", "--layout", "qwerty")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown layout", result.stderr)
        self.assertFalse(self.marker.exists())

    def test_qmk_path_preserves_layout_and_pristine(self):
        result = self.run_b("bm40", "-p", "-v", "--layout", "romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("QMK bm40 -p --layout romak", result.stdout)
        self.assertNotIn("ZMK ", result.stdout)
        self.assertNotIn("-v", result.stdout)

    def test_usage_documents_the_selector(self):
        result = self.run_b("-h")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--layout", result.stdout)
        self.assertIn("romak", result.stdout)


class QmkBuildLayoutTests(unittest.TestCase):
    """qmk-build.sh validates before fetching and isolates non-default artifacts."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/qmk-build.sh", self.root / "scripts/qmk-build.sh")
        shutil.copy(HELPER, self.root / "scripts/layout.sh")
        (self.root / "modules/qmk/qmk_firmware").mkdir(parents=True)
        (self.root / "modules/qmk/qmk_firmware/Makefile").write_text("")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.logs = self.root / "logs"
        self.logs.mkdir()
        (self.bin / "git").write_text(
            "#!/bin/bash\n"
            'printf "git %s\\n" "$*" >> "$STUB_LOG_DIR/git.log"\n'
            "exit 0\n"
        )
        (self.bin / "make").write_text("#!/bin/bash\nexit 0\n")
        (self.bin / "qmk").write_text(
            "#!/bin/bash\n"
            'printf "qmk %s\\n" "$*" >> "$STUB_LOG_DIR/qmk.log"\n'
            "if [[ \"$1\" == \"compile\" ]]; then\n"
            "  board=\"\" keymap=\"\"\n"
            "  while [[ $# -gt 0 ]]; do\n"
            "    case \"$1\" in\n"
            "      -kb) board=\"$2\"; shift 2 ;;\n"
            "      -km) keymap=\"$2\"; shift 2 ;;\n"
            "      *) shift ;;\n"
            "    esac\n"
            "  done\n"
            "  mkdir -p \"$QMK_USERSPACE\" \"$QMK_HOME/.build/obj_${board//\\//_}_${keymap}\"\n"
            "  : > \"$QMK_USERSPACE/${board//\\//_}_${keymap}.hex\"\n"
            "fi\n"
            "exit 0\n"
        )
        for command in ("git", "make", "qmk"):
            (self.bin / command).chmod(0o755)

    def tearDown(self):
        self.directory.cleanup()

    def run_build(self, *args):
        for log in ("git.log", "qmk.log"):
            (self.logs / log).unlink(missing_ok=True)
        result = subprocess.run(
            ["bash", "scripts/qmk-build.sh", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PATH": f"{self.bin}:{os.environ['PATH']}",
                "STUB_LOG_DIR": str(self.logs),
            },
        )
        qmk = (self.logs / "qmk.log").read_text() if (self.logs / "qmk.log").exists() else ""
        git = (self.logs / "git.log").read_text() if (self.logs / "git.log").exists() else ""
        artifacts = sorted(path.name for path in (self.root / "build/artifacts").glob("*.hex"))
        return result, qmk, git, artifacts

    def test_default_build_and_explicit_romak_are_equivalent(self):
        default, default_qmk, default_git, default_artifacts = self.run_build("bm40")
        explicit, explicit_qmk, explicit_git, explicit_artifacts = self.run_build("bm40", "--layout", "romak")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(explicit_qmk, default_qmk)
        self.assertEqual(explicit_git, default_git)
        self.assertEqual(explicit_artifacts, default_artifacts)
        self.assertEqual(default_artifacts, ["kprepublic_bm40hsrgb_rev1_rafaelromao.hex"])

    def test_selector_forms_are_accepted_before_and_after_the_target(self):
        expected = self.run_build("bm40")[1]
        for args in (
            ("bm40", "--layout=romak"),
            ("bm40", "-l", "romak"),
            ("--layout", "romak", "bm40"),
        ):
            with self.subTest(args=args):
                result, qmk, _, artifacts = self.run_build(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(qmk, expected)
                self.assertEqual(artifacts, ["kprepublic_bm40hsrgb_rev1_rafaelromao.hex"])

    def test_caster_compiles_with_its_make_variable_and_its_own_artifact(self):
        result, qmk, _, artifacts = self.run_build("bm40", "--layout", "caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("-e RR_LAYOUT=caster", qmk)
        self.assertEqual(artifacts, ["kprepublic_bm40hsrgb_rev1_rafaelromao-caster.hex"])
        romak_qmk = self.run_build("bm40")[1]
        self.assertNotIn("RR_LAYOUT", romak_qmk)
        self.assertNotIn("-e ", romak_qmk)

    def test_switching_layouts_discards_the_previous_layouts_objects(self):
        objects = self.root / "modules/qmk/qmk_firmware/.build/obj_kprepublic_bm40hsrgb_rev1_rafaelromao"
        objects.mkdir(parents=True)
        (objects / "keymap.o").write_text("")
        self.run_build("bm40", "--layout", "caster")
        self.assertFalse((objects / "keymap.o").exists())

    def test_rebuilding_the_same_layout_keeps_its_objects(self):
        objects = self.root / "modules/qmk/qmk_firmware/.build/obj_kprepublic_bm40hsrgb_rev1_rafaelromao"
        objects.mkdir(parents=True)
        (objects / "keymap.o").write_text("")
        self.run_build("bm40", "--layout", "caster")
        (objects / "keymap.o").write_text("")
        self.run_build("bm40", "--layout", "caster")
        self.assertTrue((objects / "keymap.o").exists())
        self.assertEqual((objects / ".rr-layout").read_text(), "caster")

    def test_unknown_and_missing_layouts_fail_before_side_effects(self):
        for args, message in (
            (("bm40", "--layout", "qwerty"), "Unknown layout"),
            (("--layout",), "Missing layout value"),
        ):
            with self.subTest(args=args):
                result, qmk, git, artifacts = self.run_build(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(qmk, "")
                self.assertEqual(git, "")
                self.assertEqual(artifacts, [])

    def test_usage_documents_the_selector(self):
        result = subprocess.run(
            ["bash", "scripts/qmk-build.sh"], cwd=self.root, text=True, capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--layout", result.stdout)
        self.assertIn("romak", result.stdout)


class QmkWrapperLayoutTests(unittest.TestCase):
    """qmk.sh rejects bad layouts before starting a podman container."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/qmk.sh", self.root / "scripts/qmk.sh")
        shutil.copy(HELPER, self.root / "scripts/layout.sh")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.logs = self.root / "logs"
        self.logs.mkdir()
        (self.bin / "podman").write_text(
            "#!/bin/bash\n"
            'printf "podman %s\\n" "$*" >> "$STUB_LOG_DIR/podman.log"\n'
            "exit 0\n"
        )
        (self.bin / "podman").chmod(0o755)

    def tearDown(self):
        self.directory.cleanup()

    def run_qmk(self, *args):
        (self.logs / "podman.log").unlink(missing_ok=True)
        result = subprocess.run(
            ["bash", "scripts/qmk.sh", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PATH": f"{self.bin}:{os.environ['PATH']}",
                "STUB_LOG_DIR": str(self.logs),
            },
        )
        podman = (self.logs / "podman.log").read_text() if (self.logs / "podman.log").exists() else ""
        return result, podman

    def test_caster_starts_the_container_with_the_selector(self):
        result, podman = self.run_qmk("bm40", "--layout", "caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qmk-build.sh bm40 --layout caster", podman)

    def test_bad_layouts_fail_before_podman_starts(self):
        for args, message in (
            (("bm40", "--layout", "qwerty"), "Unknown layout"),
            (("--layout",), "Missing layout value"),
        ):
            with self.subTest(args=args):
                result, podman = self.run_qmk(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(podman, "")

    def test_romak_still_starts_the_container(self):
        result, podman = self.run_qmk("bm40", "--layout", "romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("podman run", podman)


class NativeKeymapLayoutTests(unittest.TestCase):
    def test_romak_resolves_the_existing_keymap_and_snapshot(self):
        self.assertEqual(native_keymap.layers("romak"), native_keymap.layers())
        self.assertEqual(native_keymap.snapshot_path("romak"), native_keymap.SNAPSHOT)
        self.assertEqual(len(native_keymap.layers("romak")), 31)

    def test_caster_resolves_its_own_keymap_and_snapshot(self):
        self.assertEqual(native_keymap.snapshot_path("caster").name, "keymap.caster.snapshot.jsonl")
        self.assertEqual(len(native_keymap.layers("caster")), 31)
        self.assertNotEqual(native_keymap.layers("caster"), native_keymap.layers("romak"))

    def test_native_build_and_script_select_caster_with_the_same_flag(self):
        flag = native_keymap.validate_layout("caster")["cpp_flags"]
        self.assertEqual(native_keymap.validate_layout("romak")["cpp_flags"], [])
        self.assertEqual(flag, ["-D" + run_helper("layout_dts_flag caster").stdout])
        self.assertEqual(run_helper("layout_dts_flag romak").stdout, "")

    def test_unknown_layout_is_rejected(self):
        with self.assertRaises(SystemExit) as raised:
            native_keymap.validate_layout("qwerty")
        self.assertIn("Unknown layout", str(raised.exception))

    def test_missing_layout_is_rejected(self):
        with self.assertRaises(SystemExit) as raised:
            native_keymap.validate_layout("")
        self.assertIn("Missing layout value", str(raised.exception))


class TestZmkLayoutTests(unittest.TestCase):
    """test-zmk.sh validates first and passes the layout to the native test."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/test-zmk.sh", self.root / "scripts/test-zmk.sh")
        shutil.copy(HELPER, self.root / "scripts/layout.sh")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.logs = self.root / "logs"
        self.logs.mkdir()
        (self.bin / "python3").write_text(
            "#!/bin/bash\n"
            'printf "python3 %s\\n" "$*" >> "$STUB_LOG_DIR/python.log"\n'
            "exit 0\n"
        )
        (self.bin / "python3").chmod(0o755)

    def tearDown(self):
        self.directory.cleanup()

    def run_tests(self, *args):
        (self.logs / "python.log").unlink(missing_ok=True)
        result = subprocess.run(
            ["bash", "scripts/test-zmk.sh", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PATH": f"{self.bin}:{os.environ['PATH']}",
                "STUB_LOG_DIR": str(self.logs),
            },
        )
        calls = (self.logs / "python.log").read_text() if (self.logs / "python.log").exists() else ""
        return result, calls

    def test_default_and_explicit_romak_pass_the_same_layout_and_build_dir(self):
        default, default_calls = self.run_tests()
        explicit, explicit_calls = self.run_tests("--layout", "romak")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(explicit_calls, default_calls)
        self.assertIn("--layout romak", default_calls)
        self.assertIn("--build-dir", default_calls)
        self.assertIn("build/zmk-tests", default_calls)

    def test_selector_forms_are_accepted(self):
        for args in (("--layout=romak",), ("-l", "romak")):
            with self.subTest(args=args):
                result, calls = self.run_tests(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("--layout romak", calls)

    def test_caster_runs_the_native_test_with_its_own_build_dir(self):
        result, calls = self.run_tests("--layout", "caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--layout caster", calls)
        self.assertIn("build/zmk-tests-caster", calls)
        self.assertNotIn("ZMK only", result.stderr)

    def test_unknown_and_missing_layouts_fail_before_python_runs(self):
        for args, message in (
            (("--layout", "qwerty"), "Unknown layout"),
            (("--layout",), "Missing layout value"),
        ):
            with self.subTest(args=args):
                result, calls = self.run_tests(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(calls, "")


if __name__ == "__main__":
    unittest.main()
