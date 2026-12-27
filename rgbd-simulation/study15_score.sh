#!/bin/bash
set -e
/usr/bin/python3 study15_replay.py
/usr/bin/python3 study15_plot.py
head -6 runs/study15/summary.csv
head -6 runs/study15/slip.csv
