#!/usr/bin/env python3
"""Start, stop and check an OBS recording on the Windows recording machine.

    obs_control.py start  --obs PATH --profile NAME --collection NAME --output-dir DIR [--result FILE]
    obs_control.py stop   --output-dir DIR [--profile NAME] [--timeout 120] [--result FILE]
    obs_control.py status --output-dir DIR [--result FILE]

Run it in the signed-in user's interactive session (for example from a
scheduled task started as ``conhost.exe --headless``), so that OBS shows on the
recorded desktop and no console window does.

start: refuses when OBS is already running (2); writes a take record,
``.obs-take.json`` in DIR, with the start time and the MP4s already there;
starts OBS minimized to the tray with ``--startrecording``; succeeds when a new
MP4 appears in DIR within 40 s (3 otherwise). stop: nothing to stop (4); finds
OBS's one main window, hidden or not, and sends it WM_CLOSE so that OBS
finishes the file; waits up to the timeout and never kills OBS (5 when it is
still running); then takes this take's file: an MP4 that was not in the take
record, not older than the start, and not empty (6 when there is none or it is
empty; 10 when no open take record exists, because then no file can be tied to
this take; 11 when more than one new MP4 appeared, because then the take's file
cannot be told apart, and no file is named). No window or more than one is 7. status: whether OBS runs and the
newest MP4. A failed process query (tasklist) is an error (9), never "OBS is
not running". Any other failure is 9.

Each call prints a JSON result, writes it to --result when given, and exits
with its code. OBS comes from the absolute path given; tasklist from the
Windows system folder. Python 3.8+, standard library only (ctypes on Windows).
"""

import argparse
import csv
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

OK, ALREADY, START_FAILED, NOTHING, TIMEOUT, EMPTY, NO_WINDOW, NO_SESSION, ERROR, NO_TAKE, AMBIGUOUS = 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
TAKE_RECORD = ".obs-take.json"
OBS_IMAGE = "obs64.exe"


class WindowsHost:
    """The calls that touch Windows; tests replace this class."""

    def obs_pids(self):
        system = os.environ.get("SystemRoot", r"C:\Windows")
        tasklist = os.path.join(system, "System32", "tasklist.exe")
        result = subprocess.run([tasklist, "/FI", "IMAGENAME eq %s" % OBS_IMAGE, "/FO", "CSV", "/NH"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        if result.returncode != 0:
            raise RuntimeError("tasklist failed (exit %d); cannot tell whether OBS runs" % result.returncode)
        text = result.stdout.decode("mbcs" if os.name == "nt" else "utf-8", "replace")
        return [int(row[1]) for row in csv.reader(io.StringIO(text)) if len(row) > 1 and row[0].lower() == OBS_IMAGE]

    def launch(self, obs, profile, collection):
        # OBS looks for its data relative to its own folder, so it starts there.
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen([obs, "--profile", profile, "--collection", collection, "--startrecording",
                          "--minimize-to-tray", "--disable-shutdown-check"],
                         cwd=os.path.dirname(obs), creationflags=flags, close_fds=True)

    def windows(self, pids):
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        found = []
        proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def callback(hwnd, _):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value in pids and not user32.GetWindow(hwnd, 4):  # GW_OWNER: top-level main windows only
                length = user32.GetWindowTextLengthW(hwnd)
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, length + 1)
                found.append((hwnd, buffer.value))
            return True

        user32.EnumWindows(proto(callback), 0)
        return found

    def close(self, hwnd):
        import ctypes
        ctypes.windll.user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE


def mp4s(folder):
    folder = Path(folder)
    if not folder.is_dir():
        return {}
    return {p.name: p.stat().st_size for p in folder.glob("*.mp4")}


def newest(folder):
    files = [p for p in Path(folder).glob("*.mp4")] if Path(folder).is_dir() else []
    if not files:
        return None
    latest = max(files, key=lambda p: p.stat().st_mtime)
    return {"file": latest.name, "bytes": latest.stat().st_size}


def read_take(output_dir):
    path = Path(output_dir) / TAKE_RECORD
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return record if isinstance(record, dict) and isinstance(record.get("before"), dict) else None


def write_take(output_dir, record):
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / TAKE_RECORD).write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")


def start(host, obs, profile, collection, output_dir, wait=40.0, poll=1.0, clock=time):
    if not os.path.isabs(obs) or not os.path.isfile(obs):
        return ERROR, {"message": "give OBS as an absolute path to obs64.exe"}
    if host.obs_pids():
        return ALREADY, {"message": "OBS is already running; stop it first"}
    before = mp4s(output_dir)
    write_take(output_dir, {"started": clock.time(), "before": before, "profile": profile, "stopped": False})
    host.launch(obs, profile, collection)
    deadline = clock.time() + wait
    while clock.time() < deadline:
        new = sorted(set(mp4s(output_dir)) - set(before))
        if new:
            return OK, {"newFile": new[-1]}
        clock.sleep(poll)
    return START_FAILED, {"message": "no new MP4 in %s within %d s" % (output_dir, wait)}


def stop(host, output_dir, profile=None, timeout=120.0, poll=1.0, clock=time):
    pids = host.obs_pids()
    if not pids:
        return NOTHING, {"message": "OBS is not running"}
    windows = [(hwnd, title) for hwnd, title in host.windows(set(pids))
               if title.startswith("OBS") and (not profile or profile in title)]
    if len(windows) != 1:
        return NO_WINDOW, {"message": "found %d OBS main windows; nothing was touched" % len(windows),
                           "titles": [t for _, t in windows]}
    host.close(windows[0][0])
    deadline = clock.time() + timeout
    while host.obs_pids():
        if clock.time() >= deadline:
            return TIMEOUT, {"message": "OBS still running after %d s; left as it is" % timeout}
        clock.sleep(poll)
    record = read_take(output_dir)
    if not record or record.get("stopped"):
        return NO_TAKE, {"message": "OBS was closed, but there is no open take record from start in %s; "
                                    "no file can be tied to this take" % output_dir, "latest": newest(output_dir)}
    started = float(record.get("started") or 0)
    folder = Path(output_dir)
    fresh = [p for p in folder.glob("*.mp4")
             if p.name not in record["before"] and p.stat().st_mtime >= started - 2]
    record["stopped"] = True
    write_take(output_dir, record)
    if not fresh:
        return EMPTY, {"message": "no new MP4 from this take in %s" % output_dir}
    if len(fresh) > 1:
        return AMBIGUOUS, {"message": "%d new MP4 files appeared since start; this take's file cannot be told apart, "
                                      "so none is named" % len(fresh), "files": sorted(p.name for p in fresh)}
    take = fresh[0]
    data = {"file": take.name, "bytes": take.stat().st_size}
    if data["bytes"] == 0:
        return EMPTY, dict(data, message="this take's recording is empty")
    return OK, data


def status(host, output_dir):
    return OK, {"obsRunning": bool(host.obs_pids()), "latest": newest(output_dir)}


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None, host=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Start, stop and check an OBS recording.")
    parser.add_argument("action", choices=("start", "stop", "status"))
    parser.add_argument("--obs")
    parser.add_argument("--profile")
    parser.add_argument("--collection")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--result")
    args = parser.parse_args(argv)
    output_dir = os.path.expandvars(args.output_dir)
    host = host or WindowsHost()
    try:
        if args.action == "start":
            if not (args.obs and args.profile and args.collection):
                code, data = ERROR, {"message": "start needs --obs, --profile and --collection"}
            else:
                code, data = start(host, os.path.expandvars(args.obs), args.profile, args.collection, output_dir)
        elif args.action == "stop":
            code, data = stop(host, output_dir, args.profile, args.timeout)
        else:
            code, data = status(host, output_dir)
    except Exception as error:  # report, never leave the caller guessing
        code, data = ERROR, {"message": "%s: %s" % (type(error).__name__, error)}
    result = dict(data, action=args.action, code=code, at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    text = json.dumps(result, ensure_ascii=False)
    print(text)
    if args.result:
        Path(os.path.expandvars(args.result)).write_text(text + "\n", encoding="utf-8")
    return code


if __name__ == "__main__":
    sys.exit(main())
