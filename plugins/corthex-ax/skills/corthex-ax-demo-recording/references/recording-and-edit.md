# Recording, editing and frame QA

## Taking the recording

- One take for all demo scenes when it works: the example engagement recorded the three demo slides in one 10 min 17 s take, and all three succeeded the first time, so that take was used. Re-recording would have met the previous take's folder and drafts and made the skills ask about duplicates.
- Type the exact lines from the filming script. When the app asks a question the script did not expect (the first take asked which of two same-named folders to use and how to read "margin 20%"), answer it on camera and keep it in the video: it shows the skill not guessing.
- Note every difference from the script in the report: the questions asked, the sender shown as the account's own name, an extra line another installed plugin added.
- After the take, download the app's real result files from the drive and open them on the build machine: amounts, dates, blanks and validation results against the expected results. These files, not the video, are the evidence that the demo worked.

## Editing

| Allowed | Not allowed |
| --- | --- |
| cutting dead time; waits at 2–3×, or 3× plus a jump cut when even 3× is too long (the first take waited about 140 s for the first result) | making or changing a result in the edit |
| holding a result screen so it can be read (about 3 s for the main numbers) | speeding up typing, questions or results |
| opaque or blurred masks over model names, the activation watermark, the account name, a viewer's account photo | masks over results, numbers or the app's warnings |
| cropping the taskbar and 48 px at each side, scaled back to 1920×1080 | stitching different takes into one scene |
| added short cuts of the real result files opened in the drive's viewer | screens re-created outside the app |

Keep the segment table (`edit-segments.json`: source in and out, speed) and the edit script with the videos, and every earlier version in its own folder (v1, v2, v3).

Target per demo video: H.264 High, yuv420p, 1920×1080, 30 fps constant, no audio track, `faststart`, 30 to 45 s, 15 MB or less. The example engagement's finals were 44.27 s, 40.30 s and 44.40 s (3,869 frames together), each under 1.5 MB.

## Frame QA

`video_qa.py` runs the mechanical part; a reviewer who did not edit the videos does the rest.

1. Format: codec, profile (`--profile High`), pixel format, size, frame rate (the average must equal the nominal rate; this does not measure each frame's timing, so a clip with uneven frames and the right average passes), audio track, length, file size, and `faststart` (`--faststart`: the moov box before the media data; a cut-off or oversized box is a finding). FFmpeg opens local files only (`-protocol_whitelist file`).
2. Decode every frame with errors fatal (`-xerror -err_detect explode`): 0 errors.
3. Black stretches (`blackdetect`): none; a detector that fails is a failure, never an empty pass. Still stretches (`freezedetect`, 2 s or more): only where the script holds a result or waits for input.
4. Contact sheets every 0.5 s and around every cut; look at every tile, and at full size where text is small.
5. Masks: for each masked region and time range, every frame's lowest luminance and the number of dark pixels inside it. On a light app background, a mask holds when no frame has more than a couple of pixels darker than 100. A mask outside the frame or the video's length, a read that fails or takes longer than 600 s (FFmpeg is then stopped), more than one frame fewer than the range's length times the frame rate, or a partial frame fail the check. This is how the second round found a model name's first two letters showing in four added cuts (171 frames, 5.7 s) where the app's zoom differed: the mask had been placed for the main take's zoom.
6. Content: the scene order, the lines typed and the results shown match the filming script and the cue table; no cut makes a result look produced faster than the app produced it without saying so in the notes.

The example engagement's rounds: v1 failed on a full model name visible for a few frames at a screen change and a legal-notice name; v2 fixed those and added the real result files, but failed on the partial model name above and faint watermark strokes in the spreadsheet viewer; v3 covered those regions with opaque fills on the exact frames and passed. Each round kept its own folder and hashes.

## What stays private

The raw recording shows the account, other conversations and sign-in screens: keep it on the server with owner-only permissions and never share it. Only the final videos and the cue table go to the deck.
