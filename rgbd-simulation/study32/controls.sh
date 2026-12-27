set -e
cd "$(dirname "$0")"
OFFSET=12 DOMAIN_BASE=91 bash batch.sh raw prolonged missing common stride
DOMAIN_BASE=91 bash batch.sh raw stride
