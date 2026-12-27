# Sam promo video source

84s, 1080p60, one scene per feature. Everything is drawn from code using the models in `/models`.
App screens, scores, prices and tickers are illustrations, not captures.

- `lines.py` the narration, one line per scene
- `cut.py` cuts the single narration take (`grady.wav`, Higgsfield "Grady" voice, not in this repo) into `vo/` and checks each line with speech recognition. The cut times are for that exact take
- `plan.py` turns the line lengths into `site/timeline.json`, which times both picture and sound
- `film.js` scenes, `kit.js` helpers (text, cursor ring, hand, loaders)
- `mix.py` music, sound effects and final mix, writes `mix.wav` and `site/env.json`
- `render.js` renders frame ranges, for example `node render.js 0-240 240-480`, into `seg/`

Layout to run: put `film.js`, `kit.js` and `index.html` in `site/` with links to `/models` and `/_next`, bundle with
`esbuild film.js --bundle --outfile=film.b.js` (needs `three@0.170`), serve `site/` on port 8124,
run `cut.py`, `plan.py`, `mix.py`, render frames 0 to 5040, then join the chunks and `mix.wav` with ffmpeg.
