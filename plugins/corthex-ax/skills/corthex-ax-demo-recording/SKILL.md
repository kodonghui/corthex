---
name: corthex-ax-demo-recording
description: Stage 8 of a CORTHEX AX engagement. Use when recording demo videos of the real assistant app running the demo skills on virtual data - setting up a separate Windows machine with the app, screen recorder and fonts, seeding demo mail between the user's own accounts, starting and stopping the recording from a script, editing only by cutting waits, masking account names and model names, and checking every frame before the videos go into the deck - and when preparing the voice demo the user films themselves.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.1"
---

# AX demo recording

Stage 8 of `corthex-ax`. The demo slides show the real app doing the work on virtual data, recorded on a separate machine so that nothing of the user's own desktop, accounts or other conversations appears. `corthex-video` covers video work in general; this skill adds the recording machine, the safety settings, the edit rules and the frame QA for app demos.

## Steps

1. **Set up the recording machine** once ([references/server-windows.md](references/server-windows.md)): a Windows virtual machine with the assistant app, the screen recorder at 1920×1080 30 fps, Korean fonts, and remote access. Record what you changed and how to undo it.
2. **Prepare the app** for the demo account: the demo skills uploaded, code execution on, the mail and drive connectors connected, and their send, reply, forward, delete, share and trash tools set to Blocked. Take screenshots of the settings before and after.
3. **Seed the inputs.** Demo files go to a new private drive folder (inputs only, never the expected results). Demo mail goes only between the user's own accounts, with [scripts/seed_self_mail.py](scripts/seed_self_mail.py), which refuses any address outside the list the user gives, builds the whole outbox or none of it, sends only an outbox whose manifest and hashes still match, and fails when the server refuses a recipient.
4. **Rehearse and record** from the filming script ([assets/demo-script.md](assets/demo-script.md)): the exact lines to type, what must be on screen, and the expected numbers. [scripts/obs_control.py](scripts/obs_control.py) starts and stops the recorder without leaving a console window on screen. One take that succeeds end to end is better than stitched takes.
5. **Edit only by cutting.** Typing, questions and results at 1×; waits at 2 to 3× or cut with a jump; masks over model names, the Windows activation mark and any account name; no result made in the edit ([references/recording-and-edit.md](references/recording-and-edit.md)).
6. **Check every frame** with [scripts/video_qa.py](scripts/video_qa.py) (format, profile, constant frame rate, faststart, length, size, decoding, black and frozen stretches, contact sheets, masks; local files only, and a check that cannot run is a failure, not a pass), then an independent reviewer looks at the sheets and the app's real result files. The example engagement took three rounds (v1, v2, v3) before the videos passed.
7. **Fill the cue table** with the real seconds of each step in the edited video and hand it with the videos to `corthex-ax-deck`. For a voice-over, hand the locked picture, its cue table and lines to `corthex-ax-script-voice` for the user's recorded picture-and-line agreement before any narration audio. Recheck the composed voice version before the final video gate.
8. **The voice demo** the user films on their own computer is prepared the same way, with a filming script and a rehearsal checklist ([references/voice-demo.md](references/voice-demo.md)).
9. Gate: the user accepts the QA'd videos.

```bash
python3 '<skill>/scripts/seed_self_mail.py' build mails.json --allow allow.txt --out outbox/
python3 '<skill>/scripts/seed_self_mail.py' send outbox/ --allow allow.txt --smtp-host smtp.example.org --user-env DEMO_MAIL_USER --password-env DEMO_MAIL_PASSWORD --send
python3 '<skill>/scripts/obs_control.py' start --obs 'C:\Program Files\obs-studio\bin\64bit\obs64.exe' --profile Demo --collection Demo --output-dir '%USERPROFILE%\Videos\demo'
python3 '<skill>/scripts/video_qa.py' final/ --ffmpeg /usr/bin/ffmpeg --ffprobe /usr/bin/ffprobe --max-mb 15 --min-seconds 30 --max-seconds 45 --profile High --faststart --sheets qa/
```

## Example

[examples/voice-demo-script.md](examples/voice-demo-script.md): the example engagement's filming script for the voice demo (daily reports to a weekly report, regrouped by customer, a draft to an executive), anonymized.

## Hand-off

- From stage 6: the skill zips, the demo inputs, the exact chat lines and the expected results.
- To stage 7: the final videos (no sound, plus a voice version from `corthex-ax-script-voice` when wanted and only after its line gate), the cue table with real seconds, and the QA report. The raw recording stays private: it shows accounts and other conversations.
