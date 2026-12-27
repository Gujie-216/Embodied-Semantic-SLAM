#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
worker(){
 for i in 0 1 2;do /usr/bin/python3 study16_turn.py "$i" "$1" || return 1;done
}
worker 1 & a=$!
worker -1 & b=$!
rc=0
wait "$a" || rc=1
wait "$b" || rc=1
exit "$rc"
