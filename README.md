# 🎓 Elevate — Uganda's Premier Online Learning Platform

<div align="center">

![Elevate Banner](https://img.shields.io/badge/Elevate-Learning%20Platform-1a56db?style=for-the-badge&logo=graduation-cap&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Elevating Learning Standards Across Uganda**

*A full-featured online education platform connecting verified teachers with students through live video lessons, structured courses, mobile money payments, and real-time collaboration.*

</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Payment Integration](#payment-integration)
- [Deployment](#deployment)
- [Default Credentials](#default-credentials)
- [API Reference](#api-reference)
- [Screenshots](#screenshots)

---

## 🌟 Overview

**Elevate** is a professional-grade online learning management system built specifically for Uganda's educational ecosystem. It bridges the gap between qualified teachers and eager students through technology — enabling live video lessons, structured courses, mobile money subscriptions, and real-time communication.

### Key Highlights

- 🔐 **Enterprise-grade security** — Rate limiting, account lockout, email verification
- 🎥 **Live & recorded video lessons** — YouTube/Vimeo embeds + live session links
- 💳 **Uganda-native payments** — MTN Mobile Money & Airtel Money integration
- 📱 **Fully responsive** — Works on mobile, tablet, and desktop
- 🔔 **Real-time features** — WebSocket chat, live notifications
- 🏛️ **University-grade UI** — Professional blue theme, clean dashboard

---

## ✨ Features

### 🛡️ Authentication & Security
- Email/password authentication with **bcrypt hashing**
- **Rate limiting** — 5 failed attempts triggers account lockout (1 hour)
- **Account lockout** powered by `django-axes`
- **Email verification** required on registration
- **Secure password reset** via tokenized email links (1-hour expiry)
- CSRF protection, XSS filtering, clickjacking prevention

### 👨‍💼 Admin Dashboard
- Verify/reject/suspend teacher applications with one click
- Monitor all teachers, students, and platform activity
- Full billing & revenue reports with charts
- Broadcast announcements to students, teachers, or parents
- Manage contact/support messages
- View and manage all courses on the platform

### 👨‍🏫 Teacher Portal
- Apply and get verified by the admin team
- **Subscription billing** via MTN MoMo / Airtel Money (UGX 50,000/month)
- Create and manage structured **courses with modules and lessons**
- Upload **recorded video lessons** (YouTube, Vimeo, or file upload)
- Schedule and host **live video sessions** (Zoom/Google Meet integration)
- Create **lesson plans** with objectives, activities, and assessment strategies
- Build **assessments** — assignments, quizzes, exams, projects
- **Grade student submissions** with feedback
- Upload **downloadable resources** per lesson
- Set **availability slots** for student appointment bookings
- Approve or reject student **enrollment requests**
- Host **class chat rooms** for each course

### 🎓 Student Portal
- Browse and apply to verified teachers from the landing page
- **Subscribe to subjects** via mobile money (UGX 20,000/subject/month)
- Attend **live video lessons** with direct join link
- Watch **recorded video lessons** at any time
- **Download resources** uploaded by teachers
- Submit **assignments** (text or file upload)
- View **grades and feedback** from teachers
- **Request appointments** for one-on-one consultations
- **Chat with classmates** in real-time class chat rooms
- Track **learning progress** across all courses

### 💰 Billing System
- **MTN Mobile Money** — Full Collections API integration
- **Airtel Money** — OAuth2 payment API integration
- Automatic **subscription activation** on payment confirmation
- **Invoice generation** for every successful transaction
- Transaction history and subscription management dashboard
- Sandbox/demo mode when API keys are not configured

### 🔔 Notifications
- In-app notification system with unread badge count
- Notifications for: enrollment approval, lesson scheduled, assignment graded, appointment updates, subscription expiry
- Real-time notification dropdown in navbar

### 💬 Real-time Chat
- WebSocket-powered chat rooms using **Django Channels**
- Class chat rooms per course
- Private messaging between students
- Message history persistence in database

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 4.2, Django REST Framework |
| **Real-time** | Django Channels 4, WebSockets |
| **Database** | SQLite (dev) / PostgreSQL (production) |
| **Cache/Queue** | Redis, Celery |
| **Auth Security** | django-axes (rate limiting + lockout) |
| **Frontend** | Bootstrap 5.3, Bootstrap Icons, Vanilla JS |
| **Static Files** | WhiteNoise |
| **Payments** | MTN MoMo API, Airtel Money API |
| **Email** | SMTP (Gmail/SendGrid compatible) |
| **Deployment** | Gunicorn + Nginx + systemd |

---

## 📁 Project Structure

```
elevate/
├── manage.py
├── requirements.txt
├── .env.example
├── elevate/                    # Core Django project
│   ├── settings/
│   │   ├── base.py             # Base settings
│   │   └── production.py       # Production overrides
│   ├── urls.py                 # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py                 # ASGI (WebSocket support)
├── apps/
│   ├── accounts/               # Users, auth, profiles, enrollment
│   │   ├── models.py           # User, TeacherProfile, StudentProfile, Enrollment
│   │   ├── views/
│   │   │   ├── auth_views.py   # Login, register, password reset
│   │   │   ├── dashboard_views.py  # Admin, teacher, student dashboards
│   │   │   └── landing_views.py    # Public landing pages
│   │   ├── urls/               # Modular URL routing
│   │   ├── forms.py
│   │   └── admin.py
│   ├── courses/                # Subjects, courses, modules, lessons, resources
│   ├── assessments/            # Assignments, quizzes, submissions, grading
│   ├── appointments/           # Booking, availability, consultation sessions
│   ├── billing/                # Subscriptions, MTN MoMo, Airtel Money
│   ├── notifications/          # In-app notification system
│   └── chat/                   # WebSocket chat rooms
├── templates/                  # Global HTML templates
│   ├── base.html               # Master layout
│   ├── base_dashboard.html     # Dashboard layout with sidebar
│   ├── landing/                # Public pages
│   ├── auth/                   # Login, register, password reset
│   ├── admin/                  # Admin dashboard templates
│   ├── teacher/                # Teacher dashboard templates
│   ├── student/                # Student dashboard templates
│   ├── courses/                # Course and lesson templates
│   ├── billing/                # Payment and subscription templates
│   ├── chat/                   # Chat room templates
│   └── errors/                 # 404, 500, 403 pages
└── static/                     # Static assets (CSS, JS, images)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip
- Git
- (Optional) Redis for WebSocket chat in production

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/elevate.git
cd elevate
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your settings (see [Configuration](#configuration) below).

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Seed Sample Data

```bash
python manage.py seed_data
```

This creates:
- Admin, teacher, and student demo accounts
- 10 subjects (Mathematics, Physics, Chemistry, etc.)
- Subscription plans (Teacher Monthly, Annual, Student Subject)
- A sample course with modules and lessons

### 7. Start the Development Server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## ⚙️ Configuration

Create a `.env` file in the project root:

```env
# ── Core ──────────────────────────────────────
SECRET_KEY=your-very-secret-key-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# ── Database (leave blank for SQLite in dev) ───
# DATABASE_URL=postgres://user:password@localhost:5432/elevate

# ── Email ─────────────────────────────────────
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=Elevate Platform <noreply@elevate.co.ug>

# ── Redis (for WebSocket chat in production) ──
# REDIS_URL=redis://localhost:6379
# CELERY_BROKER_URL=redis://localhost:6379/0

# ── MTN Mobile Money ──────────────────────────
# Get keys at: https://momodeveloper.mtn.com
MTN_MOMO_BASE_URL=https://sandbox.momodeveloper.mtn.com
MTN_MOMO_SUBSCRIPTION_KEY=your-subscription-key
MTN_MOMO_API_USER=your-api-user-uuid
MTN_MOMO_API_KEY=your-api-key
MTN_MOMO_ENVIRONMENT=sandbox

# ── Airtel Money ──────────────────────────────
# Get keys at: https://developers.airtel.africa
AIRTEL_BASE_URL=https://openapi.airtel.africa
AIRTEL_CLIENT_ID=your-client-id
AIRTEL_CLIENT_SECRET=your-client-secret
AIRTEL_ENVIRONMENT=sandbox

# ── Security (production only) ────────────────
# SESSION_COOKIE_SECURE=True
```

> **Note:** If MTN/Airtel API keys are not configured, payments will auto-approve in sandbox/demo mode — perfect for development.

---

## 💳 Payment Integration

### MTN Mobile Money

1. Register at [momodeveloper.mtn.com](https://momodeveloper.mtn.com)
2. Subscribe to the **Collections API** product
3. Generate an API User and API Key in the sandbox
4. Set the sandbox credentials in your `.env`
5. For production, use `MTN_MOMO_ENVIRONMENT=production` and live credentials

### Airtel Money

1. Register at [developers.airtel.africa](https://developers.airtel.africa)
2. Create an application and get your Client ID and Secret
3. Set credentials in your `.env`
4. The platform handles OAuth2 token acquisition automatically

### Payment Flow

```
Student/Teacher → Select Plan → Enter Phone Number
→ API sends payment prompt to phone
→ User approves on phone
→ Platform polls API for confirmation
→ Subscription activated automatically
→ Invoice generated and stored
```

---

## 🌐 Deployment

### Ubuntu 22.04 / 24.04 Production Deployment

#### 1. System Setup

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.11 python3.11-venv python3-pip nginx postgresql redis-server
```

#### 2. Application Setup

```bash
cd /var/www
sudo git clone https://github.com/yourusername/elevate.git
cd elevate
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 3. Configure Production Settings

```bash
cp .env.example .env
nano .env  # Set DEBUG=False, DATABASE_URL, all secrets
```

#### 4. Database Setup

```bash
sudo -u postgres psql -c "CREATE DATABASE elevate;"
sudo -u postgres psql -c "CREATE USER elevate_user WITH PASSWORD 'strong-password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE elevate TO elevate_user;"

python manage.py migrate --settings=elevate.settings.production
python manage.py collectstatic --settings=elevate.settings.production
python manage.py seed_data --settings=elevate.settings.production
```

#### 5. Gunicorn Service

Create `/etc/systemd/system/elevate.service`:

```ini
[Unit]
Description=Elevate Learning Platform
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/elevate
Environment="DJANGO_SETTINGS_MODULE=elevate.settings.production"
ExecStart=/var/www/elevate/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:8000 \
    --worker-class uvicorn.workers.UvicornWorker \
    elevate.asgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable elevate
sudo systemctl start elevate
```

#### 6. Nginx Configuration

Create `/etc/nginx/sites-available/elevate`:

```nginx
server {
    listen 80;
    server_name yourdomain.co.ug;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name yourdomain.co.ug;

    ssl_certificate /etc/letsencrypt/live/yourdomain.co.ug/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.co.ug/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /var/www/elevate/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /var/www/elevate/media/;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/elevate /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl restart nginx
```

#### 7. SSL Certificate

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.co.ug
```

---

## 🔑 Default Credentials

After running `python manage.py seed_data`:

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin@elevate.co.ug | Admin@1234 |
| **Teacher** | teacher@elevate.co.ug | Teacher@1234 |
| **Student** | student@elevate.co.ug | Student@1234 |

> ⚠️ **Change all passwords immediately in production!**

---

## 🔒 Security Features

| Feature | Implementation |
|---------|---------------|
| Rate limiting | `django-axes` — 5 attempts → 1h lockout |
| Password hashing | Django PBKDF2 (bcrypt-compatible) |
| Email verification | Tokenized links, 24h expiry |
| Password reset | Secure tokens, 1h expiry |
| CSRF protection | Django built-in middleware |
| XSS filtering | `SECURE_BROWSER_XSS_FILTER = True` |
| Clickjacking | `X_FRAME_OPTIONS = 'DENY'` |
| HTTPS enforcement | `SECURE_SSL_REDIRECT = True` (production) |
| HSTS | 1-year max-age with preload |
| Session security | Secure cookies in production |

---

## 📊 Database Schema

### Core Relationships

```
User (1) ──── (1) TeacherProfile
User (1) ──── (1) StudentProfile
User (M) ──── (M) User [Enrollment]
Course (1) ── (M) Module
Module (1) ── (M) Lesson
Lesson (1) ── (M) LessonResource
Course (1) ── (M) Assessment
Assessment (1) (M) Submission
User (1) ──── (M) Subscription
Subscription → SubscriptionPlan
Transaction → Subscription
ChatRoom (M) (M) User [Members]
ChatRoom (1) (M) Message
```

---

## 🧪 Running Tests

```bash
python manage.py test apps.accounts apps.courses apps.billing
```

---

## 📞 Support

For support, contact:
- **Email:** support@elevate.co.ug
- **Phone:** +256 700 000 000
- **Address:** Kampala, Uganda

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

<div align="center">
Made with ❤️ for Uganda's learners<br>
<strong>Elevate — Elevating Learning Standards Across Uganda</strong>
</div>
