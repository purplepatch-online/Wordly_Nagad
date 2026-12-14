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
mkdir -p "$ROOT/backend/media" && chown -R www-data:www-data "$ROOT/backend/media"

# root, so collectstatic can write; the running containers use www-data
run() { docker run --rm --user root --network $NET --env-file $DATA/backend.env -v $ROOT/backend:/app -v $DATA/keys:$DATA/keys -w /app $IMAGE "$@"; }
run python manage.py migrate --noinput
run python manage.py collectstatic --noinput -v 0

docker restart wordlynagad-backend wordlynagad-jobs

# Site: built on a PC (npm run build) and copied to $ROOT/frontend, see deploy/README.md
echo "Backend deployed: $(git -C "$REPO" log -1 --format='%h %s')"
