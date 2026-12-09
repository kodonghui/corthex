"""Exercise the workspace launcher without touching a Docker daemon."""
import json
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
    def test_existing_host_settings_get_a_read_only_override_without_creating_them(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text("#!/bin/sh\ncase \"$1 $2\" in\n"
                              "  'info --format') printf '[\"name=rootless\"]\\n'; exit 0 ;;\n"
                              "  'network ls') exit 0 ;;\nesac\n"
                              "case \"$1\" in compose) printf '%s\\n' \"$*\" >> \"$HOME/compose-calls\" ;; esac\n"
                              "exit 0\n", encoding="utf-8")
            docker.chmod(0o755)
            ip = bin_dir / "ip"
            ip.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
            ip.chmod(0o755)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath)
            env.pop("XDG_STATE_HOME", None)
            settings = checkout / ".claude" / "settings.local.json"
            calls = root / "compose-calls"
            subprocess.run([str(checkout / "dev"), "status"], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            self.assertFalse(settings.parent.exists())
            self.assertFalse((checkout / ".codex").exists())
            calls.unlink()
            subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            self.assertFalse(settings.exists())
            overrides = list((root / ".local/state/seoul-dev/mounts").glob("*.json"))
            self.assertEqual(len(overrides), 1)
            volumes = json.loads(overrides[0].read_text())["services"]["dev"]["volumes"]
            self.assertEqual({v["source"] for v in volumes},
                             {str(checkout / ".claude"), str(checkout / ".codex")})
            self.assertFalse((checkout / ".mcp.json").exists())
            self.assertFalse((checkout / ".envrc").exists())
            calls.unlink()
            settings.write_text("{}\n", encoding="utf-8")
            (checkout / ".mcp.json").write_text("{}\n", encoding="utf-8")
            subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            volumes = json.loads(overrides[0].read_text())["services"]["dev"]["volumes"]
            self.assertEqual({v["source"] for v in volumes},
                             {str(checkout / ".claude"), str(checkout / ".codex"),
                              str(checkout / ".mcp.json")})
            self.assertTrue(all(v["source"] == v["target"] and v["read_only"]
                                and not v["bind"]["create_host_path"] for v in volumes))
            self.assertTrue(all(str(overrides[0]) in line
                                for line in calls.read_text(encoding="utf-8").splitlines()))
            self.assertEqual(settings.read_text(encoding="utf-8"), "{}\n")
            nested_link = settings.parent / "escape"
            nested_link.symlink_to(root, target_is_directory=True)
            calls.unlink()
            result = subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout),
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"host execution setting contains a symlink", result.stderr)
            self.assertFalse(calls.exists())
            nested_link.unlink()
            settings.unlink()
            settings.parent.rmdir()
            settings.parent.symlink_to(root, target_is_directory=True)
            result = subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout),
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"host execution setting is a symlink", result.stderr)
            self.assertFalse(calls.exists())

    def test_setup_runs_again_when_the_container_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            setup_dir = checkout / "docker"
            setup_dir.mkdir()
            (setup_dir / "dev-setup.sh").write_text("exit 0\n", encoding="utf-8")
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text("#!/bin/sh\ncase \"$1 $2\" in\n"
                              "  'info --format') printf '[\"name=rootless\"]\\n'; exit 0 ;;\n"
                              "  'network ls') exit 0 ;;\nesac\n"
                              "case \" $* \" in\n"
                              "  *' ps -q dev '*) cat \"$HOME/container-id\" ;;\n"
                              "  *' exec -T '*) printf 'setup\\n' >> \"$HOME/setup-calls\" ;;\n"
                              "esac\nexit 0\n", encoding="utf-8")
            docker.chmod(0o755)
            ip = bin_dir / "ip"
            ip.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
            ip.chmod(0o755)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath)
            env.pop("XDG_STATE_HOME", None)
            container_id = root / "container-id"
            container_id.write_text("first\n", encoding="utf-8")
            for identity in ("first", "first", "second"):
                container_id.write_text(identity + "\n", encoding="utf-8")
                subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout), env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            self.assertEqual((root / "setup-calls").read_text(encoding="utf-8").splitlines(),
                             ["setup", "setup"])

    def test_down_clears_ready_markers_only_after_success(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text("#!/bin/sh\ncase \" $* \" in *' down '*) "
                              "[ \"${FAIL_DOWN:-0}\" = 0 ] || exit 1 ;; esac\nexit 0\n",
                              encoding="utf-8")
            docker.chmod(0o755)
            ip = bin_dir / "ip"
            ip.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
            ip.chmod(0o755)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath)
            env.pop("XDG_STATE_HOME", None)
            state = root / ".local/state/seoul-dev"
            state.mkdir(parents=True)
            import hashlib
            pathhash = hashlib.sha256(str(checkout).encode()).hexdigest()[:8]
            marker = state / ("checkout-checkout-" + pathhash + "-digest.ready")
            marker.touch()
            (checkout / ".claude").symlink_to(root, target_is_directory=True)
            failed = subprocess.run([str(checkout / "dev"), "down"], cwd=str(checkout),
                                    env=dict(env, FAIL_DOWN="1"), stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, timeout=30)
            self.assertNotEqual(failed.returncode, 0)
            self.assertTrue(marker.exists())
            subprocess.run([str(checkout / "dev"), "down"], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            self.assertFalse(marker.exists())

    def test_host_helpers_ignore_a_sourceless_module_in_the_workspace(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            marker = root / "injected"
            bait = checkout / "json.py"
            bait.write_text("from pathlib import Path\nPath(%r).touch()\n" % str(marker), encoding="utf-8")
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text("#!/bin/sh\ncase \"$1 $2\" in\n"
                              "  'info --format') printf '[\"name=rootless\"]\\n'; exit 0 ;;\n"
                              "  'network ls') exit 0 ;;\nesac\nexit 0\n", encoding="utf-8")
            docker.chmod(0o755)
            ip = bin_dir / "ip"
            ip.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
            ip.chmod(0o755)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath)
            env.pop("XDG_STATE_HOME", None)
            subprocess.run(["python3", "-I", "-c",
                            "import py_compile,sys; py_compile.compile(sys.argv[1], cfile=sys.argv[2], doraise=True)",
                            str(bait), str(checkout / "json.pyc")], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            bait.unlink()
            subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            self.assertFalse(marker.exists())
            subprocess.run([str(checkout / "dev-network"), "checkout"], cwd=str(checkout), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            subprocess.run([str(checkout / "dev-host-mounts"), str(checkout), "checkout"],
                           cwd=str(checkout), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=30, check=True)
            self.assertFalse(marker.exists())

    def test_run_uses_the_physical_workspace_and_rejects_outside(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text("#!/bin/sh\ncase \"$1 $2\" in\n"
                              "  'info --format') printf '[\"name=rootless\"]\\n'; exit 0 ;;\n"
                              "  'network ls') exit 0 ;;\nesac\n"
                              "case \" $* \" in *' exec '*) printf '%s\\n' \"$@\" > \"$HOME/exec-args\" ;; esac\n"
                              "exit 0\n", encoding="utf-8")
            docker.chmod(0o755)
            ip = bin_dir / "ip"
            ip.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
            ip.chmod(0o755)
            link = root / "linked-workspace"
            link.symlink_to(checkout, target_is_directory=True)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath,
                       PWD=str(link))
            env.pop("XDG_STATE_HOME", None)
            subprocess.run([str(checkout / "dev"), "run", "true"], cwd=str(link), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
            args = (root / "exec-args").read_text(encoding="utf-8").splitlines()
            self.assertEqual(args[args.index("-w") + 1], str(checkout))
            outside = subprocess.run([str(checkout / "dev"), "run", "true"], cwd=str(root),
                                     env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     timeout=30)
            self.assertNotEqual(outside.returncode, 0)
            self.assertIn(b"run from inside the workspace", outside.stderr)

    def test_setup_refuses_a_rootful_daemon_before_any_other_docker_action(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = info ]; then printf '[\"name=seccomp\"]\\n'; exit 0; fi\n"
                "touch \"$HOME/unexpected-docker-action\"\nexit 1\n", encoding="utf-8")
            docker.chmod(0o755)
            env = os.environ.copy()
            env.update(HOME=str(root), PATH=str(bin_dir) + os.pathsep + os.defpath)
            env.pop("XDG_STATE_HOME", None)
            result = subprocess.run([str(checkout / "dev"), "setup"], cwd=str(checkout),
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"rootless Docker is required", result.stderr)
            self.assertFalse((root / "unexpected-docker-action").exists())

    def test_image_build_does_not_hold_network_allocation_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            checkout = root / "checkout"
            checkout.mkdir()
            for name in ("dev", "dev-network", "dev-host-mounts", "Dockerfile.dev", "compose.dev.yaml"):
                shutil.copy2(str(ROOT / name), str(checkout / name))
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            docker = bin_dir / "docker"
            docker.write_text(
                "#!/bin/sh\n"
                "case \"$1 $2\" in\n"
                "  'info --format') printf '[\"name=rootless\"]\\n'; exit 0 ;;\n"
                "  'image inspect') exit 1 ;;\n"
                "  'network ls') exit 0 ;;\n"
                "esac\n"
                "case \" $* \" in\n"
                "  *' build dev '*|*' up -d --wait '*) touch \"$HOME/building\"; "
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
