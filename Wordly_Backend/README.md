# QuizMaster (Quizard-Backend)

Welcome to the **QuizMaster** backend repository! QuizMaster is a robust, multi-tenant API designed specifically to host and manage highly engaging quiz platforms (educational, gaming, etc.). 

Tailored extensively for the Bangladeshi market, this backend platform features sophisticated, direct integrations with major local telecommunications providers (Banglalink, Grameenphone) and top-tier mobile financial services like **bKash** to handle frictionless subscription and checkout flows.

---

## 🚀 Project Overview

The primary purpose of QuizMaster is to supply a dynamic engine capable of powering varied quiz applications across different companies (Multi-Tenant CMS). The platform provides deep operational flexibility, including:
- Customizable UI themes and palettes delivered via API.
- Live, real-time leaderboards (Weekly, Fortnightly, Monthly).
- Scalable, automated subscription renewals and webhooks.
- Scheduled and event-driven background processing for score calculation and data synchronization.

---

## 🛠️ Tech Stack

This project is built atop a highly scalable, async-capable Python ecosystem:

*   **Language:** Python 3.10+
*   **Core Framework:** Django 5.1.7
*   **API Framework:** Django REST Framework (DRF) 3.14.0
*   **Databases:** 
    *   **Primary (Transactional System):** MySQL (`pp_quiz_portal`)
    *   **Reporting (Analytics System):** PostgreSQL (`ArcadeRushBkashDB`)
*   **Real-time Communication:** Django Channels 4.1.0 (WebSockets)
*   **Task Queue & Background Jobs:** Celery 5.4.0 with Redis as the Message Broker
*   **Caching:** Redis 5.0.8
*   **Authentication:** 
    *   JWT Tokens (`djangorestframework-simplejwt`)
    *   OAuth2 (`django-oauth-toolkit`)
    *   Microsoft MSAL Integration
*   **Documentation:** Swagger / OpenAPI (`drf-yasg`) and MkDocs

---

## ✨ Key Features

1.  **Advanced Quiz Engine** 🧠
    Highly configurable quiz mechanics supporting timed sessions, single/multiple-choice formats, and dynamic UI theme overrides (Light, Dark, Pastel, Modern) directly from the backend.
2.  **Multi-Tenant CMS** 🏢
    Host and isolate multiple company campaigns. Each tenant can define custom rules, independent leaderboards, and bespoke quiz content pools.
3.  **Local Telco & bKash Subscriptions** 💳
    Direct API and webhook integrations for Banglalink and Grameenphone billing, plus automated checkout support via bKash.
4.  **Real-time Updates** ⚡
    WebSockets powered by Django Channels enable live, instantaneous leaderboard updates and synchronous quiz status broadcasts to clients.
5.  **Comprehensive Reporting App** 📊
    A standalone internal application feeding data into a PostgreSQL warehouse for rapid generation of analytics, postbacks, and performance graphs.
6.  **Telegram Integration** 🤖
    A seamlessly built-in Telegram bot used for user notifications, interactions, and administrative alerts.

---

## 📁 Repository Structure

The architecture is divided into clear, logical Django apps:

*   `api/` - Houses the categorized REST endpoints (`/accounts`, `/questions`, `/leaderboard`, etc.).
*   `apps/` - The core domain-driven business logic modules:
    *   `checkout/` - Financial transactions and gateway routing.
    *   `subscription/` - Lifecycle management for recurring telco/bKash users.
    *   `quizes/` & `quizapp/` - The heart of the quiz logic, timers, and models.
    *   `cms/` - Multi-tenant management for company admins.
    *   `webhook/` - Controllers handling incoming asynchronous signals from telcos/bKash.
*   `reporting_app/` - Dedicated ETL and reporting application synced with PostgreSQL.
*   `quiz_project/` - Global project settings, ASGI/WSGI entry points, and Celery configurations.
*   `helpers/` - Reusable utility classes, decorators, and shared services.
*   `docs/` - System architecture blueprints and MkDocs source files.

---

## ⚙️ Setup and Installation

### Prerequisites
*   Python 3.10 or higher
*   MySQL Server & PostgreSQL Server
*   Redis Server (Running on `127.0.0.1:6379`)

### Local Environment Setup

1.  **Clone the Repository**
    Be sure to checkout the active development branch:
    ```bash
    git clone https://github.com/purplepatch-online/Quizard-Backend.git
    cd Quizard-Backend
    git checkout develop_m
    ```

2.  **Build the Virtual Environment**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use: venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **Environment Variables**
    Create a `.env` file at the root. Use `quiz_project/settings.py` as a reference for the required environment variables (e.g., MySQL user/password, PostgreSQL reporting strings, Secret Keys).

4.  **Database Initialisation**
    Apply the schemas to your local databases:
    ```bash
    python manage.py migrate
    python manage.py createsuperuser
    ```

5.  **Running the Local Services**
    You will need multiple terminal windows to run the full stack locally:
    
    *Terminal A (Django Server)*
    ```bash
    python manage.py runserver
    ```
    
    *Terminal B (Celery Worker)*
    ```bash
    celery -A quiz_project worker -l info
    ```

### API Documentation
Once the server is running, navigate to `/swagger/` or `/redoc/` in your browser to interact with the auto-generated OpenAPI technical specifications.
