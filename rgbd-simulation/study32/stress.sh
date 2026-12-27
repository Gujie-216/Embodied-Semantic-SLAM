set -e
cd "$(dirname "$0")"
DOMAIN_BASE=91 bash batch.sh raw sparse front blocked symmetric alias late
