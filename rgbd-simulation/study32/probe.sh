set -e
cd "$(dirname "$0")"
source env.sh
mkdir -p probe
ROS_DOMAIN_ID=73 /usr/bin/python3 hold_probe.py 18 probe >probe/18.log 2>&1 &
p=$!
ROS_DOMAIN_ID=74 /usr/bin/python3 hold_probe.py 19 probe >probe/19.log 2>&1
wait "$p"
