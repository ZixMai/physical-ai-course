#!/bin/bash
set -eu
cd "$(dirname "$0")"
for i in 50 500 1000; do
  for ((t=0;t<270;t++)); do
    if [ -f "upstream/logs/my_first_run/model_$i.pt" ]; then break; fi
    sleep 10
  done
  sleep 2
  bash run.sh "$PWD/record.py" "$i" > "record_$i.log" 2>&1
done
