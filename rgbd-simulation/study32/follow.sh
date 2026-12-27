set -e
cd "$(dirname "$0")"
OFFSET=12 DOMAIN_BASE=81 bash batch.sh raw audit alias repair
