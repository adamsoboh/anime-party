#!/bin/sh
cd "$(dirname "$0")"
while true; do MW_INTERVAL=0.34 BUDGET=480 python3 deep.py "$@"; [ $? -ne 2 ] && break; done
echo FINISHED
