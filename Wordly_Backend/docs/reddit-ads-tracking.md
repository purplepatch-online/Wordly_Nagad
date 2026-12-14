# Reddit Ads tracking

The Quizard web app sends browser `PageVisit` events on route changes and
`ViewContent` events on campaign/tournament pages. Reddit click IDs (`rdt_cid`)
and campaign IDs (`qcid`) are preserved through the shared subscription-create
request. The backend sends a CAPI `Purchase` only after a successful first
payment and only when the checkout carries Reddit attribution. The purchase
uses the service type and amount, so it is not limited to BCS.

## Deployment configuration

Set these variables in the backend deployment environment (never expose the
access token in a `NEXT_PUBLIC_*` variable):

- `REDDIT_PIXEL_ID=a2_jrcruzos0yum` (optional; this is the default)
- `REDDIT_CONVERSION_ACCESS_TOKEN=<Reddit Conversions API access token>`
- `REDDIT_SEND_MATCH_KEYS=false` (default; enable only after confirming the
  applicable privacy notice and consent requirements)

Set `NEXT_PUBLIC_REDDIT_PIXEL_ID=a2_jrcruzos0yum` in the frontend deployment if
you want the ID managed by the deployment environment rather than the code
default.

Apply the backend migration before deploying the backend:

```sh
python manage.py migrate webhook
```

For campaign links, retain Reddit's click ID and use campaign-specific UTM tags,
for example `utm_source=reddit`, `utm_medium=paid_social`, and a distinct
`utm_campaign` per campaign. Keep the existing `qcid` when it identifies the
Quizard campaign. Do not add personal data to URL parameters.

## Events currently sent

- `PageVisit`: browser-side page/route views (omitted on payment-return URLs).
- `ViewContent`: browser-side campaign and tournament landing views.
- `Purchase`: server-side, successful first payment for Reddit-attributed
  checkouts. Recurring payments are not counted as new purchases.

Signup and game-completion events are not sent yet; they need explicit, reliable
success points in the shared auth/game flows before they can be added without
counting failed attempts or duplicate events.
