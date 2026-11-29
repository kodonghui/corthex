#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""corthex-uxui · interaction-check.py

Uses a page the way a hand does, with the wheel, Ctrl + wheel, a drag and the Escape key, and measures
what the page does back. page-check.js measures a still page; this measures what happens when it is used.
Needs: Python 3.8 or later, and a Chromium browser (Chrome, Chromium, Edge or chrome-headless-shell) on PATH,
       given with --chrome, or named in the CHROME_PATH environment variable. Standard library only.
Run it on a local, development or staging copy, never on production: it clicks what the plan tells it to
click, and it drags inside pictures.

What it measures, on every scene
  Scrolling   a scroll box at its end that hands the wheel to the page behind it (scroll chaining), and a box
              that scrolls with nothing on screen to show it
  Panels      a side panel that covers the content beside it instead of pushing it, a close control that
              scrolls out of reach, a modal that has no scrim or does not close with Escape
  Pictures    a diagram, board or canvas that does not zoom with Ctrl + wheel or move with a drag, one that
              leaves the browser to zoom the whole page at the same time, one with no zoom buttons
  Frames      an iframe preview that is narrow, small for the room it has, or drawn too small to read
  Routes      the shell (header, navigation) that differs from one route to the next, and routes that fail
  With --baseline, what worked in an earlier report and no longer does

Use
  python3 interaction-check.py http://localhost:3000/
  python3 interaction-check.py http://localhost:3000/ --plan docs/12-qa/interaction-plan.json --json
  python3 interaction-check.py http://localhost:3000/ --route /a --route /b --width 1440 --width 390
  python3 interaction-check.py http://localhost:3000/ --save before.json      (before reworking a screen)
  python3 interaction-check.py http://localhost:3000/ --baseline before.json  (after it)
  (on Windows, py instead of python3)

Exit code: 0 pass (there may be warnings), 1 fail, 2 could not measure (no browser, a page that did not load)

The script talks only to the browser it starts, over the loopback interface. The browser may reach only this
machine and the hosts of the address given and of --allow-host: every other host name fails to resolve, and
every other request, one to an address written as numbers included, goes to a proxy port on this machine
that refuses it. So a page's fonts, analytics and other third-party requests go nowhere. Its profile lives in
a folder of its own under ~/.corthex/tmp, removed at the end. It writes no other file unless --save names one.

It drives Chromium only, with a mouse. It does not measure Firefox or Safari, touch, a real trackpad pinch
or a screen reader: walk those by hand (references/interaction.md).
"""

import argparse
import base64
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from urllib.parse import urljoin, urlsplit
from urllib.request import ProxyHandler, build_opener

VERSION = "1.0"
BROWSERS = ("chrome-headless-shell", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
            "chrome", "msedge", "microsoft-edge")
WIDE = 840            # from this width a panel sits beside the content (Material's expanded window class)
REFLOW = 320          # the narrowest width a page must still fit (WCAG 1.4.10)
SMALL_TEXT = 9.0      # text drawn smaller than this many CSS pixels cannot be read
CTRL = 2              # the Ctrl bit of the DevTools protocol's modifiers
ZOOM_NAMES = r"zoom|확대|축소|fit|맞춤|맞추|전체\s*보기|reset|\d+\s*%|^[+＋−–-]$"   # what a zoom button is called


class MeasureError(Exception):
    pass


def host_rule(host):
    """A host as the browser's switches write it: an IPv6 address in brackets."""
    return "[%s]" % host if ":" in host and not host.startswith("[") else host


def find_program(name):
    """A program's full path: the path given, or the program in an absolute folder of PATH.

    Windows looks for a program in the current folder before PATH, and a relative
    PATH entry is the current folder too, so a folder being checked could supply its own browser.
    """
    if os.name == "nt" and not os.path.splitext(name)[1]:
        name += ".exe"
    if os.path.dirname(name):
        return name if os.path.isfile(name) else None
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        folder = folder.strip('"')
        path = os.path.join(folder, name)
        if os.path.isabs(folder) and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def find_browser(given=None):
    """The browser to drive: the path given, the one CHROME_PATH names, or the first known name on PATH."""
    for name in [given] if given else [os.environ.get("CHROME_PATH")] + list(BROWSERS):
        path = find_program(name) if name else None
        if path:
            return path
    return None


# ---------- The DevTools protocol over a WebSocket (RFC 6455), on the loopback interface only ----------
class Channel:
    def __init__(self, port, path, timeout):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        self.sock.sendall(("GET %s HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, port, key)).encode("ascii"))
        self.rest, self.parts = b"", []
        head = self._until(b"\r\n\r\n")
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise MeasureError("The browser refused the DevTools connection: %s" % head[:80].decode("ascii", "replace"))

    def _until(self, mark):
        while mark not in self.rest:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise MeasureError("The browser closed the DevTools connection")
            self.rest += chunk
        head, self.rest = self.rest.split(mark, 1)
        return head

    def send(self, text, opcode=1):
        data = text if isinstance(text, bytes) else text.encode("utf-8")
        mask = os.urandom(4)
        n = len(data)
        head = bytes([0x80 | opcode]) + (bytes([0x80 | n]) if n < 126 else
                                         bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536 else
                                         bytes([0x80 | 127]) + struct.pack(">Q", n))
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _frame(self):
        """One whole frame from the buffer, or None when more bytes are needed. A frame is taken only when it is whole,
        so a read that times out halfway loses nothing."""
        have = len(self.rest)
        if have < 2:
            return None
        n, at = self.rest[1] & 0x7F, 2
        if n == 126:
            if have < 4:
                return None
            n, at = struct.unpack(">H", self.rest[2:4])[0], 4
        elif n == 127:
            if have < 10:
                return None
            n, at = struct.unpack(">Q", self.rest[2:10])[0], 10
        if have < at + n:
            return None
        first, data = self.rest[0], self.rest[at:at + n]
        self.rest = self.rest[at + n:]
        return first, data

    def recv(self):
        """The next message. Raises socket.timeout when none arrives in time; what has arrived so far is kept."""
        while True:
            frame = self._frame()
            if frame is None:
                chunk = self.sock.recv(1 << 20)
                if not chunk:
                    raise MeasureError("The browser closed the DevTools connection")
                self.rest += chunk
                continue
            first, data = frame
            opcode = first & 0x0F
            if opcode == 8:
                raise MeasureError("The browser closed the DevTools connection")
            if opcode == 9:
                self.send(data, 10)
            elif opcode in (0, 1, 2):
                self.parts.append(data)
                if first & 0x80:
                    whole, self.parts = b"".join(self.parts), []
                    return whole.decode("utf-8", "replace")

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class Browser:
    """One headless browser with one page, driven through the DevTools protocol."""

    def __init__(self, program, hosts, extra, timeout):
        self.timeout = timeout
        self.events = []
        self.sessions = {}   # frame targets in other processes: target id -> session id
        self.next_id = 0
        self.proc = self.channel = None
        base = os.path.join(os.path.expanduser("~"), ".corthex", "tmp")
        os.makedirs(base, exist_ok=True)
        self.profile = tempfile.mkdtemp(prefix="interaction-check-", dir=base)
        hosts = sorted(hosts)
        # Two fences keep the browser on the hosts it was given. No other host name resolves. And the proxy for every
        # other host, an address written as numbers included, is a loopback port that is bound and never listens, so
        # it refuses each connection before anything leaves this machine. <-loopback> takes away the browser's own
        # rule that this machine's and the link-local addresses skip the proxy; the names after it put back the allowed ones.
        self.sink = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sink.bind(("127.0.0.1", 0))
        args = [program, "--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + self.profile,
                "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
                "--disable-component-update", "--disable-sync", "--disable-default-apps", "--mute-audio",
                "--host-resolver-rules=MAP * ~NOTFOUND" + "".join(", EXCLUDE " + host for host in hosts),
                "--proxy-server=http://127.0.0.1:%d" % self.sink.getsockname()[1],
                "--proxy-bypass-list=<-loopback>;" + ";".join(hosts),
                "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
                "--window-size=1280,800"] + list(extra) + ["about:blank"]
        try:
            self.proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as e:
            self.close()
            raise MeasureError("Could not start the browser: %s (%s)" % (program, e))
        try:
            port = self._port()
            # Asked of the browser on this machine, never through a proxy the environment names.
            with build_opener(ProxyHandler({})).open("http://127.0.0.1:%d/json/list" % port, timeout=timeout) as response:
                targets = json.loads(response.read().decode("utf-8"))
            page = next(t for t in targets if t.get("type") == "page")
            self.channel = Channel(port, urlsplit(page["webSocketDebuggerUrl"]).path, timeout)
            for method in ("Page.enable", "Runtime.enable", "Network.enable", "DOM.enable"):
                self.call(method)
            self.call("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": False, "flatten": True})
        except (OSError, ValueError, StopIteration, KeyError) as e:
            self.close()
            raise MeasureError("Could not reach the browser's DevTools port (%s). If it needs a flag here, such as "
                               "--no-sandbox in a container, pass it with --chrome-arg." % e)
        except MeasureError:
            self.close()
            raise

    def _port(self):
        path = os.path.join(self.profile, "DevToolsActivePort")
        end = time.time() + self.timeout
        while time.time() < end:
            if self.proc.poll() is not None:
                raise OSError("the browser exited with code %s" % self.proc.returncode)
            try:
                with open(path, encoding="ascii") as handle:
                    return int(handle.readline().strip())
            except (OSError, ValueError):
                time.sleep(0.1)
        raise OSError("no DevToolsActivePort after %s s" % self.timeout)

    def call(self, method, params=None, session=None):
        self.next_id += 1
        message = {"id": self.next_id, "method": method, "params": params or {}}
        if session:
            message["sessionId"] = session
        try:
            self.channel.send(json.dumps(message))
            while True:
                data = json.loads(self.channel.recv())
                if data.get("id") == self.next_id:
                    if "error" in data:
                        raise MeasureError("%s: %s" % (method, data["error"].get("message", data["error"])))
                    return data.get("result", {})
                self._event(data)
        except OSError as e:
            raise MeasureError("%s: the browser did not answer (%s)" % (method, e))

    def _event(self, data):
        if data.get("method") == "Target.attachedToTarget":
            self.sessions[data["params"]["targetInfo"]["targetId"]] = data["params"]["sessionId"]
        elif data.get("method") == "Target.detachedFromTarget":
            self.sessions = {t: s for t, s in self.sessions.items() if s != data["params"].get("sessionId")}
        elif "method" in data and "sessionId" not in data:
            self.events.append(data)

    def pump(self, seconds):
        """Lets the page run for a while, collecting what the browser reports meanwhile."""
        end = time.time() + seconds
        while True:
            left = end - time.time()
            if left <= 0:
                return
            self.channel.sock.settimeout(left)
            try:
                self._event(json.loads(self.channel.recv()))
            except socket.timeout:
                return
            except OSError as e:
                raise MeasureError("The browser stopped answering (%s)" % e)
            finally:
                self.channel.sock.settimeout(self.timeout)

    def take(self, method):
        found = [e["params"] for e in self.events if e["method"] == method]
        self.events = [e for e in self.events if e["method"] != method]
        return found

    def evaluate(self, expression, context=None, session=None, by_value=True):
        params = {"expression": expression, "returnByValue": by_value, "awaitPromise": True}
        if context:
            params["contextId"] = context
        result = self.call("Runtime.evaluate", params, session)
        if "exceptionDetails" in result:
            detail = result["exceptionDetails"]
            raise MeasureError((detail.get("exception") or {}).get("description") or detail.get("text") or "the script failed")
        return result["result"].get("value") if by_value else result["result"]

    def close(self):
        if self.channel:
            self.channel.close()
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(10)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    self.proc.kill()
                    self.proc.wait(10)
                except (OSError, subprocess.TimeoutExpired):
                    pass
        self.sink.close()
        for _ in range(20):  # Windows keeps the profile's files locked for a moment after the browser exits
            shutil.rmtree(self.profile, ignore_errors=True)
            if not os.path.exists(self.profile):
                break
            time.sleep(0.25)


# ---------- What runs in the page ----------
# It reads the page. What it changes is small and undone at the end of a scene: data-ic* attributes that mark what it
# found, scroll positions it moves to an end and back, and one passive wheel listener that only records.
LIB = r"""
const css = (el) => getComputedStyle(el);
const oneLine = (t) => (t || "").replace(/\s+/g, " ").trim();
function where(el) {
  const parts = [];
  for (let e = el, d = 0; e && e.nodeType === 1 && d < 4; e = e.parentElement, d++) {
    let s = e.localName;
    if (e.id) { parts.unshift(s + "#" + CSS.escape(e.id)); break; }
    s += [...e.classList].slice(0, 2).map((c) => "." + CSS.escape(c)).join("");
    const p = e.parentElement;
    if (p) {
      const same = [...p.children].filter((c) => c.localName === e.localName);
      if (same.length > 1) s += ":nth-of-type(" + (same.indexOf(e) + 1) + ")";
    }
    parts.unshift(s);
  }
  return parts.join(" > ");
}
function shown(el) {
  if (!el || !el.isConnected) return false;
  if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
  const r = el.getBoundingClientRect();
  return r.width > 1 && r.height > 1 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth;
}
function rendered(el) {
  if (!el || !el.isConnected) return false;
  if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
  const r = el.getBoundingClientRect();
  return r.width > 1 && r.height > 1;
}
// The part of the box that the boxes around it leave in sight: each one that clips or scrolls cuts it to its own inside.
function inSightBox(el) {
  const r = el.getBoundingClientRect();
  const v = { left: r.left, top: r.top, right: r.right, bottom: r.bottom };
  for (let a = el.parentElement; a && a !== document.documentElement; a = a.parentElement) {
    const s = css(a);
    if (s.overflowX === "visible" && s.overflowY === "visible") continue;
    const ar = a.getBoundingClientRect(), html = a.clientWidth > 0 && a.clientHeight > 0;   // an SVG box has no client size
    const left = html ? ar.left + a.clientLeft : ar.left, top = html ? ar.top + a.clientTop : ar.top;
    if (s.overflowX !== "visible") { v.left = Math.max(v.left, left); v.right = Math.min(v.right, html ? left + a.clientWidth : ar.right); }
    if (s.overflowY !== "visible") { v.top = Math.max(v.top, top); v.bottom = Math.min(v.bottom, html ? top + a.clientHeight : ar.bottom); }
  }
  return v;
}
// How many pixels of the box's right and bottom edges are out of sight.
function clipped(el) {
  const r = el.getBoundingClientRect(), v = inSightBox(el);
  return { right: Math.max(0, Math.round(r.right - v.right)), bottom: Math.max(0, Math.round(r.bottom - v.bottom)) };
}
// Is the text cut with an ellipsis or a line clamp, so that part of it is not drawn?
function cutText(el) {
  const s = css(el);
  if (!oneLine(el.textContent)) return false;
  if (s.textOverflow === "ellipsis" && /hidden|clip/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 1) return true;
  const clamp = s.getPropertyValue("-webkit-line-clamp") || s.webkitLineClamp;
  return !!clamp && clamp !== "none" && el.scrollHeight > el.clientHeight + 1;
}
// What leads from a cut text to the whole of it: a control around it, a title, or nothing in the markup.
function wayToWhole(el) {
  const text = oneLine(el.textContent);
  if (el.closest("a[href], button, summary, [role=button], [role=link], [role=tab], [role=option], [role=treeitem], [tabindex]:not([tabindex='-1']), [aria-expanded], [aria-describedby], [aria-details]")) return "control";
  for (let e = el; e && e !== document.body; e = e.parentElement) {
    const t = oneLine(e.getAttribute("title"));
    if (t && (t.includes(text.slice(0, 40)) || text.includes(t.slice(0, 40)))) return "title";
  }
  return "none";
}
const box = (el) => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };
const one = (sel) => { try { return document.querySelector(sel); } catch (e) { return null; } };
const scrollsY = (el) => /auto|scroll|overlay/.test(css(el).overflowY) && el.scrollHeight - el.clientHeight > 4;
const scrollsX = (el) => /auto|scroll|overlay/.test(css(el).overflowX) && el.scrollWidth - el.clientWidth > 4;
const root = () => document.scrollingElement || document.documentElement;
// The layer an element belongs to: the nearest box laid over or beside the page, which is a fixed or sticky box, a
// dialog, a complementary region, or an absolute box that no box around it clips (a board's sheet is not a layer).
function layerOf(el) {
  for (let e = el; e && e !== document.body && e !== document.documentElement; e = e.parentElement) {
    const s = css(e), role = e.getAttribute("role");
    if (s.position === "fixed" || s.position === "sticky" || e.localName === "dialog" || role === "dialog" || role === "alertdialog") return e;
    if (e.localName === "aside" || role === "complementary") return e;
    if (s.position === "absolute" && e.getBoundingClientRect().height >= innerHeight * 0.5) {
      let free = true;
      for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) if (css(a).overflow !== "visible") { free = false; break; }
      if (free) return e;
    }
  }
  return null;
}
const outOfFlow = (el) => /fixed|absolute/.test(css(el).position);
function outer(el) {
  const out = [];
  for (let e = el.parentElement; e; e = e.parentElement) if (e !== root() && (scrollsY(e) || scrollsX(e))) out.push(e);
  return out;
}
const pageScrolls = () => root().scrollHeight - innerHeight > 4;
const positions = (el) => outer(el).map((e) => e.scrollTop).concat([scrollY]);
// A point inside the box that the box itself, or something in it, answers to.
function pointIn(el, bare) {
  const r = el.getBoundingClientRect();
  const x0 = Math.max(r.left, 0), x1 = Math.min(r.right, innerWidth), y0 = Math.max(r.top, 0), y1 = Math.min(r.bottom, innerHeight);
  let fallback = null;
  for (const fy of [0.5, 0.3, 0.7, 0.15, 0.85]) for (const fx of [0.5, 0.3, 0.7, 0.15, 0.85]) {
    const x = Math.round(x0 + (x1 - x0) * fx), y = Math.round(y0 + (y1 - y0) * fy);
    const hit = document.elementFromPoint(x, y);
    if (!hit || !(hit === el || el.contains(hit))) continue;
    if (!fallback) fallback = [x, y];
    if (!bare) return [x, y];
    if (hit === el || (!hit.closest("a, button, input, select, textarea, [draggable=true], [role=button]") && !oneLine(hit.textContent))) return [x, y];
  }
  return fallback;
}
const NAME = /close|dismiss|닫기|닫음/i;
const nameOf = (el) => oneLine(el.getAttribute("aria-label") || el.getAttribute("title") || el.textContent).slice(0, 60);
function closeIn(layer) {
  for (const c of layer.querySelectorAll("button, a[href], [role=button], [aria-label], summary")) {
    if (!shown(c)) continue;
    const n = nameOf(c);
    if (NAME.test(n) || /^[×✕✖xX]$/.test(n) || c.hasAttribute("data-close") || c.hasAttribute("data-dismiss")) return c;
  }
  return null;
}
// The elements whose drawn size shows the scale of what a picture holds.
function marks(el) {
  const out = [];
  for (const c of el.querySelectorAll("*")) {
    if (out.length >= 12) break;
    const r = c.getBoundingClientRect();
    if (r.width < 4 || r.height < 4 || c.children.length > 3) continue;
    out.push(c);
  }
  return out.length ? out : [...el.children].slice(0, 12);
}
function measure(el) {
  const ms = marks(el).map((m) => box(m));
  return { marks: ms, sw: el.scrollWidth, sh: el.scrollHeight, sl: el.scrollLeft, st: el.scrollTop, pageY: scrollY, pageX: scrollX,
           outer: positions(el), vv: window.visualViewport ? visualViewport.scale : 1, dpr: devicePixelRatio };
}
"""

DISCOVER = r"""
(() => {
  const out = { vw: innerWidth, vh: innerHeight, pageScrolls: pageScrolls(), scrollers: [], frames: [], pictures: [], layers: [], controls: [], truncated: 0, cut: [] };
  const tag = (el, list) => { const i = list.length; el.setAttribute("data-ic", (el.getAttribute("data-ic") || "") + " " + list.kind + i); return i; };
  out.scrollers.kind = "s"; out.frames.kind = "f"; out.pictures.kind = "p"; out.layers.kind = "l";
  for (const el of document.body.querySelectorAll("*")) { el.removeAttribute("data-ic"); el.removeAttribute("data-ic-cut"); }
  const layers = new Map();
  const all = [...document.body.querySelectorAll("*")];
  for (const el of all) {
    // A cut text counts wherever it is drawn: a board holds most of its boxes outside the window.
    if (rendered(el) && cutText(el)) {
      out.truncated++;
      if (out.cut.length < 60) { const c = { where: where(el), text: oneLine(el.textContent).slice(0, 80), way: wayToWhole(el) }; el.setAttribute("data-ic-cut", String(out.cut.length)); out.cut.push(c); }
    }
    if (!shown(el)) continue;
    const r = el.getBoundingClientRect();
    const y = scrollsY(el), x = scrollsX(el);
    if ((y || x) && r.width >= 40 && r.height >= 40 && el !== root() && el !== document.body) {
      const s = css(el), layer = layerOf(el);
      const wide = x && y && !el.querySelector("table, pre");
      const bar = el.offsetWidth - el.clientWidth - parseFloat(s.borderLeftWidth) - parseFloat(s.borderRightWidth);
      // What shows that there is more below: a bar, or something cut by the bottom edge.
      const edge = r.top + el.clientTop + el.clientHeight;
      let cut = false;
      for (const c of el.querySelectorAll("*")) {
        if (c.children.length) continue;
        const cr = c.getBoundingClientRect();
        if (cr.width > 1 && cr.top < edge - 4 && cr.bottom > edge + 4 && cr.left < r.right && cr.right > r.left) { cut = true; break; }
      }
      const item = { where: where(el), box: box(el), y, x, layer: !!layer, contain: s.overscrollBehaviorY !== "auto", bar: bar > 0,
                     barless: s.scrollbarWidth === "none" || (bar <= 0 && y), cut, more: el.scrollHeight - el.clientHeight - el.scrollTop > 4,
                     canChain: outer(el).length > 0 || pageScrolls(), tall: r.height >= innerHeight * 0.5, wide };
      item.i = tag(el, out.scrollers);
      out.scrollers.push(item);
      if (wide) { const p = { where: item.where, box: item.box, auto: true }; p.i = tag(el, out.pictures); out.pictures.push(p); }
    }
    if (el.localName === "iframe" && r.width >= 100 && r.height >= 100) {
      const room = layerOf(el) || one("main, [role=main]") || document.body;
      const rr = room.getBoundingClientRect();
      const f = { where: where(el), box: box(el), inner: r.width * (el.offsetWidth ? el.clientWidth / el.offsetWidth : 1), sandbox: el.getAttribute("sandbox"), clip: clipped(el),
                  room: { w: Math.min(rr.right, innerWidth) - Math.max(rr.left, 0), h: Math.min(rr.bottom, innerHeight) - Math.max(rr.top, 0) } };
      f.i = tag(el, out.frames);
      out.frames.push(f);
    }
    // A picture: a canvas, a drawing, or a box that takes the gestures over itself (touch-action: none, a grab cursor).
    const st = css(el);
    const surface = el.localName === "canvas" || el.localName === "svg" || /^(img|application|figure)$/.test(el.getAttribute("role") || "") ||
      (st.touchAction === "none" && !el.matches("button, a, input")) || /^(grab|grabbing|all-scroll|zoom-in)$/.test(st.cursor);
    if (surface && r.width >= 240 && r.height >= 180 && !el.closest("a, button")) {
      const holder = el.parentElement && css(el.parentElement).overflow !== "visible" && el.parentElement !== document.body ? el.parentElement : el;
      const taken = (e) => (e.getAttribute("data-ic") || "").includes(" p");
      if (!taken(holder) && !taken(el) && !(el.parentElement && el.parentElement.closest("[data-ic*=' p']"))) {
        const p = { where: where(holder), box: box(holder), auto: true }; p.i = tag(holder, out.pictures); out.pictures.push(p);
      }
    }
    const layer = layerOf(el);
    if (layer && !layers.has(layer)) layers.set(layer, null);
  }
  for (const layer of layers.keys()) {
    if (!shown(layer)) continue;
    const r = layer.getBoundingClientRect();
    if (r.width < 240 || r.height < innerHeight * 0.6) continue;           // a panel, not a menu, a tooltip or a toast
    if (r.width >= innerWidth * 0.95 && css(layer).position === "sticky") continue;
    const side = r.left <= 16 ? "left" : r.right >= innerWidth - 16 ? "right" : "middle";
    const modal = layer.getAttribute("aria-modal") === "true" || (layer.localName === "dialog" && layer.matches(":modal"));
    // What lies under the panel that a person could otherwise read or press: text lines, controls, images and frames
    // of the rest of the page whose drawn boxes the panel overlaps. A panel in the page's flow takes its own room.
    const under = [];
    if (outOfFlow(layer)) {
      const hit = (b) => Math.min(b.right, r.right) - Math.max(b.left, r.left) > 4 && Math.min(b.bottom, r.bottom) - Math.max(b.top, r.top) > 4 &&
        b.bottom > 0 && b.top < innerHeight;
      const range = document.createRange();
      let looked = 0;
      for (const c of all) {
        if (++looked > 4000 || under.length >= 40) break;
        if (c === layer || layer.contains(c) || c.contains(layer) || !hit(c.getBoundingClientRect()) || !shown(c)) continue;
        const v = inSightBox(c);                                                   // what a scroll box hides is not under the panel
        if (!hit(v)) continue;
        const other = layerOf(c);
        if (other && other !== layer) continue;
        if (c.matches("a[href], button, input, select, textarea, [role=button], iframe, img, svg, canvas, video")) { under.push(c); continue; }
        for (const n of c.childNodes) {
          if (n.nodeType !== 3 || !n.data.trim()) continue;
          range.selectNodeContents(n);
          const inSight = (b) => hit({ left: Math.max(b.left, v.left), top: Math.max(b.top, v.top), right: Math.min(b.right, v.right), bottom: Math.min(b.bottom, v.bottom) });
          if ([...range.getClientRects()].some(inSight)) { under.push(c); break; }
        }
      }
    }
    // A scrim: something that takes the presses over the rest of the screen.
    let scrim = false;
    const probe = side === "right" ? [Math.max(r.left - 40, 4), innerHeight / 2] : side === "left" ? [Math.min(r.right + 40, innerWidth - 4), innerHeight / 2] : [8, 8];
    const top = document.elementFromPoint(probe[0], probe[1]);
    if (top && !layer.contains(top)) {
      const tr = top.getBoundingClientRect(), ts = css(top);
      scrim = tr.width >= innerWidth * 0.9 && tr.height >= innerHeight * 0.9 && (ts.position === "fixed" || ts.position === "absolute");
    }
    if (modal && layer.localName === "dialog") scrim = true;               // a modal dialog element makes the rest inert itself
    const close = closeIn(layer);
    const inner = [...layer.querySelectorAll("*")].filter((e) => scrollsY(e) && shown(e));
    if (scrollsY(layer)) inner.unshift(layer);
    const item = { where: where(layer), box: box(layer), side, modal, scrim, covered: under.length, under: under.slice(0, 3).map(where),
                   close: close ? where(close) : null, closeName: close ? nameOf(close) : null, scrolls: inner.length > 0 };
    item.i = tag(layer, out.layers);
    if (close) close.setAttribute("data-ic-close", String(item.i));
    if (inner.length) inner[0].setAttribute("data-ic-body", String(item.i));
    out.layers.push(item);
  }
  const seenNames = new Set();
  for (const c of document.querySelectorAll("a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=tab], [role=menuitem], [role=switch], [role=checkbox]")) {
    if (out.controls.length >= 200) break;
    if (!shown(c)) continue;
    const name = nameOf(c) || oneLine(c.getAttribute("placeholder")) || "(no name)";
    const role = c.getAttribute("role") || c.localName;
    if (seenNames.has(role + "|" + name)) continue;
    seenNames.add(role + "|" + name);
    out.controls.push({ role, name });
  }
  return out;
})()
"""

FRAME_INFO = r"""
(() => {
  const d = document.scrollingElement || document.documentElement;
  const s = getComputedStyle(document.documentElement), b = document.body ? getComputedStyle(document.body) : s;
  const sizes = [];
  const walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n && sizes.length < 400; n = walker.nextNode()) {
    if (n.data.trim().length > 1 && n.parentElement) sizes.push(parseFloat(getComputedStyle(n.parentElement).fontSize) || 0);
  }
  sizes.sort((a, b) => a - b);
  let cut = false;
  for (const c of document.querySelectorAll("body *")) {
    if (c.children.length) continue;
    const r = c.getBoundingClientRect();
    if (r.width > 1 && r.top < innerHeight - 4 && r.bottom > innerHeight + 4) { cut = true; break; }
  }
  return { iw: innerWidth, ih: innerHeight, sw: d.scrollWidth, sh: d.scrollHeight, bar: innerWidth - document.documentElement.clientWidth > 0, barw: innerWidth - document.documentElement.clientWidth,
           barless: s.scrollbarWidth === "none" || b.scrollbarWidth === "none", contain: s.overscrollBehaviorY !== "auto" || b.overscrollBehaviorY !== "auto",
           font: sizes.length ? sizes[Math.floor(sizes.length / 2)] : 0, cut };
})()
"""


def js(body, **values):
    """A script for the page: the helpers, the values as constants, then the body."""
    consts = "".join("const %s = %s;\n" % (name, json.dumps(value)) for name, value in values.items())
    return "(() => {\n" + LIB + consts + body + "\n})()"


class Scene:
    """One state of one route at one width, and the checks run on it."""

    def __init__(self, browser, report, name, width, settle):
        self.b, self.report, self.name, self.width, self.settle = browser, report, name, width, settle
        self.clicks = 0
        self.plan_pins = False   # the plan names its own close control to check
        self.shell = set()   # the layers there before the scene's steps: parts of the shell, not panels a step opened
        self.record = {"name": name, "width": width, "behaviours": {}, "controls": []}

    def add(self, level, check, msg, where="", **extra):
        self.report.add(level, check, msg, where, scene=self.name, width=self.width, **extra)

    def behaviour(self, key, ok):
        self.record["behaviours"][key] = bool(ok)

    def ev(self, body, **values):
        return self.b.evaluate(js(body, **values))

    def wait(self, seconds=None):
        self.b.pump(self.settle if seconds is None else seconds)

    # ----- the hand -----
    def mouse(self, kind, x, y, **more):
        params = {"type": kind, "x": x, "y": y}
        params.update(more)
        self.b.call("Input.dispatchMouseEvent", params)

    def wheel(self, x, y, dy, ctrl=False):
        self.mouse("mouseMoved", x, y)
        self.mouse("mouseWheel", x, y, deltaX=0, deltaY=dy, modifiers=CTRL if ctrl else 0)

    def drag(self, x, y, dx, dy):
        self.mouse("mouseMoved", x, y)
        self.mouse("mousePressed", x, y, button="left", buttons=1, clickCount=1)
        for step in range(1, 9):
            self.mouse("mouseMoved", x + dx * step / 8.0, y + dy * step / 8.0, button="left", buttons=1)
            self.wait(0.02)
        self.mouse("mouseReleased", x + dx, y + dy, button="left", clickCount=1)

    def key(self, name):
        codes = {"Escape": 27, "Enter": 13, "Tab": 9, " ": 32, "ArrowDown": 40, "ArrowUp": 38, "ArrowLeft": 37, "ArrowRight": 39}
        params = {"key": name, "code": "Space" if name == " " else name, "windowsVirtualKeyCode": codes.get(name, 0)}
        self.b.call("Input.dispatchKeyEvent", dict(params, type="rawKeyDown"))
        self.b.call("Input.dispatchKeyEvent", dict(params, type="keyUp"))

    def settled(self, body, tries=20, **values):
        """Reads a value until two readings agree, so a smooth scroll or a transition has ended."""
        last = self.ev(body, **values)
        for _ in range(tries):
            self.wait(0.08)
            now = self.ev(body, **values)
            if now == last:
                return now
            last = now
        return last

    def point(self, selector, bare=False):
        found = self.ev("const el = one(SEL); if (!el) return null; if (!shown(el)) el.scrollIntoView({ block: 'center', inline: 'center' });"
                        " return pointIn(el, BARE);", SEL=selector, BARE=bare)
        if not found:
            self.wait(0.2)
            found = self.ev("const el = one(SEL); return el ? pointIn(el, BARE) : null;", SEL=selector, BARE=bare)
        return found

    # ----- steps a plan asks for -----
    def step(self, action):
        if "click" in action or "hover" in action:
            selector = action.get("click") or action.get("hover")
            at = self.point(selector)
            if not at:
                raise MeasureError("Nothing to %s at %s" % ("click" if "click" in action else "hover", selector))
            self.mouse("mouseMoved", at[0], at[1])
            if "click" in action:
                button = action.get("button", "left")
                self.mouse("mousePressed", at[0], at[1], button=button, buttons=1, clickCount=1)
                self.mouse("mouseReleased", at[0], at[1], button=button, clickCount=1)
                self.clicks += 1
        elif "press" in action:
            self.key(action["press"])
        elif "type" in action:
            self.b.call("Input.insertText", {"text": str(action["type"])})
        elif "wait_for" in action:
            end = time.time() + float(action.get("timeout", 10))
            while not self.ev("return shown(one(SEL));", SEL=action["wait_for"]):
                if time.time() > end:
                    raise MeasureError("Nothing appeared at %s" % action["wait_for"])
                self.wait(0.1)
        elif "wait" in action:
            self.wait(float(action["wait"]) / 1000.0)
        else:
            raise MeasureError("A step this script does not know: %s" % json.dumps(action))
        self.wait()

    # ----- scrolling -----
    def chain(self, selector, item, declared=False, frame=None):
        """At the end of a scroll box, does one more turn of the wheel move what is behind it?"""
        if frame:
            at = [item["box"]["x"] + item["box"]["w"] / 2.0, item["box"]["y"] + item["box"]["h"] / 2.0]
            before = self.ev("return [scrollY].concat(outer(one(SEL)).map((e) => e.scrollTop)).concat([one(SEL).parentElement ? 0 : 0]);", SEL=selector)
            self.b.evaluate("(document.scrollingElement || document.documentElement).scrollTop = 1e7", **frame)
        else:
            at = self.point(selector)
            if not at:
                return
            before = self.ev("const el = one(SEL); const p = positions(el); el.setAttribute('data-ic-top', el.scrollTop); el.scrollTop = el.scrollHeight; return p;", SEL=selector)
        self.wait(0.6)   # a new wheel gesture: within one gesture the browser keeps scrolling the box it started on
        for _ in range(3):
            self.wheel(at[0], at[1], 120)
            self.wait(0.05)
        read = "return [scrollY].concat(outer(one(SEL)).map((e) => e.scrollTop)).concat([0]);" if frame else "return positions(one(SEL));"
        after = self.settled(read, SEL=selector)
        moved = any(abs(a - b) > 1 for a, b in zip(after, before))
        if frame:
            self.b.evaluate("(document.scrollingElement || document.documentElement).scrollTop = 0", **frame)
            self.ev("scrollTo(scrollX, Y); outer(one(SEL)).forEach((e, i) => { e.scrollTop = TOPS[i]; });", SEL=selector, Y=before[0], TOPS=before[1:-1])
        else:
            self.ev("const el = one(SEL); el.scrollTop = +el.getAttribute('data-ic-top'); el.removeAttribute('data-ic-top');"
                    " outer(el).forEach((e, i) => { e.scrollTop = TOPS[i]; }); scrollTo(scrollX, Y);", SEL=selector, TOPS=before[:-1], Y=before[-1])
        self.wait(0.1)
        self.behaviour("keeps the wheel: " + item["where"], not moved)
        if not moved:
            return
        what = "The frame" if frame else "The scroll box"
        if frame or declared or item.get("layer"):
            self.add("error", "scroll-chain", what + " hands the wheel to the page behind it at its end (scroll chaining): set "
                     "overscroll-behavior: contain on " + ("the framed page's root" if frame else "it"), item["where"])
        elif item.get("tall"):
            self.add("warn", "scroll-chain", what + " fills half the screen and hands the wheel to the page at its end: contain it, "
                     "or give the reason", item["where"])
        else:
            self.add("info", "scroll-chain-flow", "A small scroll box in the page's flow passes the wheel on at its end (the browser's default)", item["where"])

    # ----- long text -----
    def cut(self, items):
        """A text cut with an ellipsis needs a way to the whole of it. Hovering is tried on a few the markup gives none."""
        if not items:
            return
        bare = [(i, c) for i, c in enumerate(items) if c["way"] == "none"]
        tried = shown_on_hover = 0
        count = ("const text = oneLine(el.textContent); let n = 0; for (const c of document.body.querySelectorAll('*')) {"
                 " if (c === el || c.contains(el) || el.contains(c) || !shown(c) || cutText(c)) continue;"
                 " if (oneLine(c.textContent).includes(text) || oneLine(c.getAttribute('aria-label')).includes(text)) n++; } return n;")
        for i, c in bare[:3]:
            sel = "[data-ic-cut='%d']" % i
            self.ev("const el = one(SEL); window.__icBack = outer(el).map((e) => [e, e.scrollLeft, e.scrollTop]).concat([[null, scrollX, scrollY]]);"
                    " if (!shown(el)) el.scrollIntoView({ block: 'center', inline: 'center' });", SEL=sel)
            self.wait(0.15)
            at = self.ev("const el = one(SEL); return el ? pointIn(el, false) : null;", SEL=sel)
            if at:
                self.mouse("mouseMoved", 1, 1)
                self.wait(0.1)
                before = self.ev("const el = one(SEL); " + count, SEL=sel)
                self.mouse("mouseMoved", at[0], at[1])
                self.wait(0.9)   # a tooltip waits before it shows
                tried += 1
                if self.ev("const el = one(SEL); " + count, SEL=sel) > before:
                    shown_on_hover += 1
                self.mouse("mouseMoved", 1, 1)
            self.ev("for (const [e, x, y] of window.__icBack || []) { if (e) { e.scrollLeft = x; e.scrollTop = y; } else scrollTo(x, y); } delete window.__icBack;")
            self.wait(0.1)
        if tried and shown_on_hover == tried:
            for _, c in bare:
                c["way"] = "hover"
        ways = {way: sum(1 for c in items if c["way"] == way) for way in ("none", "title", "hover", "control")}
        self.behaviour("every cut text leads to the whole text", ways["none"] == 0)
        example = next((c for c in items if c["way"] == "none"), None) or next((c for c in items if c["way"] in ("title", "hover")), items[0])
        such = ', such as "%s"' % example["text"][:60]
        if ways["none"]:
            self.add("error", "text-cut", "%d texts are cut with an ellipsis and nothing leads to the whole text: no control around them, no "
                     "title, and nothing shown on hover%s. Let the box grow or wrap, or open the whole text on a press" % (ways["none"], such), example["where"])
        elif ways["title"] or ways["hover"]:
            self.add("warn", "text-cut", "%d texts are cut with an ellipsis and only hovering shows the whole text%s: a keyboard and a touch "
                     "screen cannot hover" % (ways["title"] + ways["hover"], such), example["where"])
        else:
            self.add("info", "text-cut", "%d texts are cut with an ellipsis, each inside a control that can lead to the whole text%s" % (len(items), such), example["where"])

    # ----- pictures: diagrams, boards, canvases -----
    def picture(self, selector, item, declared=None):
        level = "error" if declared is not None else "warn"
        declared = declared or {}
        at = self.point(selector, bare=True)
        if not at:
            return
        read = "return measure(one(SEL));"
        self.ev("window.__icWheel = []; if (!window.__icWatch) { window.__icWatch = true; addEventListener('wheel', (e) => {"
                " window.__icWheel.push({ ctrl: e.ctrlKey, stopped: e.defaultPrevented }); }, { passive: true }); }")
        shot = lambda: self.b.call("Page.captureScreenshot", {"format": "png", "clip": dict(
            x=item["box"]["x"], y=item["box"]["y"], width=max(item["box"]["w"], 1), height=max(item["box"]["h"], 1), scale=1)}).get("data")
        before, image = self.settled(read, SEL=selector), shot()
        self.wait(0.6)
        for _ in range(3):
            self.wheel(at[0], at[1], -120, ctrl=True)
            self.wait(0.05)
        after = self.settled(read, SEL=selector)
        seen = [e for e in self.ev("return window.__icWheel;") if e["ctrl"]]
        scale = _scale(before, after)
        zoomed = abs(scale - 1) >= 0.03 or (not before["marks"] and shot() != image and after["outer"] == before["outer"])
        stopped = bool(seen) and all(e["stopped"] for e in seen)
        self.behaviour("Ctrl + wheel zooms: " + item["where"], zoomed)
        if not zoomed:
            self.add(level, "zoom-missing", "Ctrl + wheel over the picture does not zoom it" +
                     ("" if stopped else ", and the browser zooms the whole page instead"), item["where"])
        elif not stopped:
            self.add("error", "zoom-browser", "The picture zooms but does not cancel the wheel event, so the browser zooms the whole "
                     "page at the same time: call preventDefault() in a listener added with { passive: false }", item["where"])
        if zoomed:   # back to where it was
            for _ in range(3):
                self.wheel(at[0], at[1], 120, ctrl=True)
                self.wait(0.05)
            self.settled(read, SEL=selector)
        # the wheel alone: boards differ here, so it is reported, and judged only when the plan says what it should do
        self.wait(0.6)
        before = self.settled(read, SEL=selector)
        self.wheel(at[0], at[1], 120)
        after = self.settled(read, SEL=selector)
        does = ("zooms" if abs(_scale(before, after) - 1) >= 0.03 else
                "pans" if _shift(before, after) != (0, 0) or (after["sl"], after["st"]) != (before["sl"], before["st"]) else
                "scrolls the page" if after["outer"] != before["outer"] else "does nothing")
        self.record["behaviours"]["wheel alone: " + item["where"]] = does
        self.ev("const m = MEASURE; const el = one(SEL); el.scrollLeft = m.sl; el.scrollTop = m.st; outer(el).forEach((e, i) => { e.scrollTop = m.outer[i]; }); scrollTo(m.pageX, m.pageY);",
                SEL=selector, MEASURE=before)
        wanted = {"pan": "pans", "zoom": "zooms", "page": "scrolls the page"}.get(declared.get("wheel"))
        if wanted and does != wanted:
            self.add("error", "wheel-plain", "The wheel alone %s over the picture; the plan says it %s" % (does, wanted), item["where"])
        else:
            self.add("info", "wheel-plain", "The wheel alone %s over the picture" % does, item["where"])
        # a drag with the left button
        self.wait(0.2)
        before = self.settled(read, SEL=selector)
        self.drag(at[0], at[1], -90, -60)
        after = self.settled(read, SEL=selector)
        dx, dy = _shift(before, after)
        by_scroll = (after["sl"] - before["sl"], after["st"] - before["st"])
        panned = (abs(dx) >= 30 or abs(dy) >= 20) or (abs(by_scroll[0]) >= 30 or abs(by_scroll[1]) >= 20)
        if not panned and not before["marks"]:
            panned = shot() != image
        self.behaviour("a drag moves: " + item["where"], panned)
        if panned:
            self.drag(at[0] - 90, at[1] - 60, 90, 60)
            self.settled(read, SEL=selector)
        elif declared.get("pan", True):
            self.add(level, "pan-missing", "Dragging with the left button does not move the picture", item["where"])
        controls = self.ev("const r = one(SEL).getBoundingClientRect(), zoom = new RegExp(ZOOM, 'i'); let n = 0;"
                           " for (const c of document.querySelectorAll('button, [role=button], a[href], input[type=range]')) {"
                           "  if (!shown(c) || !zoom.test(nameOf(c))) continue; const b = c.getBoundingClientRect();"
                           "  const gap = Math.max(b.left - r.right, r.left - b.right, b.top - r.bottom, r.top - b.bottom, 0); if (gap <= 240) n++; }"
                           " return n;", SEL=selector, ZOOM=ZOOM_NAMES)
        self.behaviour("zoom buttons: " + item["where"], controls > 0)
        if not controls and (zoomed or declared):
            self.add("warn", "zoom-controls", "No button zooms the picture in, out or to fit: a wheel and a drag are not the only way in "
                     "(WCAG 2.5.1, 2.5.7, 2.1.1)", item["where"])

    # ----- panels -----
    def panel(self, selector, item, declared=None):
        mode = (declared or {}).get("mode")
        where = item["where"]
        hides = item["covered"] > 0
        self.behaviour("leaves the content beside it in view: " + where, not hides or item["scrim"])
        if mode == "overlay" or (mode is None and (item["modal"] or item["scrim"])):
            if not item["scrim"]:
                self.add("error", "panel-modal", "A panel over the content with no scrim: what is under it still takes presses it cannot show", where)
        elif hides:
            under = ", for example " + item["under"][0] if item["under"] else ""
            if where in self.shell and mode is None:
                self.add("error" if self.width >= WIDE else "info", "panel-covers", "A fixed part of the shell covers this route's content "
                         "(%d texts, controls or images under it%s): the route leaves it no room, as a route still on an older layout does" %
                         (item["covered"], under), where)
            elif self.width >= WIDE or mode == "push":
                self.add("error", "panel-covers", "The side panel covers the content beside it instead of pushing it (%d texts, controls or "
                         "images under it%s): shrink the content by the panel's width, or make it a modal with a scrim" % (item["covered"], under), where)
            else:
                self.add("info", "panel-covers", "The panel covers the content at this width (under %d px a modal is usual: give it a scrim)" % WIDE, where)
        if not item["close"]:
            if where not in self.shell or item["modal"] or item["scrim"]:
                self.add("warn", "close-missing", "No close control found in the panel (a button named close, 닫기 or ×)", where)
        elif item["scrolls"] and not self.plan_pins:
            self.pinned("[data-ic-close='%d']" % item["i"], "[data-ic-body='%d']" % item["i"], item["close"], where)

    def pinned(self, control, body, name, where):
        """Does the control stay in reach wherever the box around it is scrolled?"""
        lost = []
        top = self.ev("return one(BODY).scrollTop;", BODY=body)
        for part, label in ((0, "top"), (0.5, "middle"), (1, "bottom")):
            self.ev("const el = one(BODY); el.scrollTop = (el.scrollHeight - el.clientHeight) * PART;", BODY=body, PART=part)
            self.wait(0.12)
            ok = self.ev("const c = one(SEL); if (!c || !shown(c)) return false; const r = c.getBoundingClientRect();"
                         " const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!hit && (hit === c || c.contains(hit));", SEL=control)
            if not ok:
                lost.append(label)
        self.ev("one(BODY).scrollTop = TOP;", BODY=body, TOP=top)
        self.behaviour("close stays in reach: " + where, not lost)
        if lost:
            self.add("error", "close-away", "The close control is out of reach when the panel is scrolled to its %s: keep it in a header that "
                     "does not scroll (position: sticky; top: 0)" % " and ".join(lost), name)

    def escape(self, layers):
        for item in layers:
            sel = "[data-ic~='l%d']" % item["i"]
            if item["where"] in self.shell and not (item["modal"] or item["scrim"]):
                continue
            if not self.ev("return shown(one(SEL));", SEL=sel):
                continue
            self.key("Escape")
            self.wait(0.4)
            closed = not self.ev("return shown(one(SEL));", SEL=sel)
            self.behaviour("Escape closes: " + item["where"], closed)
            if not closed and (item["modal"] or item["scrim"]):
                self.add("error", "panel-modal", "Escape does not close the modal (WAI-ARIA dialog pattern)", item["where"])
            elif not closed:
                self.add("info", "escape", "Escape does not close the panel", item["where"])
            return

    # ----- frames -----
    def frame(self, selector, item, declared=None):
        declared = declared or {}
        where = item["where"]
        context = self._frame_context(selector)
        inner = self.b.evaluate(FRAME_INFO, **context) if context else None
        bx, room = item["box"], item["room"]
        fill = declared.get("fill")
        if inner:
            drawn = item["inner"] / float(inner["iw"]) if inner["iw"] else 1.0
            needs = inner["sh"] > inner["ih"] + 4 or inner["sw"] > inner["iw"] + 4
            text = inner["font"] * drawn
            self.record["behaviours"]["frame: " + where] = "%dx%d box, page laid out %d wide, drawn at %d%%" % (bx["w"], bx["h"], inner["iw"], round(drawn * 100))
            device = declared.get("device")
            if device and abs(inner["iw"] - device) > 2:
                self.add("error", "frame-narrow", "The framed page is laid out %d px wide, not the %d px it was designed for: give the frame that "
                         "width and scale it to fit" % (inner["iw"], device), where)
            elif inner["iw"] < REFLOW:
                self.add("error", "frame-narrow", "The framed page is laid out %d px wide, narrower than any screen it is for (%d px)" % (inner["iw"], REFLOW), where)
            if 0 < text < SMALL_TEXT:
                self.add("error", "frame-tiny", "The frame draws its page at %d%%, so its text is about %.1f px" % (round(drawn * 100), text), where)
            clip = item.get("clip") or {"right": 0, "bottom": 0}
            if clip["right"] > 2 or clip["bottom"] > 2:
                hides = inner["sh"] > inner["ih"] + 4 and inner["barw"] > 0 and clip["right"] >= inner["barw"] / 2.0
                self.add("error" if hides else "warn", "frame-clipped", "The box around the frame keeps %d px of its right edge and %d px of its "
                         "bottom out of sight%s" % (clip["right"], clip["bottom"], ": the frame's scroll bar is in that part, so nothing shows how "
                         "far its page goes on. Fit the frame to the box" if hides else ""), where)
            if needs and inner["sh"] > inner["ih"] + 4 and (inner["barless"] or not inner["bar"]) and not inner["cut"]:
                self.add("warn", "scroll-cue", "The framed page goes on below the frame and nothing shows it: no scroll bar, and nothing cut by "
                         "the bottom edge", where)
            if needs and not inner["contain"] and context:
                self.chain(selector, item, frame=context)
        else:
            needs = False
            self.report.not_measured.add("Inside a frame this browser would not open to the script (%s)" % where)
        used_w, used_h = bx["w"] / max(room["w"], 1.0), bx["h"] / max(room["h"], 1.0)
        if fill and (used_w < fill or used_h < fill):
            self.add("error", "frame-small", "The frame takes %d%% of the width and %d%% of the height it has room for; the plan asks for %d%%" %
                     (round(used_w * 100), round(used_h * 100), round(fill * 100)), where)
        elif not fill and needs and (used_w < 0.6 or used_h < 0.6):
            self.add("warn", "frame-small", "The frame takes %d%% of the width and %d%% of the height it has room for, and its page does not fit in it" %
                     (round(used_w * 100), round(used_h * 100)), where)

    def _frame_context(self, selector):
        """Where to run a script inside the frame: an isolated world in this process, or the frame's own session."""
        try:
            remote = self.b.evaluate(js("return one(SEL);", SEL=selector), by_value=False)
            node = self.b.call("DOM.describeNode", {"objectId": remote["objectId"]})["node"]
            frame_id = node.get("frameId")
            if not frame_id:
                return None
            if frame_id in self.b.sessions:
                return {"session": self.b.sessions[frame_id]}
            world = self.b.call("Page.createIsolatedWorld", {"frameId": frame_id})
            return {"context": world["executionContextId"]}
        except (MeasureError, KeyError):
            return None

    # ----- everything the scene shows -----
    def run(self, spec):
        expect = spec.get("expect", [])
        skip = spec.get("skip", [])
        found = self.ev("return " + DISCOVER.strip() + ";")
        self.record["controls"] = found["controls"]
        self.record["truncated"] = found["truncated"]
        skipped = lambda sel: bool(skip) and self.ev("const el = one(SEL); return !!el && SKIP.some((s) => { try { return !!el.closest(s); } catch (e) { return false; } });", SEL=sel, SKIP=skip)
        declared = {}
        for want in expect:
            for kind in ("picture", "panel", "frame", "contain", "pinned", "visible"):
                if kind not in want:
                    continue
                selector = want[kind]
                if not self.ev("return !!one(SEL);", SEL=selector):
                    self.add("error", "not-found", "The plan names %s, which is not on the page" % selector, selector)
                    continue
                if kind == "visible":
                    if not self.ev("return shown(one(SEL));", SEL=selector):
                        self.add("error", "expect-visible", "After the scene's steps, %s is not on screen" % selector, selector)
                    continue
                if kind == "pinned":
                    self.plan_pins = True
                    body = want.get("in") or self.ev("const c = one(SEL); for (let e = c.parentElement; e; e = e.parentElement) if (scrollsY(e)) {"
                                                     " e.setAttribute('data-ic-in', '1'); return '[data-ic-in]'; } return null;", SEL=selector)
                    if body:
                        self.pinned(selector, body, selector, selector)
                    continue
                declared[self.ev("const el = one(SEL); el.setAttribute('data-ic-plan', K); return where(el);", SEL=selector, K=kind)] = (kind, want)
        if "max_clicks" in spec:
            self.behaviour("reached in %d clicks" % spec["max_clicks"], self.clicks <= spec["max_clicks"])
            if self.clicks > spec["max_clicks"]:
                self.add("error", "task-clicks", "The scene took %d clicks; the plan allows %d" % (self.clicks, spec["max_clicks"]))
        for item in found["layers"]:
            sel = "[data-ic~='l%d']" % item["i"]
            if not skipped(sel):
                self.panel(sel, item, declared.get(item["where"], (None, None))[1] if declared.get(item["where"], ("",))[0] == "panel" else None)
        for where, (kind, want) in declared.items():
            if kind == "panel" and where not in [item["where"] for item in found["layers"]]:
                self.add("error", "not-found", "The plan's panel is not a layer over or beside the page (fixed, a dialog or an aside at least "
                         "240 px wide and 60% of the screen high)", where)
        for item in found["scrollers"]:
            sel = "[data-ic~='s%d']" % item["i"]
            if skipped(sel):
                continue
            is_declared = declared.get(item["where"], ("",))[0] == "contain"
            if item["y"] and item["more"] and item["barless"] and not item["cut"]:
                self.add("warn", "scroll-cue", "The box scrolls and nothing shows it: no scroll bar, and nothing cut by its bottom edge", item["where"])
            if item["y"] and item["canChain"] and not (item["contain"] and not is_declared):
                self.chain(sel, item, declared=is_declared)
            elif item["y"] and item["contain"]:
                self.behaviour("keeps the wheel: " + item["where"], True)
        seen = set()
        for where, (kind, want) in declared.items():
            if kind == "picture":
                seen.add(where)
                self.picture("[data-ic-plan='picture']" if list(declared.values()).count((kind, want)) == 1 else want["picture"],
                             {"where": where, "box": self.ev("return box(one(SEL));", SEL=want["picture"])}, declared=want)
        for item in found["pictures"]:
            sel = "[data-ic~='p%d']" % item["i"]
            same = self.ev("const el = one(SEL); return !!el && (!!el.closest('[data-ic-plan=picture]') || !!el.querySelector('[data-ic-plan=picture]'));", SEL=sel)
            if item["where"] not in seen and not same and not skipped(sel):
                self.picture(sel, item)
        for item in found["frames"]:
            sel = "[data-ic~='f%d']" % item["i"]
            if not skipped(sel):
                want = declared.get(item["where"])
                self.frame(sel, item, want[1] if want and want[0] == "frame" else None)
        self.cut(found["cut"])
        self.escape(found["layers"])
        self.ev("for (const el of document.querySelectorAll('[data-ic], [data-ic-plan], [data-ic-close], [data-ic-body], [data-ic-in], [data-ic-cut]')) {"
                " for (const a of ['data-ic', 'data-ic-plan', 'data-ic-close', 'data-ic-body', 'data-ic-in', 'data-ic-cut']) el.removeAttribute(a); }")
        return found


def _scale(before, after):
    """How much larger the picture's contents are drawn: the median over the marks, or its scroll size."""
    ratios = sorted(a["w"] / b["w"] for a, b in zip(after["marks"], before["marks"]) if b["w"] > 0 and a["w"] > 0)
    if ratios and len(after["marks"]) == len(before["marks"]):
        return ratios[len(ratios) // 2]
    return after["sw"] / float(before["sw"]) if before["sw"] else 1.0


def _shift(before, after):
    """How far the picture's contents moved, in whole pixels: the median over the marks."""
    if not before["marks"] or len(after["marks"]) != len(before["marks"]):
        return (0, 0)
    xs = sorted(round(a["x"] - b["x"]) for a, b in zip(after["marks"], before["marks"]))
    ys = sorted(round(a["y"] - b["y"]) for a, b in zip(after["marks"], before["marks"]))
    return (xs[len(xs) // 2], ys[len(ys) // 2])


SHELL = r"""
const out = {};
for (const sel of SELECTORS) {
  const el = one(sel);
  if (!el || !shown(el)) { out[sel] = null; continue; }
  const r = el.getBoundingClientRect(), s = css(el);
  out[sel] = { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), bg: s.backgroundColor, font: s.fontFamily, size: s.fontSize,
               held: /fixed|sticky/.test(s.position), content: el.localName === "main" || el.getAttribute("role") === "main" };
}
return out;
"""


# Without a plan: the header and the navigation keep their place, and the content starts at the same height under them.
SHELL_PARTS = ("header, [role=banner]", "nav, [role=navigation]", "main, [role=main]")


class Report:
    def __init__(self, url):
        self.url = url
        self.issues, self.counts, self.by_check = [], {"error": 0, "warn": 0, "info": 0}, {}
        self.not_measured = set()
        self.scenes = []

    def add(self, level, check, msg, where="", **extra):
        self.counts[level] += 1
        self.by_check[check] = self.by_check.get(check, 0) + 1
        self.issues.append(dict({"level": level, "check": check, "msg": msg, "where": where}, **extra))

    def result(self, browser):
        return {"tool": "corthex-uxui interaction-check", "version": VERSION, "url": self.url, "browser": browser,
                "pass": self.counts["error"] == 0, "counts": self.counts, "byCheck": self.by_check, "issues": self.issues,
                "scenes": self.scenes,
                "notMeasured": sorted(self.not_measured) + [
                    "Firefox and Safari, touch and a real trackpad pinch (walk them by hand)",
                    "The keyboard alone: Tab order, focus and shortcuts",
                    "Whether a control's name tells a newcomer what it does (the label test in references/interaction.md)",
                    "What the plan's scenes do not reach"]}


def run(opts, program):
    target = urlsplit(opts.url)
    if target.scheme not in ("http", "https", "file"):
        raise MeasureError("Give an http, https or file address: %s" % opts.url)
    plan = {}
    if opts.plan:
        try:
            with open(opts.plan, encoding="utf-8") as handle:
                plan = json.load(handle)
        except (OSError, ValueError) as e:
            raise MeasureError("Could not read the plan %s (%s)" % (opts.plan, e))
    scenes = list(plan.get("scenes") or [{"name": "page"}])
    known = {scene.get("path", "") for scene in scenes}
    for route in opts.route or []:
        if route not in known:
            scenes.append({"name": route, "path": route})
    hosts = {"localhost", "127.0.0.1", "[::1]"} | {host_rule(host) for host in opts.allow_host or []}
    if target.hostname:
        hosts.add(host_rule(target.hostname))
    for host in sorted(hosts):   # each one goes into the browser's switches, where a comma or a star would allow more
        if not re.fullmatch(r"[A-Za-z0-9._\-]+|\[[0-9A-Fa-f:.]+\]", host):
            raise MeasureError("Give a host by its exact name or address, in ASCII: %s" % host)
    for scene in scenes:
        host = urlsplit(urljoin(opts.url, scene.get("path", ""))).hostname
        if host and host_rule(host) not in hosts:
            raise MeasureError("The scene %s is on another host (%s): allow it with --allow-host" % (scene.get("name"), host))
    report = Report(opts.url)
    shell = plan.get("shell") or list(SHELL_PARTS)
    browser = Browser(program, hosts, opts.chrome_arg or [], opts.timeout)
    try:
        version = browser.call("Browser.getVersion").get("product", "")
        for width in opts.width or plan.get("widths") or [1440]:
            height = opts.height or (900 if width >= 600 else 844)
            browser.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False})
            shells = []
            for spec in scenes:
                scene = Scene(browser, report, spec.get("name") or spec.get("path") or "page", width, opts.settle / 1000.0)
                address = urljoin(opts.url, spec.get("path", ""))
                browser.take("Page.loadEventFired"), browser.take("Runtime.exceptionThrown"), browser.take("Network.responseReceived")
                answer = browser.call("Page.navigate", {"url": address})
                end = time.time() + opts.timeout
                while not browser.take("Page.loadEventFired") and time.time() < end and not answer.get("errorText"):
                    browser.pump(0.1)
                status = next((e["response"]["status"] for e in browser.take("Network.responseReceived") if e.get("type") == "Document"), 0)
                if answer.get("errorText") or status >= 400:
                    scene.add("error", "route-error", "The route did not load: " + (answer.get("errorText") or "HTTP %d" % status), spec.get("path", ""))
                    report.scenes.append(scene.record)
                    continue
                browser.evaluate("document.fonts && document.fonts.ready ? document.fonts.ready.then(() => true) : true")
                scene.wait(max(opts.settle / 1000.0, 0.3))
                try:
                    scene.shell = set(scene.ev("const seen = new Set(); for (const el of document.body.querySelectorAll('*')) {"
                                               " const l = layerOf(el); if (l && shown(l)) seen.add(where(l)); } return [...seen];"))
                    shells.append((scene.name, scene.ev(SHELL, SELECTORS=shell)))
                    for action in spec.get("do", []):
                        scene.step(action)
                    scene.run(spec)
                except MeasureError as e:
                    scene.add("error", "not-found", "The scene stopped: %s" % e)
                thrown = browser.take("Runtime.exceptionThrown")
                if thrown:
                    first = thrown[0].get("exceptionDetails", {})
                    text = (first.get("exception") or {}).get("description") or first.get("text") or ""
                    scene.add("warn", "page-error", "%d uncaught errors while the scene ran, the first: %s" % (len(thrown), text.splitlines()[0][:160] if text else "?"))
                report.scenes.append(scene.record)
            _shell(report, shells, width)
    finally:
        browser.close()
    if opts.baseline:
        _compare(report, opts.baseline)
    return report.result(version)


def _shell(report, shells, width):
    """Every route wears the same shell as it loads: each part there, in the same place and in the same style."""
    if len(shells) < 2:
        return
    first_name, first = shells[0]
    for name, shell in shells[1:]:
        for selector, base in first.items():
            now = shell.get(selector)
            if base is None and now is None:
                continue
            if base is None or now is None:
                what = "is missing" if now is None else "is there, and is missing on " + first_name
            else:
                # The content region changes size with what it holds, so it is compared by where it starts: its top edge,
                # and its left edge too when the plan names it. Every other part keeps its whole box.
                edges = (("y",) if selector == SHELL_PARTS[2] else ("x", "y")) if base.get("content") or now.get("content") else ("x", "y", "w", "h")
                diffs = [k for k in edges if abs(base[k] - now[k]) > 2] + [k for k in ("bg", "font", "size") if base[k] != now[k]]
                if not diffs:
                    continue
                names = {"x": "left edge", "y": "top edge", "w": "width", "h": "height", "bg": "background", "font": "font", "size": "text size"}
                what = "differs from %s in %s" % (first_name, ", ".join("%s (%s, not %s)" % (names[k], now[k], base[k]) for k in diffs))
            report.add("error", "shell-differs", "On %s the shell part %s %s" % (name, selector, what), selector, scene=name, width=width)


def _compare(report, path):
    """What an earlier report could do and this one cannot."""
    try:
        with open(path, encoding="utf-8") as handle:
            old = json.load(handle)
    except (OSError, ValueError) as e:
        raise MeasureError("Could not read the baseline %s (%s)" % (path, e))
    now = {(s["name"], s["width"]): s for s in report.scenes}
    for scene in old.get("scenes", []):
        key = (scene["name"], scene["width"])
        if key not in now:
            report.add("error", "behaviour-lost", "The scene is in the baseline and was not reached this time", scene=scene["name"], width=scene["width"])
            continue
        have = now[key]["behaviours"]
        for name, value in scene.get("behaviours", {}).items():
            if value is True and have.get(name) is not True:
                report.add("error", "behaviour-lost", "Worked in the baseline and %s now: %s" % ("does not" if name in have else "is gone", name),
                           scene=scene["name"], width=scene["width"])
            elif isinstance(value, str) and name.startswith("wheel alone") and have.get(name) not in (None, value):
                report.add("warn", "behaviour-changed", "%s: %s in the baseline, %s now" % (name, value, have.get(name)), scene=scene["name"], width=scene["width"])
        names = {(c["role"], c["name"]) for c in now[key]["controls"]}
        gone = [c["name"] for c in scene.get("controls", []) if (c["role"], c["name"]) not in names]
        if gone:
            report.add("warn", "control-gone", "%d controls of the baseline are not on screen now, such as: %s. Each is a decision to drop it, or a bug" %
                       (len(gone), ", ".join(gone[:6])), scene=scene["name"], width=scene["width"])


def print_text(rep):
    names = {"error": "ERROR", "warn": "warn ", "info": "info "}
    print("interaction-check %s · %s · %s" % (rep["version"], rep["url"], rep["browser"]))
    for issue in rep["issues"]:
        print("  %s %s [%s, %d px]: %s%s" % (names[issue["level"]], issue["check"], issue.get("scene", ""), issue.get("width", 0), issue["msg"],
                                             " · " + issue["where"] if issue["where"] else ""))
    for scene in rep["scenes"]:
        works = sorted(name for name, value in scene["behaviours"].items() if value is True)
        print("  %s at %d px: %d behaviours work, %d controls, %d texts cut with an ellipsis" %
              (scene["name"], scene["width"], len(works), len(scene["controls"]), scene.get("truncated", 0)))
    print("Not measured: " + " / ".join(rep["notMeasured"]))
    print("Result: %s · errors %d · warnings %d · info %d (measured only; if nobody used the screen by hand, say so in the report)" %
          ("pass" if rep["pass"] else "fail", rep["counts"]["error"], rep["counts"]["warn"], rep["counts"]["info"]))


def main(argv=None):
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="Uses a page with the wheel, Ctrl + wheel, a drag and Escape, and measures what it does back.")
    ap.add_argument("url", help="the address to open: a local, development or staging copy, never production")
    ap.add_argument("--plan", help="a JSON file of scenes: the routes, the steps that reach a state and what to expect there")
    ap.add_argument("--route", action="append", help="another route to open and compare the shell on (repeat it)")
    ap.add_argument("--width", action="append", type=int, help="a window width to measure at (repeat it; default 1440)")
    ap.add_argument("--height", type=int, help="the window height (default 900, or 844 under 600 wide)")
    ap.add_argument("--baseline", help="an earlier report saved with --save: what worked there and no longer does is an error")
    ap.add_argument("--save", help="write the report as JSON to this file")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--chrome", help="path to Chrome, Chromium, Edge or chrome-headless-shell (else CHROME_PATH, else PATH)")
    ap.add_argument("--chrome-arg", action="append", help="one more flag for the browser, such as --chrome-arg=--no-sandbox in a container (repeat it)")
    ap.add_argument("--allow-host", action="append", help="one more host the browser may reach, such as a font host (repeat it)")
    ap.add_argument("--settle", type=int, default=250, help="how long to let the page settle after each step, in ms (default 250)")
    ap.add_argument("--timeout", type=float, default=30.0, help="how long to wait for the browser and for a page to load, in seconds (default 30)")
    opts = ap.parse_args(argv)

    program = find_browser(opts.chrome)
    if not program:
        sys.stderr.write("interaction-check needs a Chromium browser: Chrome, Chromium, Edge or chrome-headless-shell. If one is installed, "
                         "put it on PATH, pass its path with --chrome or set CHROME_PATH.\n")
        return 2
    try:
        rep = run(opts, program)
    except MeasureError as e:
        rep = {"tool": "corthex-uxui interaction-check", "version": VERSION, "url": opts.url, "pass": False, "error": str(e)}
    if opts.save and "error" not in rep:
        with open(opts.save, "w", encoding="utf-8") as handle:
            json.dump(rep, handle, ensure_ascii=False, indent=2)
    if opts.json:
        enc = (getattr(sys.stdout, "encoding", "") or "").lower().replace("-", "")
        print(json.dumps(rep, ensure_ascii=enc != "utf8", indent=2))
    elif "error" in rep:
        print("interaction-check %s · %s\nCould not measure: %s" % (VERSION, rep["url"], rep["error"]))
    else:
        print_text(rep)
    return 2 if "error" in rep else 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
