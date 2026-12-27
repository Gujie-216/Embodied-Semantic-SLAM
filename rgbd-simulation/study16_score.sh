#!/bin/bash
set -e
/usr/bin/python3 study16_replay.py
/usr/bin/python3 study16_checks.py
/usr/bin/python3 study16_plot.py
cat runs/study16/stages.csv
