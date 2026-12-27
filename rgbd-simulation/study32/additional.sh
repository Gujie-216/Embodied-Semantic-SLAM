set -e
cd "$(dirname "$0")"
DOMAIN_BASE=91 bash batch.sh raw pulse pulse_single
OFFSET=12 DOMAIN_BASE=91 bash batch.sh raw active fixed turn
