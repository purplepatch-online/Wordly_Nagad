# সেটআপ গাইড

## প্রয়োজনীয় সফটওয়্যার
- Python 3.10+
- PostgreSQL
- Redis
- Docker (ঐচ্ছিক, কিন্তু সুবিধাজনক)

## লোকাল সেটআপ

```bash
git clone https://github.com/yourorg/quizmaster.git
cd quizmaster

python -m venv env
source env/bin/activate
pip install -r requirements.txt

cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Docker দিয়ে রান করা

```bash
docker-compose up --build
```

তারপর ব্রাউজারে যান: http://localhost:8000
