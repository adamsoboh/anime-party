#!/bin/sh
# usage: loop.sh wiki  -> reruns the resumable fetcher until it finishes
cd "$(dirname "$0")"
while true; do BUDGET=480 W=2 MW_INTERVAL=0.5 python3 fetch_wiki.py "$1"; [ $? -ne 2 ] && break; done
echo FINISHED
