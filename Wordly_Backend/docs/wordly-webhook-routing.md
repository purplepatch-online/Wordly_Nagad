# bKash webhook routing for Quizard and Wordly

The public callback path is `/api/v1/webhook/`. Nginx sends this exact path on
`cms.quizard.live` and `quizard.live` to the Django service at
`/home/python/quizcms` (`/run/quizapp.sock`). Other `cms.quizard.live` paths
continue to reach the Hono service on port 5002.

`WebhookInbox` in Django's default MySQL database is the durable receipt. A
canonical JSON hash prevents exact duplicate callbacks. Django matches the
provider request/subscription ID to a portal 18 subscription in MySQL. A
Wordly match creates a `WebHook` history row and updates payment and
subscription state in the same database transaction. The status update uses
both fields when a callback contains both and avoids replacing a newer status
with an older replay. Non-Wordly callbacks are sent to Hono at
`QUIZARD_WEBHOOK_INTERNAL_URL` (default `http://127.0.0.1:5002/api/v1/webhook`).
Hono must return `matched: true` before Django marks the inbox row processed.
Wordly receipts are marked `redditEventSent=True`; Wordly purchase conversions
are disabled by the owner's explicit choice. The legacy payment-status updater
also skips Reddit delivery for company 18.

The `wordly-webhook-retry.timer` systemd timer invokes
`manage.py process_webhook_inbox --limit 100` every minute. Unmatched or
temporarily failed callbacks remain in MySQL for retry. Check pending rows with
`WebhookInbox.objects.filter(processed_at__isnull=True)` and inspect
`last_error` without logging entire provider payloads.

Historical Node receipts are reconciled with
`manage.py reconcile_wordly_webhooks --node-env /var/www/QuizardBackendLive/.env`.
It is a dry run unless `--commit` is passed. Each batch requires a MySQL portal
18 subscription with matching provider IDs. It checks the exact webhook row
before insert, applies Wordly state through the same dispatcher, and only then
acknowledges a pending PostgreSQL receipt. `--include-processed` also checks
Node receipts already marked processed, because those can still be absent from
MySQL. The `--after-id` cursor and `--limit` bound each batch.

For the 2026-11-09 recovery, two historical Wordly request IDs had no
subscription row in either database, although MySQL retained webhook history
for both. Their 48 pending PostgreSQL receipts were audited separately: 24
exact webhook rows already existed and 24 were inserted into MySQL as verified
history with Reddit delivery disabled. PostgreSQL was acknowledged only after
the MySQL commit. The one-off audited script is retained on the server at
`/root/reconcile_wordly_orphaned_20261109.py`. A subsequent dry run from ID 0
found zero pending Wordly-prefixed receipts.

The processed-history scan began under `wordly-processed-backfill.service`.
It was paused at committed cursor 80041 and replaced with four nonoverlapping
resumable ranges: `wordly-processed-p1.service` through
`wordly-processed-p4.service`. Their original source ID ranges were
(80041, 175000], (175000, 350000], (350000, 525000], and (525000, 700000].
After p2 completed, p3 was paused at cursor 423606 and split into
(350000, 470000] for p3 and (470000, 525000] for a fifth service,
`wordly-processed-p5.service`. Each has a matching
`/root/wordly-processed-pN.cursor` and `/root/wordly-processed-pN.log`.
All five logs ended in `COMPLETE pN`. Across the original and partitioned
workers, 160077 source events were examined: 160029 matched portal 18
subscriptions, 48 belonged to the two audited orphan IDs, and zero were
invalid. Final database audit found zero pending Wordly source events, zero
pending Django inbox receipts, and zero Wordly webhook rows with
`redditEventSent=False`. The completed one-off services are disabled; the
regular `wordly-webhook-retry.timer` remains enabled and active. The original
single-worker log is `/root/wordly-processed-backfill-20261109.log`. The
pending phase logged `COMPLETE` in `/root/wordly-backfill-20261109.log`.

Rollback: restore the backed-up Nginx site files from `/root/nginx-backups/`,
run `nginx -t`, reload Nginx, and stop `wordly-webhook-retry.timer`. Keep the
inbox table and history rows for reconciliation; do not delete receipts.
