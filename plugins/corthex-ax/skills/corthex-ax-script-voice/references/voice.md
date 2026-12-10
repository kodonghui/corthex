# Voice

## Choosing

- Before generating a voice sample or line, require the user's recorded agreement on the polished lines alongside the final screens or the edited demo picture. Until then estimate the duration or read the lines aloud; do not generate paid scratch narration.
- Offer two or three voices from the service's library with the same 20-second sample from the script. The example engagement used a warm, clear Korean female voice from the library for both the deck narration and the demo voice-overs.
- Record the choice (voice name, model, date) in the working document; never put account keys or tokens there.

## Making

- Make the narration last, from the agreed revision; a changed line or screen needs renewed agreement and new audio for that scene.
- One file per slide for the deck (`audio/s01.mp3` …), one file per cue line for a demo voice-over.
- Generation spends the user's credits: generate each line once; if a line is wrong, change the text and generate that line again, not the whole set.
- Pronunciation: write numbers and English terms the way they should be read when the service reads them wrongly ("열두 장" rather than "12장" if needed), and keep the screen text unchanged.

## Checking

- Lengths against the plan with `audio_durations.py check`.
- Transcribe each file (the same service's speech-to-text is fine) and compare it with the script, ignoring spaces and punctuation and treating number words and digits as equal.
- Listen to the full deck once with the audio, at the presenter's computer's volume.

## Voice-over on a demo video

- Each line starts about 0.2 s after its cue on the original video.
- When a line is longer than the time to the next cue, freeze the video for the difference instead of speeding the speech up. `audio_durations.py plan` puts the freeze at the next cue, or holds the last frame; move it to the screen the line describes (the example engagement held the purchase-order result for 5 s at 39.8 s). The example engagement's demo videos grew from 44.27 s to 50.8 s, 40.3 s to 45.5 s and 44.4 s to 48.3 s this way.
- Keep two versions of each demo video: with voice and without sound. The deck uses the version without sound when the presenter speaks over it.
