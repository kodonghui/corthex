"""Exercise the workspace launcher without touching a Docker daemon."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

try:
    import fcntl
except ImportError:
    fcntl = None


ROOT = Path(__file__).resolve().parent.parent


@unittest.skipUnless(fcntl and sys.platform.startswith("linux") and shutil.which("flock"),
                     "requires Linux flock")
class DevNetworkLockTest(unittest.TestCase):
    def test_image_build_does_not_hold_network_allocation_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text(
                "#!/bin/sh\n"
                "case \"$1 $2\" in\n"
                "  'image inspect') exit 1 ;;\n"
                "  'network ls') exit 0 ;;\n"
                "esac\n"
                "case \" $* \" in\n"
                "  *' build dev '*|*' up -d --wait dev '*) touch \"$HOME/building\"; "
                "while [ ! -f \"$HOME/release\" ]; do sleep 0.1; done ;;\n"
                "esac\n"
                "exit 0\n", encoding="utf-8")
            docker.chmod(0o755)
            ip = bin_dir / "ip"
            ip.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
            ip.chmod(0o755)
            df = bin_dir / "df"
            df.write_text("#!/bin/sh\nprintf 'Filesystem blocks used available capacity mount\\n"
                          "/dev/test 99999999 1 99999999 1%% /\\n'\n", encoding="utf-8")
            df.chmod(0o755)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath)
            env.pop("XDG_STATE_HOME", None)
            proc = subprocess.Popen([str(checkout / "dev"), "setup"], cwd=str(checkout),
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                deadline = time.monotonic() + 30
                while not (root / "building").exists() and proc.poll() is None:
                    if time.monotonic() >= deadline:
                        self.fail("image build did not start")
                    time.sleep(0.05)
                self.assertTrue((root / "building").exists(), "image build did not start")
                lock = root / ".local/state/seoul-dev/network.lock"
                lock.parent.mkdir(parents=True, exist_ok=True)
                with lock.open("a") as handle:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    fcntl.flock(handle, fcntl.LOCK_UN)
            finally:
                (root / "release").touch()
                try:
                    _, stderr = proc.communicate(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    _, stderr = proc.communicate()
                    self.fail("launcher did not finish after the build was released")
            self.assertEqual(proc.returncode, 0, stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
