#!/bin/bash
set -e
/usr/bin/python3 study13_score.py
/usr/bin/python3 study13_extra.py
/usr/bin/python3 study13_plot.py
cat runs/study13/summary.csv
