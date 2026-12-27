# Sam promo video source

48s, 1080p60. Everything is drawn from code using the models in `/models`.

- `film.js` scenes and timing, `kit.js` helpers (text, cursor ring, hand, loaders)
- `vo.py` narration (Kokoro, offline; needs `kokoro-v1.0.onnx` saved as `kokoro.onnx` and `voices-v1.0.bin` as `voices.bin` from the kokoro-onnx GitHub releases)
- `mix.py` music, sound effects and final mix, writes `mix.wav` and `site/env.json`
- `render.js` renders frame ranges, for example `node render.js 0-240 240-480`, into `seg/`

Layout to run: put `film.js`, `kit.js` and `index.html` in `site/` with links to `/models` and `/_next`, bundle with
`esbuild film.js --bundle --outfile=film.b.js` (needs `three@0.170`), serve `site/` on port 8124,
render frames 0 to 2880, then join the chunks and `mix.wav` with ffmpeg.
