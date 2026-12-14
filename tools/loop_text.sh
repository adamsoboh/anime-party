#!/bin/sh
cd "$(dirname "$0")"
while true; do BUDGET=400 MW_INTERVAL=1.0 python3 fetch_text.py "$1"; [ $? -ne 2 ] && break; done
echo FINISHED
