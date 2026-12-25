#!/usr/bin/env bash
# Fetch the newest code and draw what is missing: bash kaggle_again.sh SHOT ... (the shots named are drawn anew)
pkill -f "[k]aggle_film1.sh"; pkill xargs; pkill -f "[f]ilm1.py shots"; sleep 2; D=/kaggle/temp/film1_2560; rm -f $D/_*; for n in "$@"; do rm -f $D/${n%%:*}.*; done
nohup bash "$(dirname "$0")/kaggle_film1.sh" > /kaggle/temp/log.txt 2>&1 &
