#!/bin/bash
# Back up the game: the save, the chart file, the money ledger and the game-day price history. Runs every six hours
# (see setup_server.sh) and keeps about two weeks of copies in /var/backups/memestreet (thinned to one a day after three days). A copy that stays on the same machine
# does not protect against losing the machine: also download them now and then (see deploy/DEPLOY.md, "Backups"), or
# turn on the provider's own backups.
set -euo pipefail

SRC=/opt/memestreet/data
[ -f "$SRC/state.json" ] || SRC=/opt/memestreet          # (before October 2026 the game kept its files in the top folder)
DEST=/var/backups/memestreet
STAMP=$(date +%Y-%m-%d-%H%M)
mkdir -p "$DEST/$STAMP"

# state.json and state.charts.json are replaced as a whole by the game, so a plain copy is always a complete file.
[ -f "$SRC/state.json" ] && cp "$SRC/state.json" "$DEST/$STAMP/"
[ -f "$SRC/state.charts.json" ] && cp "$SRC/state.charts.json" "$DEST/$STAMP/"
# the ledger is a live database: ask SQLite for a consistent copy instead of copying the file, then compress it. It shrinks
# about five times: until 2026-11-14 the copies were kept whole, and sixty of them (22 GB) filled the 38 GB disk.
if [ -f "$SRC/ledger.db" ]; then
    sqlite3 "$SRC/ledger.db" ".backup '$DEST/$STAMP/ledger.db'" && nice -n 19 gzip -f "$DEST/$STAMP/ledger.db"
fi
# the game-day candles (data/history.db) the same way, compressed; the one-minute candles (minutes.db) are not kept
if [ -f "$SRC/history.db" ]; then
    sqlite3 "$SRC/history.db" ".backup '$DEST/$STAMP/history.db'" && gzip -f "$DEST/$STAMP/history.db"
fi

# keep every copy of the last three days, then only the midnight copy of each day, back to fifteen days: about 24 copies.
# (Until 2026-11-29 all sixty were kept: at 215 MB each and growing they filled the 38 GB disk a second time.)
find "$DEST" -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
find "$DEST" -mindepth 1 -maxdepth 1 -type d -mtime +2 ! -name '*-0000' -exec rm -rf {} +
echo "backup written to $DEST/$STAMP"
