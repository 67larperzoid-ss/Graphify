#!/bin/bash
cd /home/user/Graphify/videos/math-heals
K=/tmp/claude-0/-home-user-Graphify/1e002a25-4028-58a6-8e9c-520e3a136fe9/scratchpad/kids
mkdir -p renders/scenes
for sc in intro part1 part2 part3 outro; do
  [ -s renders/scenes/$sc.mp4 ] && continue
  pkill -f chrome-linux64
  echo "== $sc $(date +%T)"
  node /home/user/Graphify/.claude/skills/hyperframes/scripts/plugin-cli.mjs render -c _scene_$sc.html --workers 4 --output renders/scenes/$sc.mp4 > $K/rs_$sc.log 2>&1 || { echo "FAIL $sc"; exit 1; }
  echo "ok $sc $(date +%T)"
done
echo DONE
