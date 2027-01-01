#!/bin/sh
# Rebuild models/hand.glb. README.md lists what must be in work/in first. About five minutes on four cores.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
step() { echo "== $1"; $PY "$@"; }
for s in muscles intrinsic fit tendons dparts wrist; do step $s.py; done
pids=; for s in sheaths hoods extras; do step $s.py & pids="$pids $!"; done; for p in $pids; do wait $p; done; pids=
step tidy.py
step skin.py
step nerves.py               # nerves, arteries, veins: each keeps clear of what came before it
step nails.py & pids=$!
step arteries.py; wait $pids; pids=
for s in veins small marks spaces; do step $s.py & pids="$pids $!"; done; for p in $pids; do wait $p; done
step assemble.py            # first pass, so that views.py can see the finished surfaces
step views.py
step assemble.py
