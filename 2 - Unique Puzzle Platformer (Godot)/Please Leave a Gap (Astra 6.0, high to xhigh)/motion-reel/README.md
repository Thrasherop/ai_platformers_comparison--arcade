# NERD THINGZ — Ideas into worlds

A 15-second personal motion reel inspired by the workspace's Godot game development and spatial-puzzle project. The title uses the workspace folder name, not an assumed personal name. Other personal interests were not supplied.

Open **Watch.html** for playback, or play **Nerd-Thingz-15s.mp4** directly. The master is 1920 × 1080, 60 fps, H.264 with stereo AAC audio. The synthesised electronic soundtrack is original, composed at 144 BPM with six-beat visual chapters.

## Sequence

| Time | Visual |
|---|---|
| 0–2.5 s | Kinetic identity and rotating mint sculpture |
| 2.5–5 s | Exploding cube assembly / MAKE IT REAL |
| 5–7.5 s | Procedural platform world / PLAY |
| 7.5–10 s | Twisting acid-yellow sculpture / WHAT IF? |
| 10–12.5 s | Expanding grid and typographic crescendo |
| 12.5–15 s | Resolved identity / CURIOSITY, IN MOTION |

## Editable source

`render.cjs` contains every drawing, mesh, animation, camera transform, type treatment, transition, and audio synthesis function. No downloaded artwork, stock video, or third-party music is used. Fonts are local Arial and Consolas. The video is a custom procedural render; it is not a Blender render.

Run `node motion-reel/render.cjs` from the project root to regenerate the MP4, WAV, poster, and storyboard. The script uses the installed @napi-rs/canvas package and FFmpeg. Set `CANVAS_PATH` if that package is installed somewhere Node can't find it. The font paths are Windows ones; update them on another system. Use `--stills` to regenerate only the score and design proof images.

`storyboard.jpg` is a 12-frame visual contact sheet. `poster.png` is a full-resolution still. `original-score.wav` preserves the uncompressed stereo score.
