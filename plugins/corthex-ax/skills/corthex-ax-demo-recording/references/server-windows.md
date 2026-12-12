# The recording machine: a Windows virtual machine on a server

The example engagement recorded on a Windows 11 virtual machine on the user's own Linux server, set up and driven by a worker over SSH. These steps reproduce it. Addresses, account names and keys are the user's; they go in the host's secret store or the user's own notes, never in this repository, a brief or a report.

## 1. The machine

| Item | First engagement | Why it matters |
| --- | --- | --- |
| Windows | 11 Home 25H2 in a QEMU/KVM container (the `dockurr/windows` image), 6 CPU cores, 16 GB RAM | the app needs Windows 10 19041 or later, x64 or Arm64, 8 GB RAM or more |
| Display | changed from 1280×800 to 1920×1080 with a small PowerShell script (`res.ps1 -W 1920 -H 1080`, run in the interactive session) | the recording size; undo with the old size |
| GPU | virtual GPU only; the recorder used software encoding (x264) | 30 fps held, but heavy work during recording drops frames: the take had 621 of 18,516 frames late (3.3%) |
| Sound | no audio device; recordings are silent | narration is added in the edit (`corthex-ax-script-voice`) |
| Remote screen | Windows Home has no Remote Desktop host, so the screen was reached through the container's web viewer (noVNC) over the user's private network | the user signs in to the app and connectors through this screen |
| Activation | "Activate Windows" watermark bottom right | activation is a purchase: do not activate; mask or crop it |
| Office | none installed | result files are shown in the app's preview or the drive's viewer |

## 2. Software

1. The assistant desktop app, already installed and signed in by the user. Do not sign in or change accounts for the user; a re-login is a stop for the user.
2. Fonts: Pretendard 1.3.9 (9 weights) and Noto Sans KR installed system-wide, so Korean renders the same as on the deck.
3. OBS Studio (33.0.3 then) from the Windows package manager, with a profile and scene collection for the demo: 1920×1080 base and output, 30 fps, x264 `veryfast`, MP4, a full-screen capture (Windows Graphics Capture), output to a dedicated videos folder.
4. Keep every setup script in one folder on the machine and list in a report what each changes and how to undo it (display size, the recorder, the fonts). Do not delete anything to tidy up.

## 3. Driving the recorder from the server

The worker starts and stops OBS from the server over SSH, and nothing may appear on the recorded screen.

- **Interactive session.** Commands that touch the screen must run in the signed-in user's interactive session, not the SSH session: a scheduled task that runs once, as that user, started by a small wrapper.
- **No console window.** Run that task as `conhost.exe --headless powershell.exe …`, so no console flashes on screen. The example engagement checked this on the recording: frame changes during start and status stayed under 1.0% (the cursor and the clock), during stop under 0.05%.
- **Start.** Refuse if OBS is already running; write a take record (`.obs-take.json` in the output folder: the start time and the MP4s already there); start `obs64.exe --profile … --collection … --startrecording --minimize-to-tray`; succeed only when a new MP4 appears in the output folder within 40 s.
- **Stop.** Find OBS's hidden main window (title starting "OBS" and naming the profile) with `EnumWindows`, send `WM_CLOSE`, and wait up to 120 s for OBS to exit; never kill it, since a killed recorder leaves a broken MP4. Then take this take's file, an MP4 not in the take record and not older than the start, and check that it is not empty. A file from an earlier take is never reported as this one. A failed `tasklist` query is an error, never "OBS is not running".
- **Result.** Each call writes a small JSON result (`code`, file, bytes) and exits with its code:

| Code | Meaning |
| --- | --- |
| 0 | done |
| 2 | already recording |
| 3 | did not start: no new MP4 within 40 s |
| 4 | nothing to stop |
| 5 | OBS did not exit within 120 s; left running |
| 6 | this take's file is missing or 0 bytes |
| 7 | OBS's window not found, or more than one |
| 8 | the interactive session did not answer |
| 9 | another error, such as a failed `tasklist` query |
| 10 | OBS was closed, but no open take record from `start` ties a file to this take |
| 11 | more than one new MP4 appeared since `start`, so the take's file cannot be told apart; none is named |

`obs_control.py` implements the start, stop and status logic for a run on the machine itself; the scheduled-task and headless-console wrapper is the part that depends on how the worker reaches the machine.

## 4. The app, before each recording

1. Close stale notifications (the first machine showed an error from an unrelated connector).
2. Upload each demo skill zip in the app's upload menu (on 9/10 the recorder used Plugins → Add → Upload plugin; the voice-demo script used Customize → Skills → Upload a skill; check the current menus) and confirm each is added and on.
3. Settings → Capabilities: code execution and file creation on.
4. Connectors: mail and drive connected to the demo account. In each connector's tool permissions, set Send, Reply, Forward, Delete draft and the two trash tools of mail, and Share and Trash of the drive, to **Blocked** (they were all "Always allow" before). Screenshot before and after. Setting a tool to Blocked is not a test that it is refused: say "blocked in the settings", not "verified".
5. A new conversation; the sidebar's other conversation titles, the profile and the account address kept off screen or masked later.
6. Display scale 120% during the take (Ctrl + =), back afterwards.

## 5. Inputs

- A new private drive folder at the top of the demo account's drive with the inputs only (18 files in the first case), copied server-side and compared by size. A second folder of the same name anywhere in the account made the app stop and ask which one to use: rename or keep apart old copies.
- Mail: the example engagement had no import tool for the account, so with the user's permission the incoming quote was sent once from the user's own mailbox to itself; the voice demo's 25 daily reports likewise. `seed_self_mail.py` builds these messages and sends them only between the addresses the user lists. A mail sent to itself shows the account's own name as the sender: mask it, or say so.
- Never re-record over results: the previous take's result folder and drafts stay, a new take gets a new folder, and drafts with the same subject make the skill ask about duplicates.
