# Rebuilding "Math That Heals You Up"

1. `python3 tools/gen_project.py tools .` from this folder (needs `assets/` panels, music and sfx).
   It writes `index.html`, `compositions/*.html`, the per-scene pages `_scene_*.html` and the
   pre-mixed soundtrack `assets/mix.wav`. Voice clips in `assets/vo/` named `<start-seconds>_<name>.wav`
   are mixed in automatically and the music ducks.
2. Render each scene (the full 390 s root stalls frame capture here, scenes render fine):
   `hyperframes render -c _scene_<id>.html --workers 4 --output renders/scenes/<id>.mp4`
   for intro, part1, part2, part3, outro.
3. `./assemble.sh` joins the scenes and lays `assets/mix.wav` under them.

## Voices (revised script)
- Each member's recording from the shared Drive folder goes in `tools/vo_raw/<name>.m4a`
  (matt, louise, seb, uno, vosh). Recordings are not committed.
- `vo_cuts.py` lists where every scripted line sits in each recording.
- `python3 tools/vo_build.py tools .` cleans each line (high-pass, light denoise, level match),
  shortens long pauses inside a line to 0.3 s, keeps every voice at its natural pace (no speed-up)
  and re-times every panel to fit its voice plus breathing room so the film runs as long as the voices need (about 7:05, the group chose this over speeding voices up)
  (script editor's notes 2 and 4). It writes `assets/vo/`, `retime.json` and `vo_times.json`.
- `gen_project.py` then moves panels, on-screen text, captions, music and SFX to the new times.
