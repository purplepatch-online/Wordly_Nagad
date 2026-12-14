# Wordly Nagad on the server

Live at https://ng.wordly.quizard.live on 194.31.53.104.

| What | Where |
|---|---|
| Repo checkout | `/var/www/WordlyNagad/repo` (branch `azmain`) |
| Backend code | `/var/www/WordlyNagad/backend` (from `Wordly_Backend/`) |
| Site (React build) | `/var/www/WordlyNagad/frontend` (from `Wordly_Frontend/`, `npm run build`) |
| Settings and secrets | `/var/lib/wordlynagad/backend.env` (chmod 600, template: `backend.env.example`) |
| MySQL data | `/var/lib/wordlynagad/mysql` |
| Nagad token keys | `/var/lib/wordlynagad/keys` |
| Nginx | `/etc/nginx/sites-available/wordly-nagad` (copy of `nginx-wordly-nagad.conf`) |

Containers, all on docker network `wordlynagad`:

- `wordlynagad-mysql`: MySQL 8.0, database and user `wordly_nagad`, time zone +06:00.
- `wordlynagad-backend`: Django under gunicorn on 127.0.0.1:8130, served at `/backend`.
- `wordlynagad-jobs`: `python manage.py nagad_jobs --loop` (renewal reminders and renewals every 15 minutes).

Nagad sends players back to `https://ng.wordly.quizard.live/backend/wordly/nagad/callback`,
which redirects to `https://ng.wordly.quizard.live/Status?...`.

## Redeploy

Backend: push to `azmain`, then `ssh root@194.31.53.104 'bash /var/www/WordlyNagad/repo/deploy/deploy.sh'`.

Site: in `Wordly_Frontend`, `npm ci && npm run build` (uses `.env.production`), then copy `build/` to
`/var/www/WordlyNagad/frontend/`.

Run only one copy (this server or a local PC) against the same Nagad merchant, or renewals are charged twice.
