#!/bin/bash
set -e
S14_CONTROL=fusion bash study14_run.sh
S14_CONTROL=raw bash study14_run.sh
S14_CONTROL=scale bash study14_run.sh
bash study14_score.sh
