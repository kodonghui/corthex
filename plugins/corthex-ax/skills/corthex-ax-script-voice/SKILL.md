---
name: corthex-ax-script-voice
description: Part of stages 7 and 8 of a CORTHEX AX engagement. Use when polishing the spoken lines of a client presentation into a script the presenter can read aloud, timing it per slide, making narration audio for the deck or voice-overs for demo videos with a text-to-speech service, and fitting each voice-over line to the video's cue points.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.1.0"
---

# AX script and voice

Used by `corthex-ax-deck` (stage 7) once the screens are final, and by `corthex-ax-demo-recording` (stage 8) for the demo voice-overs. Narration is made last: every change to a slide or a recording after it means making the audio again.

## Steps

1. **Polish the script** from the deck's speaker notes ([references/script-polish.md](references/script-polish.md)): the presenter's own sentences, one idea per sentence, numbers as they are spoken, the field's terms with a plain line the first time.
2. **Time it.** [scripts/split_script.py](scripts/split_script.py) splits the notes per slide, counts syllables and estimates the time at about 300 Korean syllables a minute against each slide's planned time, into a new folder. Its `timing.csv` marks each slide spoken, silent or missing; fill in missing lines and fix the slides that run over before making audio.
3. **Choose the voice with the user.** Offer two or three voices with the same sample paragraph; the user picks ([references/voice.md](references/voice.md)). Use one voice for the deck and the demo voice-overs.
4. **Make the audio** per slide or per cue line with the text-to-speech service the user has connected. It spends the user's credits: one generation per line, no repeats to retry.
5. **Check the audio.** [scripts/audio_durations.py](scripts/audio_durations.py) reads each file's length and reconciles the files with `timing.csv` both ways (a missing, duplicate or unmatched file fails, and so does any slide still marked missing) and with each planned time; transcribe the audio and compare it with the script, ignoring spaces and punctuation (the example engagement's three voice-over videos all matched).
6. **Fit voice-overs to demo videos.** `audio_durations.py plan` places each line at its cue and says where the video must freeze so a line ends before the next begins.
7. Gate: the user listens to the audio in the deck or the video and accepts it.

```bash
python3 '<skill>/scripts/split_script.py' deck/index.html --out script/ --rate 300
python3 '<skill>/scripts/audio_durations.py' check deck/audio/ --plan script/timing.csv
python3 '<skill>/scripts/audio_durations.py' plan cues.csv --video-length 44.27
```

## Example

[examples/voiceover-demo.md](examples/voiceover-demo.md): the example engagement's voice-over for the quote-to-order demo video, with cue times, line times and the freezes.

## Hand-off

- To `corthex-ax-deck`: one audio file per slide (`audio/sNN.mp3`) and the timing table.
- To `corthex-ax-demo-recording`: the voice-over lines, their files and the freeze plan for each demo video.
