"""Compile and run the actual C++ enrollment policy on the host."""

from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class PairingWindowTest(unittest.TestCase):
    def test_pairing_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "pairing-window-test"
            subprocess.run(
                ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                 str(HERE / "test_pairing_window.cc"), "-o", str(binary)],
                check=True,
            )
            subprocess.run([str(binary)], check=True)


if __name__ == "__main__":
    unittest.main()
