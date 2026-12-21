#!/usr/bin/env bash
# The reels' whole workflow (the owner, 2026-12-06: "this is the whole workflow of reels now. delete anything that may impact this"):
#   09:00  yesterday's stock, its story through scenes (formula story-morning): the predicted-best opening on the main channel, four others as Trial Reels
#   16:00  how the market really works (formula market-machinery: a complex structure made easy): the same, one main and four Trial Reels
#   23:30  today's traders: everyone's trades, the best, the worst (formula trades-daily, made from 19:30): main channel only, no Trial Reels
# All three are made by the lab (src/studio/lab.py day); a slot whose tries all fail stays empty (no old-style fallback).
# 24 hours after a batch, `lab.py compare` reads whether a Trial Reel beat the main post and writes why into state/hook_lessons.md.
# The old formats (make_spec.py, the explainer, the studio, town and story reels) are no longer run from here.
set -euo pipefail
cd "$(dirname "$0")"; set -a; . ./config.env; set +a
export PATH="$HOME/.local/bin:$PATH"                 # (Claude Code, the writer, on the owner's plan)
export EXPLAINER_TTS=kokoro                          # (2026-12-21: Chatterbox timed out 45 times of 45 here, 30 minutes each: 3.8 GB is too small for it. Every posted reel was Kokoro anyway)
mkdir -p logs queue queue-originals
exec 8>queue/.auto.lock; flock 8                     # (one reel at a time)
[ -n "$(find state/reel_ledger.json -mmin -1440 2>/dev/null)" ] || python3 src/learn.py >> logs/learn.log 2>&1 || true   # (once a day: Instagram's numbers per reel; never stops a reel)
[ -n "$(find state/demand.json -mmin -8640 2>/dev/null)" ] || python3 src/studio/demand.py >> logs/demand.log 2>&1 || true   # (once a week: the most watched market Shorts, the brief's proven topics)
find work -mindepth 2 -type f -mtime +2 \( -name "*.png" -o -name "*.jpg" -o -name "*.wav" -o -name "*.mp4" -o -name "*.mp3" -o -name "*.webm" \) -delete 2>/dev/null || true   # (2026-12-11: the disk filled up; a posted reel's frames and sounds are not needed after two days)
python3 src/studio/lab.py day "$(date -u +%F)" >> logs/lab.log 2>&1
