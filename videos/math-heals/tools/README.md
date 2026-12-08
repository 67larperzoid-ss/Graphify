# Rebuilding "Math That Heals You Up"

1. `python3 tools/gen_project.py tools .` from this folder (needs `assets/` panels, music and sfx).
   It writes `index.html`, `compositions/*.html`, the per-scene pages `_scene_*.html` and the
   pre-mixed soundtrack `assets/mix.wav`. Voice clips in `assets/vo/` named `<start-seconds>_<name>.wav`
   are mixed in automatically and the music ducks.
2. Render each scene (the full 390 s root stalls frame capture here, scenes render fine):
   `hyperframes render -c _scene_<id>.html --workers 4 --output renders/scenes/<id>.mp4`
   for intro, part1, part2, part3, outro.
3. `./assemble.sh` joins the scenes and lays `assets/mix.wav` under them.
