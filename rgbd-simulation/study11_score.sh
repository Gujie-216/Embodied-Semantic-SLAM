#!/bin/bash
set -e
R=${1:-runs/study11}
/usr/bin/python3 study11_eval.py "$R"
/usr/bin/python3 study11_eval.py "$R/aligned"
/usr/bin/python3 study11_analysis.py "$R"
/usr/bin/python3 study11_plots.py "$R"
