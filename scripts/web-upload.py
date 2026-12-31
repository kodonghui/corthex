#!/usr/bin/env python3
"""Build a reproducible plugin ZIP for ChatGPT web upload from a Git checkout."""

import argparse
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import zipfile


SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
HOOK_NOTE = "Web uploads omit hooks, so hook-driven automation runs only in Claude Code and Codex."
PAYLOAD_DIRS = ("skills", "assets", "context", "scripts")
PAYLOAD_FILES = ("LICENSE", "NOTICE")
PORTABLE_MANIFEST = "plugin.json"
CODEX_MANIFEST = ".codex-plugin/plugin.json"
DEFAULT_HOOKS = "hooks/hooks.json"


def git_program(plugin):
    executable = "git.exe" if os.name == "nt" else "git"
    excluded = {Path.cwd().resolve(), plugin.resolve()}
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        folder = Path(entry.strip('"'))
        if not folder.is_absolute():
            continue
        candidate = folder / executable
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK) and folder.resolve() not in excluded:
            return candidate
    raise ValueError("Git is required in an absolute PATH directory")


def tracked_entries(plugin):
    args = [str(git_program(plugin)), "-c", "core.fsmonitor=false", "-C", str(plugin),
            "ls-files", "--stage", "-z", "--"]
    args.extend(PAYLOAD_DIRS + PAYLOAD_FILES + (PORTABLE_MANIFEST, CODEX_MANIFEST, DEFAULT_HOOKS))
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    result = subprocess.run(args, env=env, capture_output=True, check=True, timeout=30)
    entries = {}
    for record in result.stdout.split(b"\0")[:-1]:
        info, raw_name = record.split(b"\t", 1)
        mode, _, stage = info.split()
        name = raw_name.decode("utf-8")
        if stage != b"0":
            raise ValueError(f"Unmerged Git entry: {name}")
        entries[name] = mode
    return entries


def plain_mode(path):
    info = path.lstat()
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    if stat.S_ISLNK(info.st_mode) or reparse:
        raise ValueError(f"Symbolic link or reparse point: {path}")
    return info.st_mode


def package_file(plugin, name, indexed_mode):
    if indexed_mode == b"120000":
        raise ValueError(f"Symbolic link in Git: {name}")
    if indexed_mode not in (b"100644", b"100755"):
        raise ValueError(f"Unsupported Git entry: {name}")
    parts = name.split("/")
    if "\\" in name or ":" in name or any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"Unsafe archive path: {name}")
    path = plugin
    for part in parts[:-1]:
        path /= part
        if not stat.S_ISDIR(plain_mode(path)):
            raise ValueError(f"Not a directory: {path}")
    path /= parts[-1]
    if not stat.S_ISREG(plain_mode(path)):
        raise ValueError(f"Not a regular file: {path}")
    return path


def manifest_bytes(plugin, tracked):
    if PORTABLE_MANIFEST in tracked:
        return package_file(plugin, PORTABLE_MANIFEST, tracked[PORTABLE_MANIFEST]).read_bytes()
    if CODEX_MANIFEST not in tracked:
        raise ValueError(f"No tracked plugin manifest: expected {PORTABLE_MANIFEST} or {CODEX_MANIFEST}")

    codex_manifest = package_file(plugin, CODEX_MANIFEST, tracked[CODEX_MANIFEST])
    manifest = json.loads(codex_manifest.read_bytes())
    if not isinstance(manifest, dict):
        raise ValueError("The Codex manifest must be a JSON object")

    manifest["$schema"] = SCHEMA
    if "interface" in manifest:
        extensions = manifest.setdefault("extensions", {})
        if not isinstance(extensions, dict):
            raise ValueError("Manifest extensions must be a JSON object")
        openai = extensions.setdefault("com.openai", {})
        if not isinstance(openai, dict):
            raise ValueError("The com.openai extension must be a JSON object")
        openai["interface"] = manifest.pop("interface")

    had_hooks = "hooks" in manifest or DEFAULT_HOOKS in tracked
    manifest.pop("hooks", None)
    manifest.pop("mcpServers", None)
    if had_hooks:
        description = manifest.get("description", "")
        if not isinstance(description, str):
            raise ValueError("The manifest description must be a string")
        manifest["description"] = " ".join(part for part in (description.rstrip(), HOOK_NOTE) if part)
    return (json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def write_archive(plugin, output):
    if not stat.S_ISDIR(plain_mode(plugin)):
        raise ValueError(f"Not a plugin directory: {plugin}")
    tracked = tracked_entries(plugin)
    files = {}
    for name, mode in tracked.items():
        if name in PAYLOAD_FILES or name.split("/", 1)[0] in PAYLOAD_DIRS:
            files[name] = package_file(plugin, name, mode)
    manifest = manifest_bytes(plugin, tracked)

    if output.suffix.lower() != ".zip":
        raise ValueError("The output path must end in .zip")
    destination = output.resolve()
    if any(destination == path.resolve() for path in files.values()):
        raise ValueError("The output path is a tracked package file")

    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".web-upload-") as directory:
        # Keep the intermediate ZIP private while its file mode follows the umask.
        Path(directory).chmod(0o700)
        temporary = Path(directory) / "archive.zip"
        with zipfile.ZipFile(temporary, "x") as archive:
            for name in sorted([*files, PORTABLE_MANIFEST]):
                entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3  # Unix mode bits, including when built on Windows.
                entry.external_attr = (stat.S_IFREG | 0o644) << 16
                # Storing entries makes the bytes independent of zlib versions.
                entry.compress_type = zipfile.ZIP_STORED
                data = manifest if name == PORTABLE_MANIFEST else files[name].read_bytes()
                archive.writestr(entry, data)
        try:
            mode = output.lstat().st_mode
        except FileNotFoundError:
            pass
        else:
            if stat.S_ISREG(mode):
                temporary.chmod(stat.S_IMODE(mode))
        os.replace(temporary, output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="plugin directory in a Git worktree")
    parser.add_argument("-o", "--output", type=Path, required=True, help="destination ZIP file")
    args = parser.parse_args(argv)

    try:
        write_archive(args.plugin, args.output)
    except subprocess.CalledProcessError as error:
        diagnostic = error.stderr.decode("utf-8", "replace").strip()
        parser.exit(1, f"web-upload: Git could not list tracked files: {diagnostic}\n")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"web-upload: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
