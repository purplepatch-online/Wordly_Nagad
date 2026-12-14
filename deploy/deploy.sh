#!/usr/bin/env bash
# Redeploy Wordly Nagad on the server from this repo's azmain branch.
#   ssh root@194.31.53.104 'bash /var/www/WordlyNagad/repo/deploy/deploy.sh'
# Code lives in /var/www/WordlyNagad; settings and data in /var/lib/wordlynagad (never in git).
set -euo pipefail
ROOT=/var/www/WordlyNagad
REPO=$ROOT/repo
DATA=/var/lib/wordlynagad
IMAGE=local/quizcms-python:20261127
NET=wordlynagad

git -C "$REPO" fetch -q origin azmain
git -C "$REPO" reset -q --hard origin/azmain

# Backend code
rsync -a --delete --exclude media/ --exclude staticfiles/ "$REPO/Wordly_Backend/" "$ROOT/backend/"
rsync -a "$REPO/Wordly_Backend/staticfiles/" "$ROOT/backend/staticfiles/"
mkdir -p "$ROOT/backend/media"

run() { docker run --rm --network $NET --env-file $DATA/backend.env -v $ROOT/backend:/app -v $DATA/keys:$DATA/keys -w /app $IMAGE "$@"; }
run python manage.py migrate --noinput
run python manage.py collectstatic --noinput -v 0

docker restart wordlynagad-backend wordlynagad-jobs

# Site: built on a PC (npm run build) and copied to $ROOT/frontend, see deploy/README.md
echo "Backend deployed: $(git -C "$REPO" log -1 --format='%h %s')"
