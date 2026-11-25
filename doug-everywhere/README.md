# Doug Everywhere

AI-face YouTube channel: one made-up character, Doug, lives every life. Comments pick the next one.

- `doug-everywhere-ep1.mp4`: Episode 1, "I Gave One Face 15 Lives" (1:54, 1080p)
- `channel-plan.html`: channel concept, trends, script, 12-week plan
- `generator/`: Python scripts that draw, animate and voice the episode

## Rebuild the episode

Needs Python 3, ffmpeg, `pip install pillow numpy soundfile kokoro-onnx`.

1. Put `LuckiestGuy.ttf` and `Bricolage.ttf` (Google Fonts) in `doug-everywhere/fonts/`.
2. Put `kokoro.onnx` and `voices.bin` (kokoro-onnx release files) in `doug-everywhere/voice/`.
3. From `generator/`:
   - make voice lines: `vo/<key>.wav` for each line in `scenes.py` (voice `am_michael`, speed 0.9)
   - `python3 render.py` renders each scene to `seg/`
   - `python3 audio.py` builds `soundtrack.wav`
   - join `seg/*.mp4` with ffmpeg concat and mux the soundtrack

Edit `scenes.py` to change lines, `doug.py` for costumes, `render.py` for scenes.
