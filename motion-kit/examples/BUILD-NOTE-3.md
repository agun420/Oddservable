# Ep 27 Visual Track — "Why Do Your Ears Pop?" — BUILD NOTE 3 (motion-kit build)

Built Dec 5, 2026. Deliverable: `ears-pop-motionkit.mp4` — **1080×1920, 30 fps, exactly 26.000s, silent (video stream only), 6.3 MB.** This is the Dec 5 format pilot (`ears-pop-format-pilot.mp4`, BUILD-NOTE-2) rebuilt at full length with the audited motion-kit renderer — the first production-config use of the kit. Visual track only; no VO, score, or captions; not published anywhere.

Build directory (config, plate, landmarks, stills): `~/workspace/motion-kit-ep27/` — config `ears27.json`, plate `assets/plates/ear-production.png`, landmarks `assets/landmarks/ear-production.json`, verification stills in `stills27/`.

## Method
- **Plate:** newly generated for this build. The first generation (translucent engraved profile, pilot-style) was rejected: its "tube" ran down the neck and out of frame, unusable as a Eustachian path. The second, more schematic generation was used — a clean gold-line head silhouette with a drawn outer ear, canal band, eardrum oval, middle-ear knob, and one continuous tube curving down-forward to a throat opening at the jaw. Same disposition as the pilot (its plate's anatomy was stylized too, and the kit fixture is a schematic). Source generated at 1152×2048, downscaled to exactly 1080×1920 (same 9:16 aspect, no distortion).
- **Landmarks:** placed from a `--debug` overlay export and visually inspected — canal, drum_top/drum_base (the plate's eardrum oval tips), middle (cavity knob), tube_top/mid1/mid2/bottom all sit on the drawn tube centreline; no correction pass was needed after the first overlay. Two label anchors were corrected after the first render (below).
- **Renderer:** stock motion-kit, unmodified. `python3 -m motion ears27.json` (+ `--preview`).

## Beat map as configured (ears27.json)
| Pilot beat | Kit mapping |
|---|---|
| 0–3.0s question card, push-in 1.00→1.06 behind it, watermark suppressed | `question.end: 3.0`; camera keys 0s/1.00 → 3.0s/1.06 on `center` |
| 3–9s pressure: arcs converge on canal, eardrum bows in, label "pressure pushes" ~5.5s | `arc` at canal, 6 cycles, r=200, azure; `membrane` 3–21s (see deviations); label from 5.5s |
| 9.5–13.8s tube opens: pulse ring at tube top, azure trace draws down the tube, label "tube opens" ~11s | `pulse` at tube_top 9.5–10.6s azure; `trace` on path tube_down 9.9–13.8s azure; label from 11s |
| 15–21s air flows: particles stream up the tube, cavity glow, drum eases flat, label "air flows through" ~17s | `particles` on reversed path tube_up 15–21s (count 9, cycles 3); `flash` + `sparkle` at middle for the cavity glow; label from 17s |
| ~21.5s pop: gold flash + one gold pulse ring, label "pop — balanced" ~22s | `flash` at drum 21.5–21.95s + `pulse` at drum 21.5–22.7s r=120, both default gold; label from 22s |
| 24.3–26.0s frozen hold | `hold_start: 24.3` (frame 729) |

Camera after the card drifts gently with the action (1.12 on tube_top at 9.5s, 1.12 on middle at 15s, 1.10 on drum at 21.5s, settling 1.08 on center at 24.3s). All four labels run to 26.0s with fade 0.02 so they are at full opacity in the hold, as in the pilot.

## Verification performed
- **ffprobe:** h264, 1080×1920, yuv420p, 30/1 fps, 780 frames, duration 26.000s, single video stream (no audio). ✓
- **Hold parity (framemd5):** frames 729–779 (51 frames) carry exactly **1 unique hash** — the hold is pixel-identical in the encoded file, better than the pilot's ~1.6/255 encode noise on its frozen grain. All 729 animated frames are unique; frame 728 ≠ 729 (real motion right up to the freeze). ✓
- **tests/check.py** is hard-coded to the fixture (`ears.json` / `renders/ears.mp4`) and takes no config argument, so its checks were replicated against this config/output: spec probe + framemd5 hold parity above, plus the still inspection below.
- **Stills inspected** (from the final encoded mp4; label-fix checks from raw `--frame` exports):
  - **0s** — card at full brightness, gold "?" over cream question, no watermark. ✓
  - **6s** — azure arc pulsing at the canal, membrane bow growing toward the middle ear, "pressure pushes" fully legible (after fix). ✓
  - **12s** — azure trace mid-draw on the tube centreline with travelling glow head, membrane near peak bow, "tube opens" up. ✓
  - **18s** — full trace persists, cavity glow lit at the middle-ear knob, particles riding the path upward, "air flows through" up. ✓
  - **21.6s** — gold flash + young gold pulse ring at the drum, membrane already flat. ✓
  - **25s (hold)** — settled state, all four labels readable and separated (after fix), trace persists, watermark present. ✓
- **First-render defects found and fixed:** "pressure pushes" was clipped by the left frame edge under the camera crop (anchor moved 270→330) and it collided with "pop — balanced" on the same row in the hold (pop anchor moved to its own row, 690,690→700,590). Re-rendered and re-verified; framemd5 hold parity re-confirmed on the final file.

## Timings (this machine)
| Render | Wall time | Per frame |
|---|---|---|
| Full 1080×1920, 780 frames | **36.4s** | **~47 ms/frame** |
| Preview 540×960, 780 frames | 9.8s | ~13 ms/frame |
| Pilot renderer (BUILD-NOTE-2, for comparison) | 17.9 min | ~1,378 ms/frame |

The kit renders the full 26s track about **29× faster** than the pilot's hand-rolled renderer.

## Deviations from the pilot
1. **New schematic plate** (above) instead of the pilot's translucent engraved profile; anatomy is diagrammatic — canal as a band, eardrum as an oval, cavity as a knob. The mechanism reads the same.
2. **Card exit is a hard cut at 3.0s** (kit behaviour); the pilot faded the card out over 3.0–3.5s. While up, the card is pixel-static at full brightness in both.
3. **Card furniture:** the kit card is "?" + question text only — no thin gold rule under the question, and the "?" is smaller than the pilot's motif.
4. **Watermark** is the kit's gold "@oddservable" text at lower right, not the pilot's gold "?" corner motif. Suppression during the card works identically.
5. **Membrane motion** is one sine-envelope bow (3–21s): builds through the pressure beat, peaks ~12s, eases back through the airflow beat, flat exactly at the pop. The pilot's dashed rest-position ghost and the pop's decaying overshoot flick have no kit primitive — omitted rather than hacked in.
6. **Pressure arcs** expand in place from the canal point with alpha fading as the radius grows (a repeating pulse at the ear), where the pilot's arcs converged inward from outside the ear.
7. **Labels are kit cream (#f7f0df) with no leader lines**; the pilot's were gold with leader lines. Wording and timings match the pilot.
8. **Airflow particles** are 7px glow dots riding the completed trace — in stills they read as glints on the azure line rather than a distinct particle stream; the flow direction (throat → middle ear) is correct in motion.
9. **No vignette or film grain** (the kit has neither) — which is also why this build's encoded hold is pixel-perfect where the pilot's carried grain noise.
10. **Camera** moves are linear interpolations between keys (kit); the pilot eased its moves. The push-in behind the card (1.00→1.06) is preserved.
