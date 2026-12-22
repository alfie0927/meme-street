#!/bin/bash
# The server side of ./deploy.sh: swap in the new code files. deploy.sh runs it under the pipeline lock
# (queue/.auto.lock), so no reel is half-made while its code changes.
#   deploy_apply.sh <folder holding new.tgz>
# The old files are kept in <folder>/before.tgz and put back if a self-check fails. The result goes to logs/deploy.log.
D=$1; cd /opt/memestreet-daily-reel || exit 1
for n in "$(dirname "$D")"/*/; do n=${n%/}   # (a newer bundle waits too: it holds this one's files, and this one landing last would undo it; 2026-11-19)
  [[ "$(basename "$n")" > "$(basename "$D")" ]] && [ -f "$n/new.tgz" ] && { echo "=== skipped $D: $(basename "$n") is newer and holds it"; exit 0; }
done
scripts_ok() { for f in ./*.sh; do bash -n "$f" || return 1; done; }
tar tzf "$D/new.tgz" > "$D/files.txt"
tar czf "$D/before.tgz" --ignore-failed-read -T "$D/files.txt" 2>/dev/null
echo "=== deploy starts $(date -u +%FT%T): $(wc -l < "$D/files.txt") files from $D"
tar xzf "$D/new.tgz" --unlink-first && chmod +x ./*.sh      # (--unlink-first: a script that is running keeps its old file)
if python3 src/make_spec.py selftest | tail -1 | grep -qx ok && python3 src/backtest.py demo | grep -qx ok \
   && python3 src/learn.py demo | tail -1 | grep -qx ok && python3 src/sounds.py demo | tail -1 | grep -qx ok && python3 src/post_instagram.py demo | grep -qx ok && python3 src/news_reel.py demo | tail -1 | grep -qx ok && python3 src/explainer/make.py demo | tail -1 | grep -qx ok && python3 src/studio/lab.py demo | tail -1 | grep -qx ok && python3 src/studio/demand.py demo | tail -1 | grep -qx ok && python3 src/studio/sound.py demo | tail -1 | grep -qx ok && python3 -m py_compile src/*.py src/explainer/*.py src/studio/*.py lab/silent.py && scripts_ok; then
  echo "=== deployed $(date -u +%FT%T)"
  ls -d "$(dirname "$D")"/2*/ | head -n -5 | xargs -r rm -rf      # (the five newest are kept: 52 of them held 560 MB of a disk that is 96% full; the code is in git)
else
  tar xzf "$D/before.tgz" --unlink-first; chmod +x ./*.sh
  echo "=== FAILED a self-check: the old files are back $(date -u +%FT%T)"
fi
