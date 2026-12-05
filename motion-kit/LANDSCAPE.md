# Motion-kit landscape extension — ALMOST DEAD

Audited and adopted **Dec 5, 2026**. This extension grows the vertical
motion-kit into the landscape motion-comic format without touching the
vertical workflow: the canvas comes from the config, plates stack in
layers with parallax, a gesture primitive carries one physical action
per beat, and an evidence timeline builds on screen.

## What was added

- `motion/canvas.py` — canvas size and fps from the config (defaults to
  the original 1080×1920 @ 30 for pre-canvas configs).
- `motion/story.py` — layered scenes: parallax layer stack, exposure
  windows, freeze beats (selective stillness), timeline beats.
- `motion/gesture.py` — the gesture primitive: enter in motion, ease to
  rest, hover, and a pull-away (translate + rotate) whose start lands on
  an exact config timecode.
- `motion/timeline.py` — evidence timeline: line draws, date markers pop
  in, a figure counts up or highlights, finished graphic holds.
- `tests/story_check.py` — fixture checks for the landscape path.
- `almost-dead.json` — the 30-second landscape validation fixture.

## Audit results (independent runs, Dec 5, 2026)

- **Regression — strongest form:** ears.json rendered with the extended
  code matches the pre-change baseline **360/360 framemd5**, and the
  extended code's fresh ears.mp4 is **byte-identical** to the original
  code's render. Existing vertical configs produce the same file, not
  merely a comparable one.
- **Landscape fixture:** 1280×720, 900 frames, exactly 30.000 s.
  Pull-away onset **frame-exact** at its 7.0 s cue (frame 210; measured
  onset error 0 frames). Reaction hold (frames 720–899) is a single
  framemd5 hash — pixel-identical hold parity.
- **Speed:** 48 ms/frame end-to-end on the audit VM (900 frames in
  43.3 s); no speed regression on the vertical path.
- **Safety:** source read before execution; no network, no credentials;
  subprocess limited to ffmpeg/ffprobe, as in the original kit.

## One honest caveat

Gemini built this extension **without PILOT-SPEC.md** — it never saw the
pilot brief. The fixture's shot boundaries and timings are therefore
Gemini's assumptions, not the spec's. What is adopted as the standard is
the **primitives** (layers/parallax, gesture, timeline, freeze, canvas) —
each config built on them still gets its own timing check against its
brief, the way the pull-away cue was verified here.
