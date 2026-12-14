# Wordly Nagad

Wordly with Nagad Direct Debit in place of bKash.

- `Wordly_Backend/`: Django backend (Wordly only; Quizard, telco and bKash code removed), with the Nagad app in `apps/nagad`.
- `Wordly_Frontend/`: React site, with the SMS-code login and the payment Status pages.
- `deploy/`: how it runs on the server at https://ng.wordly.quizard.live.

Secrets (Nagad keys, Reve SMS keys, OTP secret, DB password) are never in this repo. Locally they go in
`Wordly_Backend/secrets/*.env` (git-ignored); on the server in `/var/lib/wordlynagad/backend.env`.
