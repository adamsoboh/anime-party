#!/bin/sh
cd "$(dirname "$0")"
while true; do BUDGET=480 python3 anilist.py list; [ $? -ne 2 ] && break; done
while true; do BUDGET=480 python3 anilist.py chars; [ $? -ne 2 ] && break; done
echo FINISHED
