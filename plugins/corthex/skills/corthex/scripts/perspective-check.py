#!/usr/bin/env python3
"""Perspective check: give one planning summary to several reviewer agents at once.

    perspective-check.py SUMMARY [--profile FILE | --reviewers FILE] [--only NAME]...
                         [--timeout SECONDS] [--out DIR] [--dry-run]

The reviewers are command-line agents that the user installed and listed in the
profile's `planning.reviewers` (the corthex skill's references/profile.md). Every
reviewer gets the same prompt, fixed before any of them starts: the instructions
below followed by the summary. Each runs once, at the same time as the others, in a
new empty folder that holds only the summary. The prompt goes to the program's
standard input, or into the argument that contains `{prompt}` for a program that
takes it only that way; the answer comes from standard output, or from the file
named by the argument that contains `{output_file}`.

The answers, times and failures are written as perspective-check.json and
perspective-check.md under ~/.corthex/perspective-checks/<time>/, or under --out
when it holds no earlier results, and the Markdown is printed. Working files live
in ~/.corthex/tmp/ and are removed after each reviewer; a file the system will not
let go is named on standard error. Stopping the check (Ctrl+C, SIGTERM) stops every
reviewer and removes the working files. The script sends nothing itself and reads
no keys: each program sends the prompt to its own provider with its own sign-in. It
starts no shell and takes each program from a path given or from an absolute folder
on PATH, never from the current folder.

Needs Python 3.8 or later and the reviewer programs.
Exit status: 0 when at least one reviewer answered, 1 when none did, 2 for a usage
error (nothing was sent), 3 when the reviewers ran but the results could not be
saved (the Markdown is still printed; do not run the check again for it).
"""

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

DEFAULT_TIMEOUT = 300
MAX_CHARS = 12000
PROMPT_MARK = "{prompt}"
OUTPUT_MARK = "{output_file}"
NONE_WORDS = {"none", "없음", "없습니다"}
ERROR_TAIL = 600
RUNNING = set()
FOLDERS = set()
STOPPING = []
RESULTS = []
# Starting a reviewer and stopping them all take this lock, so none can start after the stop.
RUNNING_LOCK = threading.RLock()

INSTRUCTIONS = """You are one of several independent reviewers of a planning conversation. Below is its summary: the purpose, scope, non-goals, decisions so far, one decision under review and the evidence.

Find only what the people planning may have missed that would change the decision under review or another listed decision: a missing condition, exception, counterexample, affected person or rule. Do not propose new features, redesign the plan or repeat what the summary already decided.

Give at most two items. For each item write:
1. Missing: the condition or case that is missing.
2. Decision affected: which decision it changes, and how.
3. Ask or check: one question to ask the user, or one source to check.
Mark each claim as a fact, with its source, or as a hypothesis.

If nothing would change a decision, answer with the single word: None

Do not use tools, read files or ask for more context. Answer in the language of the summary."""


class UsageError(Exception):
    pass


def load_json(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except FileNotFoundError:
        raise UsageError("%s does not exist" % path)
    except OSError as error:
        raise UsageError("cannot read %s (%s)" % (path, error))
    except (ValueError, UnicodeError) as error:
        raise UsageError("%s is not valid JSON (%s)" % (path, error))


def planning_settings(args):
    """The reviewers and time limit, from --reviewers or the profile; a project's settings never add one."""
    if args.reviewers:
        data = load_json(args.reviewers)
        if isinstance(data, list):
            data = {"reviewers": data}
        elif isinstance(data, dict) and isinstance(data.get("planning"), dict):
            data = data["planning"]
        if not isinstance(data, dict):
            raise UsageError("--reviewers must name a JSON list of reviewers or an object with reviewers")
        return data
    profile = load_json(args.profile)
    settings = profile.get("planning") if isinstance(profile, dict) else None
    if not isinstance(settings, dict) or "reviewers" not in settings:
        raise UsageError("the profile has no planning.reviewers: add them as the corthex skill's "
                         "references/profile.md says, or pass --reviewers FILE")
    return settings


def validate_reviewers(reviewers):
    if not isinstance(reviewers, list) or not reviewers:
        raise UsageError("planning.reviewers must be a list with at least one reviewer")
    names = set()
    checked = []
    for item in reviewers:
        name = item.get("name") if isinstance(item, dict) else None
        if not isinstance(name, str) or not name.strip():
            raise UsageError('each reviewer needs a "name"')
        command = item.get("command")
        if (not isinstance(command, list) or not command or not all(isinstance(arg, str) for arg in command)
                or not command[0].strip()):
            raise UsageError('reviewer %s needs a "command": the program and its arguments as a list of strings' % name)
        if PROMPT_MARK in command[0] or OUTPUT_MARK in command[0]:
            raise UsageError("reviewer %s: the program itself cannot be %s or %s" % (name, PROMPT_MARK, OUTPUT_MARK))
        if name in names:
            raise UsageError("two reviewers are named %s" % name)
        names.add(name)
        checked.append({"name": name, "command": list(command)})
    return checked


def validate_timeout(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 3600:
        raise UsageError("timeout_seconds must be a number of seconds above 0 and at most 3600")
    return float(value)


def find_program(name):
    """The program's full path: the path given, or the program in an absolute folder of PATH.

    A relative PATH entry is the current folder, and Windows looks in the current folder
    before PATH, so neither is searched, nor is an absolute PATH entry that is the current
    folder: a folder being worked on cannot supply its own reviewer.
    """
    name = os.path.expanduser(name)
    if os.name == "nt":
        extensions = [ext.lower() for ext in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if ext]
        suffixes = [""] if os.path.splitext(name)[1].lower() in extensions else extensions
    else:
        suffixes = [""]
    if os.path.dirname(name):
        folders, name = ([os.path.dirname(name)], os.path.basename(name)) if os.path.isabs(name) else ([], name)
    else:
        try:
            here = os.getcwd()
        except OSError:  # The current folder is gone, so no PATH entry can be it.
            here = None
        folders = []
        for folder in (entry.strip('"') for entry in os.environ.get("PATH", "").split(os.pathsep)):
            try:
                if here and os.path.isabs(folder) and os.path.samefile(folder, here):
                    continue
            except OSError:
                pass
            folders.append(folder)
    for folder in folders:
        if not os.path.isabs(folder):
            continue
        for suffix in suffixes:
            path = os.path.join(folder, name + suffix)
            if os.path.isfile(path) and os.access(path, os.X_OK):
                return path
    return None


def is_none(answer):
    words = answer.strip().strip("*_`'\".。 \n").lower()
    return words in NONE_WORDS


def stop(process):
    """Stop the program and everything it started in its group."""
    if os.name == "nt":
        taskkill = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "taskkill.exe")
        try:
            subprocess.run([taskkill, "/PID", str(process.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        except (OSError, subprocess.SubprocessError):
            pass
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except OSError:
            pass
    try:
        process.kill()
    except OSError:
        pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass


def private_folder(prefix):
    """A new folder under ~/.corthex/tmp, where the script keeps its working files."""
    base = os.path.join(os.path.expanduser("~"), ".corthex", "tmp")
    os.makedirs(base, mode=0o700, exist_ok=True)
    folder = tempfile.mkdtemp(prefix=prefix, dir=base)
    with RUNNING_LOCK:
        FOLDERS.add(folder)
    return folder


def remove_folder(folder):
    shutil.rmtree(folder, ignore_errors=True)
    with RUNNING_LOCK:
        FOLDERS.discard(folder)
    if os.path.exists(folder):
        sys.stderr.write("perspective-check: could not remove %s; delete it by hand\n" % folder)


def stop_all(signum, frame):
    """When the check itself is stopped, stop every reviewer it started and remove the working files."""
    with RUNNING_LOCK:
        STOPPING.append(signum)
        processes = list(RUNNING)
        folders = list(FOLDERS)
    for process in processes:
        stop(process)
    for folder in folders:
        shutil.rmtree(folder, ignore_errors=True)
    for folder in RESULTS:
        try:
            os.rmdir(folder)  # Only while it is still empty.
        except OSError:
            pass
    sys.stderr.write("perspective-check: stopped; the reviewers it started were stopped too and nothing was saved\n")
    sys.stderr.flush()  # os._exit skips the flush, and before Python 3.9 stderr is not line-buffered.
    os._exit(128 + signum)


def read_text(path):
    try:
        with open(path, "rb") as handle:
            return handle.read().decode("utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def run_reviewer(reviewer, prompt, summary, timeout):
    try:
        return run_one(reviewer, prompt, summary, timeout)
    except Exception as error:  # One reviewer's surprise must not lose the others' answers.
        return {"name": reviewer["name"], "command": reviewer["command"], "status": "failed", "seconds": 0.0,
                "exit_code": None, "answer": "", "error": "%s: %s" % (type(error).__name__, error)}


def run_one(reviewer, prompt, summary, timeout):
    result = {"name": reviewer["name"], "command": reviewer["command"], "status": "", "seconds": 0.0,
              "exit_code": None, "answer": "", "error": ""}
    program = find_program(reviewer["command"][0])
    if program is None:
        result.update(status="not found", error="%s is not at the path given or in an absolute folder on PATH"
                      % reviewer["command"][0])
        return result
    by_argument = any(PROMPT_MARK in arg for arg in reviewer["command"][1:])
    if by_argument and os.name == "nt" and program.lower().endswith((".bat", ".cmd")):
        result.update(status="failed", error="a batch file cannot take the prompt as an argument safely; "
                      "give it on standard input")
        return result
    work = private_folder("perspective-work-")
    files = private_folder("perspective-io-")
    try:
        # The reviewer's folder holds only the summary; its input and output files live elsewhere.
        with open(os.path.join(work, "summary.md"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(summary)
        prompt_path = os.path.join(files, "prompt.txt")
        with open(prompt_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(prompt)
        output_path = os.path.join(files, "answer.txt")
        # The output path goes in first, so that text in the prompt is never taken for a placeholder.
        argv = [program] + [arg.replace(OUTPUT_MARK, output_path).replace(PROMPT_MARK, prompt)
                            for arg in reviewer["command"][1:]]
        environment = dict(os.environ, NO_COLOR="1", TERM="dumb")
        group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
                 else {"start_new_session": True})
        started = time.monotonic()
        # Files rather than pipes: a program that leaves a helper running cannot hold the check open.
        with open(prompt_path, "rb") as stdin, open(os.path.join(files, "stdout"), "wb") as stdout, \
                open(os.path.join(files, "stderr"), "wb") as stderr:
            with RUNNING_LOCK:
                if STOPPING:
                    result.update(status="failed", error="the check was stopped before this reviewer started")
                    return result
                try:
                    process = subprocess.Popen(argv, cwd=work, stdin=subprocess.DEVNULL if by_argument else stdin,
                                               stdout=stdout, stderr=stderr, env=environment, **group)
                except OSError as error:
                    result.update(status="failed", error="could not start %s (%s)" % (reviewer["command"][0], error))
                    return result
                RUNNING.add(process)
            try:
                process.wait(timeout=timeout)
                timed_out = False
            except subprocess.TimeoutExpired:
                stop(process)
                timed_out = True
            finally:
                with RUNNING_LOCK:
                    RUNNING.discard(process)
        result["seconds"] = round(time.monotonic() - started, 1)
        result["exit_code"] = process.returncode
        stdout = read_text(os.path.join(files, "stdout")).strip()
        error = read_text(os.path.join(files, "stderr")).strip()
        if any(OUTPUT_MARK in arg for arg in reviewer["command"][1:]):
            # The answer is the file alone; what the program printed is only progress.
            result["answer"] = read_text(output_path).strip()
            if not result["answer"] and stdout:
                error = (error + "\n" if error else "") + "standard output: " + stdout[-ERROR_TAIL:]
        else:
            result["answer"] = stdout
        if timed_out:
            result.update(status="timeout", error="no answer within %g seconds" % timeout
                          + ("; the partial answer is kept" if result["answer"] else ""))
        elif process.returncode != 0:
            result.update(status="failed", error=error[-ERROR_TAIL:] or "exit status %s" % process.returncode)
        elif not result["answer"]:
            result.update(status="empty", error=error[-ERROR_TAIL:])
        else:
            result["status"] = "none" if is_none(result["answer"]) else "answered"
        return result
    finally:
        remove_folder(work)
        remove_folder(files)


def markdown(report):
    reviewers = report["reviewers"]
    counts = {status: sum(1 for item in reviewers if item["status"] == status)
              for status in ("answered", "none", "timeout", "failed", "empty", "not found")}
    summary = report["summary"]
    lines = [
        "# Perspective check",
        "",
        "- Summary: %s (sha256 %s, %d characters)" % (summary["file"], summary["sha256"][:12], summary["characters"]),
        "- Started %s, took %.1f s; time limit %g s for each reviewer" % (
            report["started"], report["seconds"], report["timeout_seconds"]),
        "- Answered with items: %d; nothing to add: %d; timed out: %d; failed: %d; empty: %d; not found: %d, of %d"
        % (counts["answered"], counts["none"], counts["timeout"], counts["failed"], counts["empty"],
           counts["not found"], len(reviewers)),
    ]
    for item in reviewers:
        lines += ["", "## %s: %s, %.1f s" % (item["name"], item["status"], item["seconds"]), ""]
        if item["answer"]:
            lines.append(item["answer"])
        if item["error"]:
            lines += (["", "Error:"] if item["answer"] else ["Error:"]) + ["", "```", item["error"], "```"]
    return "\n".join(lines) + "\n"


def output_folder(path):
    if path:
        folder = os.path.abspath(os.path.expanduser(path))
        os.makedirs(folder, mode=0o700, exist_ok=True)
        # A recorded decision points at its result file, so an earlier check's results are never replaced.
        for name in ("perspective-check.json", "perspective-check.md"):
            if os.path.exists(os.path.join(folder, name)):
                raise UsageError("%s already holds a check's results; give a new folder to --out" % folder)
        return folder
    base = os.path.join(os.path.expanduser("~"), ".corthex", "perspective-checks")
    os.makedirs(base, mode=0o700, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for number in range(1000):
        folder = os.path.join(base, stamp if number == 0 else "%s-%d" % (stamp, number))
        try:
            os.mkdir(folder, 0o700)
            return folder
        except FileExistsError:
            continue
    raise UsageError("could not make a new folder under %s" % base)


def emit(text):
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass
    sys.stdout.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Give one planning summary to the profile's reviewer agents at once.")
    parser.add_argument("summary", help="the summary file, UTF-8 text")
    parser.add_argument("--profile", default=os.path.join(os.path.expanduser("~"), ".corthex", "profile.json"),
                        help="the CORTHEX profile (default ~/.corthex/profile.json)")
    parser.add_argument("--reviewers", help="a JSON file with the reviewers, in place of the profile's")
    parser.add_argument("--only", action="append", metavar="NAME", help="run only this reviewer; repeat for more")
    parser.add_argument("--timeout", type=float, help="seconds each reviewer may take (default: the profile's, else 300)")
    parser.add_argument("--out", help="folder for the JSON and Markdown (default ~/.corthex/perspective-checks/<time>)")
    parser.add_argument("--dry-run", action="store_true", help="check the settings and programs; run nothing")
    args = parser.parse_args(argv)
    try:
        settings = planning_settings(args)
        reviewers = validate_reviewers(settings.get("reviewers"))
        timeout = validate_timeout(args.timeout if args.timeout is not None
                                   else settings.get("timeout_seconds", DEFAULT_TIMEOUT))
        if args.only:
            unknown = sorted(set(args.only) - {item["name"] for item in reviewers})
            if unknown:
                raise UsageError("no reviewer named %s" % ", ".join(unknown))
            reviewers = [item for item in reviewers if item["name"] in args.only]
        try:
            with open(args.summary, "rb") as handle:
                raw = handle.read()
        except OSError as error:
            raise UsageError("cannot read the summary (%s)" % error)
        try:
            summary = raw.decode("utf-8-sig").strip()
        except UnicodeError:
            raise UsageError("the summary is not UTF-8 text")
        if not summary:
            raise UsageError("the summary is empty")
        if "\x00" in summary:
            raise UsageError("the summary contains a NUL character; save it as plain text")
        if len(summary) > MAX_CHARS:
            raise UsageError("the summary has %d characters; keep it to the purpose, scope, non-goals, decisions, "
                             "the decision under review and its evidence, at most %d" % (len(summary), MAX_CHARS))
    except UsageError as error:
        sys.stderr.write("perspective-check: %s\n" % error)
        return 2
    prompt = INSTRUCTIONS + "\n\n---\n\n" + summary + "\n"
    if args.dry_run:
        for item in reviewers:
            program = find_program(item["command"][0])
            emit("%s: %s\n" % (item["name"], program or "not found: %s" % item["command"][0]))
        emit("Prompt: %d characters; time limit %g s for each reviewer. Nothing was run.\n" % (len(prompt), timeout))
        return 0
    made = not (args.out and os.path.isdir(os.path.expanduser(args.out)))
    try:
        folder = output_folder(args.out)
    except (OSError, UsageError) as error:
        sys.stderr.write("perspective-check: %s\n" % error)
        return 2
    if made:
        RESULTS.append(folder)  # A folder the check made is removed again if it is stopped.
    for name in ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"):
        number = getattr(signal, name, None)
        # A signal already ignored, as under nohup, stays ignored.
        if number is not None and signal.getsignal(number) != signal.SIG_IGN:
            signal.signal(number, stop_all)
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    clock = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(reviewers)) as pool:
        futures = [pool.submit(run_reviewer, item, prompt, summary, timeout) for item in reviewers]
        # Short waits, so that Ctrl+C reaches the handler on Windows too.
        while concurrent.futures.wait(futures, timeout=0.5)[1]:
            pass
        results = [future.result() for future in futures]
    report = {
        "summary": {"file": args.summary, "sha256": hashlib.sha256(raw).hexdigest(), "characters": len(summary)},
        "started": started,
        "seconds": round(time.monotonic() - clock, 1),
        "timeout_seconds": timeout,
        "reviewers": results,
    }
    text = markdown(report)
    try:
        with open(os.path.join(folder, "perspective-check.json"), "w", encoding="utf-8", newline="\n") as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        with open(os.path.join(folder, "perspective-check.md"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except OSError as error:
        sys.stderr.write("perspective-check: the reviewers ran but the results could not be saved (%s)\n" % error)
        emit(text)
        return 3
    emit(text + "\nSaved in %s\n" % folder)
    return 0 if any(item["status"] in ("answered", "none") for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
