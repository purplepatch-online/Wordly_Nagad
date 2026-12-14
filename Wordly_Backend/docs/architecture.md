# সিস্টেম আর্কিটেকচার

## অ্যাপস
- `accounts/` → ইউজার অথেন্টিকেশন
- `quizzes/` → কুইজ ও প্রশ্ন
- `results/` → স্কোর সংরক্ষণ

## সংযোগ চিত্র (textual)

```
React → API (DRF) → Django App → PostgreSQL
                       ↓
                    Redis → Celery
```

## ব্যাকগ্রাউন্ড টাস্ক
- কুইজ সাবমিশনের পর স্কোর গণনা Celery এর মাধ্যমে হয়
