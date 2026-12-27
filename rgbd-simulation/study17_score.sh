#!/bin/bash
set -e
/usr/bin/python3 study17_verify.py
/usr/bin/python3 study17_score.py
/usr/bin/python3 study17_stress.py
/usr/bin/python3 study17_followup.py
/usr/bin/python3 study17_plot.py
head -6 runs/study17/summary.csv
