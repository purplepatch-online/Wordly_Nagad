# API Endpoint তালিকা

## অথেন্টিকেশন
- `POST /api/login/`
- `POST /api/register/`

## কুইজ
- `GET /api/quizzes/`
- `GET /api/quizzes/<id>/`
- `POST /api/quizzes/` (admin only)

## সাবমিশন
- `POST /api/quizzes/<id>/submit/`
- `GET /api/results/`

### টোকেন অথেন্টিকেশন
হেডারে পাঠান:
```
Authorization: Bearer <your_token>
```
