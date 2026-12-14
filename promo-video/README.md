# LibreFluent Commercial — Apple Keynote Motion Graphics (Remotion)

30-second Full HD (1920×1080 @ 30fps) Apple Keynote-style motion graphics promo video for **LibreFluent**, built with [Remotion](https://www.remotion.dev/) + React + TypeScript, complete with a frame-synced royalty-free procedural soundtrack (`generate_audio.py`).

## Storyboard (30s / 900 Frames)
1. **0:00 – 0:04.5** — Kinetic Typography Hook (*"Why stay on Windows? Only for Office. Not anymore."*)
2. **0:04.5 – 0:09.0** — Studio Light Hero Reveal (*LibreFluent.* + 4 specular Fluent App Tiles)
3. **0:09.0 – 0:15.5** — Live UI Morph (*Stock Toolbar → Fluent Ribbon + Calc `Formulas` Tab + `Alt+=` AutoSum*)
4. **0:15.5 – 0:20.5** — 1:1 Metric Font Lock & 35+ MS Office Shortcuts
5. **0:20.5 – 0:26.0** — Apple Event Bento Grid (`+0.4 MB` RAM, `-4.3%` speed, `35+` shortcuts, Power Tools, Control Center, `100%` Open Source)
6. **0:26.0 – 0:30.0** — Iconic Obsidian Closing Slate & GitHub CTA

## Preview & Re-Render Locally

```bash
cd promo-video
npm install
python3 generate_audio.py
npm run studio   # Open interactive Remotion Studio in browser
npm run render   # Render out/librefluent-promo-1080p.mp4
```
