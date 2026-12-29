"""Exercise release metadata changes in an isolated copy, never the checkout."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def copy_project(root):
    for name in ("library.json", "CMakeLists.txt", "idf_component.yml", "Doxyfile",
                 "include/TMP1x2/Version.h", "scripts/generate_version.py"):
        destination = root / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, destination)


class VersionSyncTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("git"), "Git is required for build identity tests")
    def test_build_identity_belongs_to_the_project(self):
        with tempfile.TemporaryDirectory(prefix="tmp1x2-identity-") as directory:
            root = Path(directory) / "checkout"
            copy_project(root)
            identity = runpy.run_path(str(root / "scripts/generate_version.py"))["_get_git_info"]
            self.assertEqual(identity(root), ("unknown", "unknown"))

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, text=True, timeout=10).strip()

            git("init", "--quiet")
            self.assertEqual(identity(root), ("unknown", "unknown"))
            git("add", "library.json")
            git("-c", "user.name=TMP1x2 test", "-c", "user.email=test@example.com",
                "commit", "--quiet", "-m", "Test checkout")
            commit = git("rev-parse", "--short", "HEAD")
            self.assertEqual(identity(root), (commit, "clean"))
            self.assertEqual(identity(root / "scripts"), ("unknown", "unknown"))
            (root / "library.json").write_text("{}\n", encoding="utf-8")
            self.assertEqual(identity(root), (commit, "dirty"))

    def test_version_change_updates_all_build_systems(self):
        with tempfile.TemporaryDirectory(prefix="tmp1x2-version-") as directory:
            root = Path(directory)
            copy_project(root)

            metadata = json.loads((root / "library.json").read_text(encoding="utf-8"))
            metadata["version"] = "2.7.13"
            (root / "library.json").write_text(json.dumps(metadata), encoding="utf-8")

            def run(command):
                return subprocess.run(
                    [sys.executable, str(root / "scripts/generate_version.py"), command],
                    cwd=root, capture_output=True, text=True, check=False,
                )

            stale = run("check")
            self.assertEqual(stale.returncode, 1, stale.stdout + stale.stderr)
            self.assertIn("CMakeLists.txt", stale.stdout)
            self.assertIn("Doxyfile", stale.stdout)
            synced = run("sync")
            self.assertEqual(synced.returncode, 0, synced.stdout + synced.stderr)
            current = run("check")
            self.assertEqual(current.returncode, 0, current.stdout + current.stderr)
            self.assertIn("project(TMP1x2 VERSION 2.7.13 LANGUAGES CXX)",
                          (root / "CMakeLists.txt").read_text(encoding="utf-8"))
            self.assertIn('version: "2.7.13"',
                          (root / "idf_component.yml").read_text(encoding="utf-8"))
            self.assertIn('#define TMP1X2_VERSION_STRING "2.7.13"',
                          (root / "include/TMP1x2/Version.h").read_text(encoding="utf-8"))
            self.assertRegex((root / "Doxyfile").read_text(encoding="utf-8"),
                             r'(?m)^PROJECT_NUMBER\s*=\s*"2\.7\.13"\s*$')


if __name__ == "__main__":
    unittest.main()
