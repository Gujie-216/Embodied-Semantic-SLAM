#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
for variant in learn same move hidden absent; do
  /usr/bin/python3 -u study09_live.py "$1" "$2" "$3" "$variant"
  if [[ "$variant" == learn ]] && ! grep -q '"status": "learned"' "$1/c$3/learn/result.json"; then
    echo 'Learning failed; no baseline for query.'; exit 1
  fi
done
