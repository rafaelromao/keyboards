"""Execute the production circular gesture state machine on the host compiler."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRIVER = ROOT / "zmk/keyboards/bastardkb/dilemma/drivers/input"


class CircularGestureTests(unittest.TestCase):
    def test_gesture_state_machine(self):
        cc = shutil.which("cc") or shutil.which("gcc")
        if not cc:
            self.skipTest("no C compiler")
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "circular"
            subprocess.run([cc, "-std=c11", "-Wall", "-Wextra", "-Werror",
                            "-I", str(DRIVER), str(DRIVER / "pinnacle_circular.c"),
                            str(Path(__file__).with_name("dilemma_circular_cases.c")),
                            "-o", str(executable)], check=True)
            subprocess.run([str(executable)], check=True)


if __name__ == "__main__":
    unittest.main()
