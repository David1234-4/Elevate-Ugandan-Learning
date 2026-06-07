# Elevate Platform - System Design Overview

This document explains the Elevate Django project from a beginner's perspective. It describes how the site is organized, how the main features work, how the backend is structured, and what you can learn to improve your Django skills.

---

## 1. Project Overview

Elevate is an education platform built with Django. It includes:

- User accounts (students, teachers, admins, parents)
- Authentication, including email/password and Google login
- Teacher profiles, student profiles, and course enrollment
- Courses, modules, lessons, lesson resources, and lesson progress
- Assessment quizzes, questions, and submissions
- Appointment booking and teacher availability
- Billing and subscriptions
- Notifications and chat
- Public landing pages and internal dashboards
- REST API endpoints for mobile or JavaScript clients

The project follows Django conventions: one site root, multiple apps, a custom user model, templates, forms, and REST API views.

---

## 2. Main Project Structure

Root files and folders:

- `manage.py` — Django command-line utility for running the server, migrations, and management commands.
- `db.sqlite3` — local SQLite database file (used for development).
- `requirements.txt` — Python dependencies.
- `elevate/` — Django project configuration folder.
- `apps/` — reusable application folders, each handling one feature area.
- `templates/` — HTML templates for the web interface.
- `static/` and `media/` — static assets and uploaded files.

### Key folders inside `apps/`

- `apps/accounts` — user management, authentication, registrations, profiles, announcements, contact messages.
- `apps/courses` — subjects, courses, modules, lessons, lesson resources, progress, subscriptions, lesson plans.
- `apps/assessments` — exams, questions, choices, student submissions.
- `apps/appointments` — appointment bookings and teacher availability.
- `apps/billing` — subscription plans, subscriptions, transactions, invoices.
- `apps/notifications` — user notifications and notification tasks.
- `apps/chat` — chat rooms, messages, and real-time websocket consumers.

Each app generally contains:

- `models.py` — database tables.
- `views.py` — page-based views.
- `urls.py` — routing for page URLs.
- `serializers.py` — REST API serializers.
- `api_views.py` — API endpoints.
- `admin.py` — Django admin registration.
- `apps.py` — app configuration.

---

## 3. Django Settings and Configuration

The main settings file is `elevate/settings/base.py`.

### Installed apps

It divides apps into:

- `DJANGO_APPS` — built-in Django core apps.
- `THIRD_PARTY_APPS` — external libraries, including `social_django`, `rest_framework`, `crispy_forms`, and `channels`.
- `LOCAL_APPS` — the app folders in `apps/`.

### Authentication and social login

Important settings:

- `AUTH_USER_MODEL = 'accounts.User'` — uses a custom user model.
- `AUTHENTICATION_BACKENDS` includes:
  - `axes.backends.AxesStandaloneBackend` for login security.
  - `social_core.backends.google.GoogleOAuth2` for Google OAuth.
  - `django.contrib.auth.backends.ModelBackend` for normal Django login.

Social auth configuration is loaded from environment variables:

- `GOOGLE_OAUTH2_KEY`
- `GOOGLE_OAUTH2_SECRET`

This is how the Google login integration works.

### Middleware

The app uses middleware for:

- sessions, auth, CSRF
- security and clickjacking
- CORS for API support
- `SocialAuthExceptionMiddleware` for social auth errors
- `AxesMiddleware` for brute-force protection

### Templates

Templates use common context processors and also provide social auth backend info for login links.

### Static and media files

- `STATIC_URL` and `STATIC_ROOT` for static asset collection.
- `MEDIA_URL` and `MEDIA_ROOT` for user-uploaded files.

---

## 4. URL Routing and Entry Points

### Project-level routes

`elevate/urls.py` defines the main routes:

- `/admin/` — Django admin.
- `/` — landing pages and public content.
- `/auth/` — login, logout, registration, password reset, verification.
- `/oauth/` — Google social auth callback routes.
- `/dashboard/` — internal dashboard pages.
- `/courses/`, `/assessments/`, `/appointments/`, `/billing/`, `/notifications/`, `/chat/` — feature areas.
- `/api/` — REST API endpoints.

### Page routes inside apps

Each app has its own `urls.py` or `apps/accounts/urls/` module to keep page routes organized.

Example:
- `apps/accounts/urls/auth.py` contains login and registration page routes.
- `apps/accounts/urls/landing.py` contains landing page routes.

### API routing

`apps/accounts/urls/api.py` uses Django REST Framework `DefaultRouter` to expose many model-based resources, such as:

- `users`, `teachers`, `students`
- `subjects`, `courses`, `modules`, `lessons`
- `assessments`, `submissions`
- `appointments`, `availability`
- `subscription-plans`, `subscriptions`, `transactions`
- `notifications`, `chat-rooms`, `messages`

It also adds custom auth endpoints:

- `auth/login/` for token auth
- `auth/jwt/` for JWT tokens
- `auth/password-reset/` and `auth/password-reset/confirm/`
- `auth/register/`

This means the site supports both HTML pages and API clients.

---

## 5. Core Data Models

A good backend starts with models. Here are the main database designs.

### `accounts.User`

This is the custom user model and the foundation of the system.

Key features:

- extends `AbstractUser`
- uses `email` as the unique login field
- stores user role: `admin`, `teacher`, `student`, `parent`
- includes profile fields such as phone, avatar, bio, verification flags, and timestamps
- defines helper properties like `is_teacher` and `is_student`
- `update_last_seen()` updates online/activity tracking

### Teacher and student profiles

The app splits profile details into separate tables:

- `TeacherProfile` — teacher verification, qualifications, certification documents, rating, experience, subscription status.
- `StudentProfile` — student level, school, parent contacts, student ID, enrollment date.

This is a good pattern: keep `User` simple and move role-specific data into related profile models.

### Enrollment

`Enrollment` connects students to teachers:

- `student`, `teacher` foreign keys
- status workflow: pending, approved, rejected, completed
- ensures each student-teacher pair is unique

This supports the site flow where students apply, and teachers/admins approve.

### Password reset

`PasswordResetToken` stores temporary tokens and expiry checks.

### Announcements and contact

- `Announcement` supports targeted messages to `all`, `teachers`, `students`, `parents`.
- `ContactMessage` stores messages from public users and supports admin replies.

### Course system

The courses module is the heart of the learning platform.

Key models:

- `Subject` — subject area, monthly fee, active status.
- `Course` — belongs to a teacher and a subject, contains title, description, lesson counts, published state, tags.
- `Module` — groups lessons inside a course.
- `Lesson` — learning item with type, content, video link, live meeting link, preview flag.
- `LessonResource` — extra files attached to lessons.
- `LessonProgress` — tracks whether a student completed a lesson.
- `StudentSubjectSubscription` — student access to a subject.
- `LessonPlan` — teacher-created detailed lesson planning content.

This design shows a clear hierarchy:

Subject → Course → Module → Lesson → Resources

It also uses student-subject subscriptions to gate access.

### Assessments

The assessment app models typical quiz flow:

- `Assessment` — an exam or quiz.
- `Question` — belongs to an assessment.
- `Choice` — answer options for each question.
- `Submission` — student attempt on an assessment.
- `QuizAnswer` — stored answers.

This is a classic exam schema and a good pattern for learning platforms.

### Appointments

This lets students schedule sessions with teachers.

- `Appointment` stores student/teacher requests, type, schedule, status, link, and notes.
- `TeacherAvailability` stores weekly time slots for teachers.

### Billing

The billing app deals with payments and subscriptions.

- `SubscriptionPlan` defines pricing plans.
- `Subscription` connects a user to a plan and tracks expiry.
- `Transaction` logs payment details and status.
- `Invoice` generates invoice records for transactions.

### Notifications

`Notification` stores user alerts with type, category, read status, and URL action.

### Chat

Chat supports real-time messaging:

- `ChatRoom` defines a room and its members.
- `Message` stores chat messages, optional file, and sender.

This app likely connects to WebSockets via `apps/chat/routing.py` and `apps/chat/consumers.py`.

---

## 6. Authentication and User Flows

### Registration

There are two registration flows:

- student registration via `StudentRegistrationForm`
- teacher registration via `TeacherRegistrationForm`

Forms validate email uniqueness and password confirmation.

Both create a `User` and a related profile model.

### Email verification

New users receive a verification token in email. The token is stored in the `User` record and verified with a view.

### Login

The login page uses `LoginForm`, and the backend uses Django auth.

It supports "remember me" by setting session expiry.

### Google login

Google OAuth is configured through `social_django`.

The login button points to:

- `{% url 'social:begin' 'google-oauth2' %}`

The callback route is handled automatically by `social_django` under `/oauth/complete/google-oauth2/`.

### Password reset

The reset flow sends an email with a token. The token is checked by `PasswordResetToken.is_valid()`.

### Role-based access

Throughout the app, code checks `request.user.role` and `is_authenticated`.

Examples:

- only students can apply to teachers
- only teachers/admin can create courses, lessons, and lesson plans
- admin sees more API data than regular users

This is a simple but effective role-based authorization model.

---

## 7. REST API Design

The project exposes an API at `/api/` using Django REST Framework.

### Router-based viewsets

The API uses `DefaultRouter` and many `ModelViewSet` classes. This is a common DRF pattern.

Key points:

- `ViewSet`s define which data users can access.
- `get_queryset()` is customized to filter results by user role.
- `permission_classes` control who can read or write.
- `perform_create()` and `perform_update()` enforce ownership rules.

### Authentication endpoints

- `AuthTokenView` issues token auth using `rest_framework.authtoken`.
- JWT endpoints are also available through Simple JWT.

### Serializers

Serializers control which fields are sent to clients.

Examples:

- `UserSerializer` exposes public user data.
- `UserDetailSerializer` adds related profile details.
- `TeacherProfileSerializer` and `StudentProfileSerializer` handle role profiles.

This separation is useful because page forms and API data should not expose internal fields unfiltered.

---

## 8. Templates and Frontend Flow

The `templates/` folder contains all HTML pages.

Key templates are:

- `auth/login.html`
- `auth/register_student.html`
- `auth/register_teacher.html`
- `landing/home.html`
- `landing/teacher_profile.html`
- dashboard templates under `templates/teacher`, `templates/student`, etc.

Templates use Bootstrap classes, reusable layout files like `base.html`, and Django template tags.

The login page shows the Google login button and standard email/password form.

---

## 9. Real-Time and Background Features

The project includes real-time and background technologies:

- `channels` — for WebSockets and real-time chat.
- `apps/chat/routing.py` — websocket URL routes.
- `apps/chat/consumers.py` — handles socket connections and messages.
- `apps/notifications/tasks.py` — may send notifications in the background.

This is advanced for a beginner project, and it shows the system supports both page-based and real-time interactions.

---

## 10. Key Design Patterns to Learn

This project demonstrates several important backend patterns:

### 1. App separation

Each feature has its own app folder. This keeps code modular and easier to maintain.

### 2. Custom user model

`AUTH_USER_MODEL = 'accounts.User'` is best practice for new Django projects.

### 3. One-to-one profile models

Using separate profile models keeps user fields clean and avoids bloating the `User` model.

### 4. Role-based authorization

Checking `user.role` in views and viewsets controls access based on user type.

### 5. REST API with DRF

Using serializers and viewsets for API endpoints is a modern backend pattern.

### 6. Social auth integration

`social_django` is a good example of using external authentication providers.

### 7. Email workflows

The project sends verification and reset emails using `send_mail()`.

### 8. Separation of page views and API views

The site has both HTML page views and JSON API views, which is a powerful architecture.

---

## 11. How the Main Flows Work

### User signup flow

1. User submits registration form.
2. Form validates passwords and duplicate email.
3. User object is created with role `student` or `teacher`.
4. A profile object is created (`StudentProfile` or `TeacherProfile`).
5. A verification email is sent.
6. User clicks the verification link to activate the account.

### User login flow

1. User submits email and password.
2. `LoginForm` authenticates credentials.
3. Django logs them in and updates `last_seen`.
4. If using Google auth, user is redirected through Google and returned via `/oauth/complete/google-oauth2/`.

### Course creation flow

1. Teacher creates a course via the UI or API.
2. The course is linked to a subject and teacher.
3. Modules and lessons are created inside a course.
4. Students complete lessons and progress is stored.

### Enrollment flow

1. Student applies to a teacher from the landing page.
2. `Enrollment` is created with status `pending`.
3. Teacher or admin approves the enrollment.
4. Approved students can access teacher courses through the API.

### Billing flow

1. Subscription plans define pricing and duration.
2. User purchases a subscription.
3. A `Transaction` record logs payment details.
4. Subscription expiry is tracked and can be updated by `check_and_update()`.

### Notifications flow

1. Important events create `Notification` records.
2. Notifications can be displayed in the UI.
3. If notifications are sent in the background, tasks can create them.

### Chat flow

1. Users join or create `ChatRoom`s.
2. Messages are stored in `Message` records.
3. WebSocket consumers broadcast new messages.

---

## 12. Suggestions for Improvement and Learning

As you study this codebase, focus on these areas:

### Learn Django fundamentals first

- models and model fields
- views and URL routing
- templates and forms
- Django admin
- settings and environment variables

### Learn REST Framework

- serializers
- viewsets and routers
- permissions
- token authentication
- custom actions

### Improve backend architecture

- move business logic out of views into service functions or manager methods
- keep models and views focused on one responsibility
- write tests for models, forms, views, and APIs
- use `select_related` and `prefetch_related` carefully to avoid too many queries
- add pagination for large API result sets
- use logging and error handling consistently

### Improve security and reliability

- verify email and password reset flows carefully
- store secrets in environment variables, not in code
- use HTTPS in production
- use strong password policies
- validate file uploads and limit sizes

### Database design tips

- keep relationships clear and use `related_name`
- use `unique_together` or `UniqueConstraint` when needed
- avoid too many nullable fields if possible
- consider using `Choices` or enums for status fields

### Useful features to add next

- role-based dashboard views
- course enrollment rules and access checks
- payment gateway integration
- richer notifications and email templates
- automated tests and CI checks
- caching for landing pages and course lists

---

## 13. Summary

Elevate is a well-structured Django application with multiple feature apps and both web and API interfaces.

For a beginner, the most important lessons are:

- how Django apps are split by feature
- how models represent data and relationships
- how views and forms handle user interaction
- how REST APIs are built with serializers and viewsets
- how authentication and social login are integrated

As you continue learning, use this project as a reference for:

- building modular Django apps
- separating concerns between models, views, and templates
- designing database relationships for users, courses, and transactions
- using Django REST Framework for API support

Good next steps are to explore one app at a time, trace a request from URL to view to template or serializer, and write tests for the key flows.
