#!/usr/bin/env bash
# Every 5 minutes: post the scheduled reels that are due.
#   queue/<YYYY-MM-DDTHHMM, UTC>/reel.mp4 + caption.txt (+ cover.jpg)   e.g. queue/2026-11-05T1800/
# Only a reel the film critic approved (approved.json, src/critic.py) is posted. A posted one gets posted.json; one that fails before the publish step is tried
# again on the next runs, 6 times in all (tries.txt); after that, or once it may be out (publishing), it gets failed.txt and is left (delete it to retry).
set -euo pipefail
cd "$(dirname "$0")"; set -a; . ./config.env; set +a
mkdir -p logs queue
exec 9>queue/.lock; flock -n 9 || exit 0             # (the last run is still posting)
now=$(date -u +%Y-%m-%dT%H%M); shopt -s nullglob
for d in queue/*/; do
  d=${d%/}; t=$(basename "$d")
  [[ "$t" > "$now" || -f "$d/posted.json" || -f "$d/failed.txt" || ! -f "$d/approved.json" ]] && continue
  echo "=== queue $t  $(date -u '+%F %T UTC')" >> logs/queue.log
  python3 src/post_instagram.py "$d" >> logs/queue.log 2>&1 || {
    date -u >> "$d/tries.txt"
    if [ -f "$d/publishing" ] || [ "$(wc -l < "$d/tries.txt")" -ge 6 ]; then date -u > "$d/failed.txt"; echo "FAILED $t" >> logs/queue.log; else echo "will try $t again" >> logs/queue.log; fi; }
  [ -f "$d/posted.json" ] && python3 src/post_elsewhere.py "$d" >> logs/elsewhere.log 2>&1 || true   # (the same reel on the other platforms that have keys: docs/ROADMAP.md A11; its failure never touches the queue)
done
python3 src/post_elsewhere.py --daily >> logs/elsewhere.log 2>&1 || true   # (the day's text post with a link, once a day; silent while no platform has keys)
