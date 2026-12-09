#!/usr/bin/env python3
"""Build demo mail and send it only between the user's own accounts.

    seed_self_mail.py build MESSAGES.json --allow ALLOW.txt --out FOLDER
    seed_self_mail.py check FOLDER --allow ALLOW.txt
    seed_self_mail.py send FOLDER --allow ALLOW.txt --smtp-host HOST [--port 587]
                      --user-env NAME --password-env NAME [--send]

ALLOW.txt lists the user's own mail addresses, one per line. Every From, To, Cc
and Bcc address of every message must be in it; one address outside stops the
whole run before anything is written or sent. Display names may be virtual
("한빛IT솔루션 영업팀"); the addresses may not. Addresses outside the list are
shown masked (domain only), never in full; previews show each address as its
first letter and domain (``m***@example.org``).

build: checks every message and reads every attachment first, then writes one
.eml per message (subject, body, attachments, an optional fixed date) and
manifest.json with each file's SHA-256 into a staging folder, and moves it into
place only when all of it is written; a failed build leaves no outbox. Refuses
a folder that is not empty. check: re-reads the outbox: manifest.json must list
exactly the .eml files there, each once, with matching hashes, and every message
needs exactly one From address, at least one To address, no repeated address
header, no header the parser found defective and only addresses on the list. send: the same check first; without --send,
prints what would be sent and sends nothing; with --send, sends each message
over SMTP with STARTTLS (or SSL on port 465) to the host the user named, to the
checked addresses, signing in with the user name and password read from the
environment variables named (never from the command line, never printed). A
recipient the server refuses makes the run fail; no message is sent twice.
Python 3.8+, standard library only.

Exit codes: 0 done, 1 an address outside the list, a malformed address header,
a refused recipient or a failed send, 2 usage or an outbox whose manifest
or hashes do not match.
"""

import argparse
import email
import email.policy
import hashlib
import json
import mimetypes
import os
import re
import smtplib
import shutil
import ssl
import sys
import tempfile
from email.message import EmailMessage
from email.utils import format_datetime, getaddresses, parsedate_to_datetime
from pathlib import Path

ADDRESS_FIELDS = ("From", "To", "Cc", "Bcc")


class MailError(ValueError):
    pass


class OutsideList(MailError):
    pass


def load_allow(path):
    allowed = {line.strip().lower() for line in Path(path).read_text(encoding="utf-8").splitlines()
               if line.strip() and not line.lstrip().startswith("#")}
    if not allowed:
        raise MailError("the allow list is empty")
    return allowed


def addresses(values):
    return [addr.lower() for _, addr in getaddresses([v for v in values if v])]


# Any mailbox-like word, Unicode names included: kept wide so that previews over-mask rather than leak.
ADDRESS_IN_TEXT = re.compile(r"[^\s<>()\[\]\"',;:@]+@[^\s<>()\[\]\"',;:@]+\.[^\s<>()\[\]\"',;:@.]{2,}")


def masked(address):
    """An address outside the list, shown by its domain only."""
    return "***@" + address.rpartition("@")[2] if "@" in address else "***"


def preview(address):
    """An allow-listed address in a preview: first letter and domain."""
    local, at, domain = address.partition("@")
    return (local[:1] + "***@" + domain) if at else "***"


def outside(message_fields, allowed):
    found = []
    for field, value in message_fields:
        for addr in addresses([value]):
            if addr not in allowed:
                found.append("%s %s" % (field, masked(addr)))
    return found


def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def compose(item, base):
    """Build one message in memory; reads its attachments, writes nothing."""
    message = EmailMessage(policy=email.policy.SMTP)
    message["From"] = item["from"]
    message["To"] = ", ".join(_as_list(item["to"]))
    for field in ("cc", "bcc"):
        if _as_list(item.get(field)):
            message[field.capitalize()] = ", ".join(_as_list(item[field]))
    message["Subject"] = item.get("subject", "")
    if item.get("date"):
        message["Date"] = format_datetime(parsedate_to_datetime(item["date"])) if "," in item["date"] else item["date"]
    message.set_content(item.get("body", ""))
    for attachment in _as_list(item.get("attachments")):
        path = (base / attachment) if not os.path.isabs(attachment) else Path(attachment)
        kind, _ = mimetypes.guess_type(path.name)
        main, sub = (kind or "application/octet-stream").split("/", 1)
        message.add_attachment(path.read_bytes(), maintype=main, subtype=sub, filename=path.name)
    return message.as_bytes()


def build(spec_path, allowed, out):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    if not isinstance(spec, list) or not spec:
        raise MailError("the messages file must be a non-empty JSON list")
    base = Path(spec_path).parent
    problems = []
    for index, item in enumerate(spec, 1):
        if not isinstance(item, dict):
            problems.append("message %d is not an object" % index)
            continue
        fields = [("From", item.get("from"))] + [(f.capitalize(), ", ".join(_as_list(item.get(f)))) for f in ("to", "cc", "bcc")]
        if len(addresses([item.get("from")])) != 1 or not addresses([", ".join(_as_list(item.get("to")))]):
            problems.append("message %d needs exactly one from address and at least one to address" % index)
        problems += ["message %d: %s" % (index, p) for p in outside(fields, allowed)]
    if problems:
        raise OutsideList("; ".join(problems))
    out = Path(out)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise MailError("%s is not an empty folder; choose a new folder" % out)
    # Every message and attachment is read before anything is written.
    try:
        payloads = [compose(item, base) for item in spec]
    except OSError as error:
        raise MailError("could not read an attachment, nothing written: %s" % error)
    out.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=out.name + ".partial-", dir=str(out.parent)))
    manifest = []
    try:
        for index, (item, data) in enumerate(zip(spec, payloads), 1):
            name = "%02d.eml" % index
            (staging / name).write_bytes(data)
            manifest.append({"file": name, "subject": item.get("subject", ""), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
        (staging / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if out.exists():
            out.rmdir()  # empty, checked above
        os.replace(str(staging), str(out))
    except BaseException:
        shutil.rmtree(str(staging), ignore_errors=True)  # only the staging folder this run made
        raise
    return manifest


class OutboxError(MailError):
    pass


class SendError(Exception):
    def __init__(self, sent, refused, reason, sent_files=()):
        Exception.__init__(self, reason)
        self.sent, self.refused, self.reason = sent, refused, reason
        self.sent_files = list(sent_files)


def read_folder(folder, allowed):
    """Check an outbox fully and return [(path, message, sender, recipients)].

    The manifest must list exactly the .eml files present with their hashes; each message
    needs one From address, at least one To address and no repeated address header."""
    folder = Path(folder)
    manifest_path = folder / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise OutboxError("%s has no readable manifest.json; build the outbox with this script" % folder)
    if not isinstance(manifest, list) or not manifest:
        raise OutboxError("manifest.json lists no messages")
    listed = {}
    for entry in manifest:
        if not isinstance(entry, dict) or not entry.get("file") or not entry.get("sha256"):
            raise OutboxError("manifest.json has an entry without file and sha256")
        if entry["file"] in listed:
            raise OutboxError("manifest.json lists %s more than once" % entry["file"])
        listed[entry["file"]] = entry["sha256"]
    present = {p.name for p in folder.glob("*.eml")}
    if present != set(listed):
        raise OutboxError("the .eml files and manifest.json differ: missing %s, not listed %s"
                          % (sorted(set(listed) - present), sorted(present - set(listed))))
    messages, problems = [], []
    for name in sorted(listed):
        path = folder / name
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != listed[name]:
            raise OutboxError("%s changed since it was built (hash differs)" % name)
        message = email.message_from_bytes(data, policy=email.policy.default)
        try:
            if message.defects:
                problems.append("%s: the message is malformed (%s)" % (name, ", ".join(sorted({type(d).__name__ for d in message.defects}))))
            for field in ADDRESS_FIELDS:
                if len(message.get_all(field) or []) > 1:
                    problems.append("%s: more than one %s header" % (name, field))
                header = message[field]
                defects = getattr(header, "defects", ()) if header is not None else ()
                if defects:
                    problems.append("%s: the %s header is malformed (%s)" % (name, field, ", ".join(sorted({type(d).__name__ for d in defects}))))
            fields = [(f, message.get(f)) for f in ADDRESS_FIELDS]
            problems += ["%s: %s" % (name, p) for p in outside(fields, allowed)]
            sender = addresses([message.get("From")])
            recipients = addresses([message.get("To"), message.get("Cc"), message.get("Bcc")])
            if len(sender) != 1 or not addresses([message.get("To")]):
                problems.append("%s: needs exactly one From address and at least one To address" % name)
        except Exception as error:  # the email parser can fail on a broken header instead of recording a defect
            problems.append("%s: an address header cannot be parsed (%s)" % (name, type(error).__name__))
            continue
        messages.append((path, message, sender[0] if sender else None, recipients))
    if problems:
        raise OutsideList("; ".join(problems))
    return messages


def send(messages, host, port, user, password, transport=None):
    """Send each checked message once. Returns the number sent; raises SendError when the
    server refuses any recipient or the connection fails (an SMTP error, a timeout, a TLS
    or network error), saying how many and which files were sent."""
    factory = transport or (smtplib.SMTP_SSL if port == 465 else smtplib.SMTP)
    context = ssl.create_default_context()
    sent, refused, sent_files = 0, [], []
    server = None
    try:
        if port == 465:
            server = factory(host, port, context=context, timeout=60)
        else:
            server = factory(host, port, timeout=60)
            server.starttls(context=context)
        server.login(user, password)
        for path, message, sender, recipients in messages:
            del message["Bcc"]
            try:
                rejected = server.send_message(message, from_addr=sender, to_addrs=recipients)
            except smtplib.SMTPRecipientsRefused as error:
                refused.append("%s: all %d recipients refused" % (path.name, len(error.recipients)))
                continue
            sent += 1
            sent_files.append(path.name)
            if rejected:
                refused.append("%s: %d of %d recipients refused" % (path.name, len(rejected), len(recipients)))
    except (smtplib.SMTPException, OSError) as error:
        # A timeout or TLS error is an OSError, not an SMTPException; both stop the run here.
        raise SendError(sent, refused, type(error).__name__, sent_files) from None
    finally:
        if server is not None:
            try:
                server.quit()
            except (smtplib.SMTPException, OSError):
                try:
                    server.close()
                except OSError:
                    pass
    if refused:
        raise SendError(sent, refused, "the server refused recipients", sent_files)
    return sent


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None, transport=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Build demo mail and send it only between the user's own accounts.")
    parser.add_argument("action", choices=("build", "check", "send"))
    parser.add_argument("source")
    parser.add_argument("--allow", required=True)
    parser.add_argument("--out")
    parser.add_argument("--smtp-host")
    parser.add_argument("--port", type=int, default=587)
    parser.add_argument("--user-env")
    parser.add_argument("--password-env")
    parser.add_argument("--send", action="store_true", help="really send; without it nothing leaves")
    args = parser.parse_args(argv)
    try:
        allowed = load_allow(args.allow)
        if args.action == "build":
            if not args.out:
                raise MailError("build needs --out")
            manifest = build(args.source, allowed, args.out)
            print("built %d messages in %s; every address is on the allow list" % (len(manifest), args.out))
            return 0
        messages = read_folder(args.source, allowed)
        if args.action == "check":
            print("%d messages; every address is on the allow list" % len(messages))
            return 0
        for path, message, _, _ in messages:
            subject = ADDRESS_IN_TEXT.sub(lambda m: preview(m.group(0)), str(message.get("Subject", "")))
            print("%s: %s → %s" % (path.name, subject, ", ".join(preview(a) for a in addresses([message.get("To"), message.get("Cc")]))))
        if not args.send:
            print("dry run: nothing sent; add --send to send these %d messages" % len(messages))
            return 0
        if not (args.smtp_host and args.user_env and args.password_env):
            raise MailError("send needs --smtp-host, --user-env and --password-env")
        user = os.environ.get(args.user_env)
        password = os.environ.get(args.password_env)
        if not user or not password:
            raise MailError("set the environment variables %s and %s first" % (args.user_env, args.password_env))
        if user.lower() not in allowed:
            raise OutsideList("the sign-in account is not on the allow list")
        count = send(messages, args.smtp_host, args.port, user, password, transport)
        print("sent %d messages" % count)
        return 0
    except OutsideList as error:
        print("seed_self_mail: outside the allow list or malformed, nothing done: %s" % error, file=sys.stderr)
        return 1
    except SendError as error:
        print("seed_self_mail: sending failed (%s) after %d sent; nothing is sent again" % (error.reason, error.sent), file=sys.stderr)
        for name in error.sent_files:
            print("  sent: %s (move it out of the outbox before sending again)" % name, file=sys.stderr)
        for line in error.refused:
            print("  refused: %s" % line, file=sys.stderr)
        return 1
    except smtplib.SMTPException as error:
        print("seed_self_mail: sending failed: %s" % type(error).__name__, file=sys.stderr)
        return 1
    except (MailError, OSError, json.JSONDecodeError) as error:
        print("seed_self_mail: %s" % error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
