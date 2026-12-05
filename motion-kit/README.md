# Mechanism in Motion

One JSON file controls one silent episode. JSON keeps the parser in the Python standard library and makes episode timing easy to diff. The example is a 12-second engineering fixture based on the supplied description. Its schematic plate, beat times, labels and coordinates are stand-ins pending access to the originals.

## Run
From this folder, with Python 3.10+, Pillow, NumPy and ffmpeg/libx264 on PATH:

    python -m motion ears.json --debug landmarks.png
    python -m motion ears.json --preview
    python -m motion ears.json
    python -m motion ears.json --frame 264
    python tests/check.py

Alternatively install with pip install . and use odd-motion in place of python -m motion. Preview uses 540×960 at the same 30 fps and timings. The final MP4 uses H.264/yuv420p, CRF 22, 1080×1920, video only. ffprobe is needed only for the checks.

## Render flow and modules
1. plate.py reads the locked source plate and named landmark JSON. Coordinates use the original plate's top-left origin. Generate a debug PNG, inspect the crosses, edit the JSON and regenerate until approved.
2. trace.py samples endpoint-padded Catmull–Rom segments once and builds a normalized cumulative-distance table. Each frame reveals the prefix ending at an interpolated arc-length location. The head vanishes on completion and the completed trace remains.
3. effects.py draws local pulse rings, pressure arcs and bowed membranes. Particle positions follow the path; cached additive glow tiles also power flashes and sparkles. NumPy saturating composition touches just the visible sprite rectangle.
4. scene.py applies beats in listed back-to-front order, then camera.py applies the bounded crop. Anatomical labels follow the moving plate. labels.py draws the fixed screen-space question or watermark after the camera.
5. encode.py streams RGB to ffmpeg, encodes one independent hold picture and repeats its H.264 access unit. This costs more hold bytes than skip frames, but prevents tiny changes in decoded pixel values during the hold. A same-filesystem temporary directory keeps failures from replacing the last good output.

## Episode JSON
Paths to files are relative to the config directory. duration and hold_start are seconds rounded to the nearest video frame. The final state is sampled at hold_start. Schedule the payoff before it. Beat intervals are [start,end), sampled at frame/30. All traces remain visible after end. Camera entries interpolate linearly by time and reference a named focus point; scale must be at least 1. Camera positions clamp at the image boundary. question.text supports explicit line breaks; question.end switches to the corner watermark. Use a licensed TrueType font.

| Beat type | Fields beyond start, end, type |
|---|---|
| trace | path (named ordered landmark list), optional color |
| particles | path, count, cycles, color |
| arc / pulse | at (landmark), radius in plate pixels, cycles, color |
| membrane | ends (two named fixed points), amplitude in plate pixels, color |
| flash / sparkle | at, color |
| label | at, text, fade (fraction of beat per edge, 0–0.5) |

Optional effect fields have defaults in scene.py. Beat colors accept Pillow RGB color strings. The membrane bows perpendicular to its endpoints; reversing endpoints reverses the bow. The order of the path points sets airflow direction. Set question-card and label breaks by checking the half-size output on a phone.

## Performance and pilot acceptance
The user reports ~28 minutes of total build time and 11–18 minutes rendering per pilot, about 1.4 s/frame. Without the old implementation a specific hot function cannot be attributed. Candidate costs to profile are whole-frame blur, per-pixel Python loops, repeated spline evaluation and resampling. The new engine caches typography, curve geometry, luminous kernels and finished strokes. Pillow's native draw/resize operations handle the moving plate. Outputs stream to ffmpeg; no intermediate PNG sequence or full-frame float stack. Geometry and tile caches are per process.

To compare, run the old and new full render on the same machine with the same plate, duration, font, frame schedule, encoder settings and worker count. Run each three times and report median elapsed wall time; use python -m cProfile -s cumulative -m motion ears.json to split frame generation, resize and pipe stalls. Record human landmark/scene preparation separately, from receiving approved inputs to final config approval. Add preparation, preview, corrections and final render to obtain total rebuild time. Port only through config, and document any primitive that cannot represent the original.

Export original *pre-encode* RGB PNGs as frame-00000.png etc. Check card-on/off, membrane peak, mid-trace, trace completion, particle phase, payoff and first/last hold. Run python tests/check.py PATH_TO_REFERENCE_STILLS with the production ears.json and matching renders. It requires element-wise RGB equality, rather than a perceptual threshold. Separately run decoded frame hashes on both MP4s using identical ffmpeg versions when encoded parity is required. Different encoder settings can affect decoded pixels even when raw RGB matches. Verify legibility muted at phone size.

## Measured fixture result
One 360-frame run including encoding and remux: preview 2.41 s; full 8.99 s (25 ms/output frame). Fresh full scene construction was 0.103 s. Both MP4s have 60 pixel-identical decoded hold frames. Preview was 3.7× faster than full. At the reported 1.4 s/frame, this lighter fixture suggests substantial headroom, but the original production plate, scene complexity, hardware and original timings are absent. A provisional 2× full-render improvement is a target for the matched comparison. Human rebuild time and exact pilot fidelity remain unmeasured.
