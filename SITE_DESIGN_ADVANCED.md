# Elevate Project — Advanced Architecture Guide

This document is written for someone who already understands basic Django concepts like models, views, authentication, and DRF. It explains the Elevate project as a real backend system and highlights the design patterns, architecture choices, and ideas you can learn from while building it.

---

## 1. High-Level Architecture

Elevate is a modular Django platform built as a multi-app project.

Key design choices:

- **App-based separation**: each domain area gets its own app under `apps/`.
- **Hybrid UI/API**: the app serves both server-rendered HTML and a REST API.
- **Custom user model**: `apps/accounts/models.py` defines `User` and role-specific profiles.
- **Role-based access control**: views and APIs branch by `user.role`.
- **Third-party integrations**: `social_django` for Google login, `channels` for real-time chat, and `celery` for background tasks.

That means Elevate is a realistic full-stack backend, not just a simple CRUD app.

---

## 2. Modular App Design

### Why app separation matters

The project is organized into separate applications:

- `apps/accounts` — users, auth, registration, profiles, announcements, contact messages
- `apps/courses` — subjects, courses, modules, lessons, lesson plans, progress
- `apps/assessments` — quizzes, questions, submissions, grading
- `apps/appointments` — scheduling and availability
- `apps/billing` — payments, subscriptions, invoices
- `apps/notifications` — user notifications
- `apps/chat` — chat rooms and websocket messaging

This is a good pattern for backend engineers because it keeps domain logic isolated and makes the system easier to reason about.

### What to look for in each app

Every app tends to have:

- `models.py` — business data structure and relationships
- `views.py` — page-based controllers for user-facing pages
- `urls.py` — routing for that domain
- `serializers.py` — API data translation
- `api_views.py` — REST endpoints and permissions
- `admin.py` — admin surface registration

This is a solid template for building future apps.

---

## 3. Custom User Model and Profile Strategy

`apps/accounts/models.py` contains the most important design decision: a custom `User` model.

### Key points

- `User` extends `AbstractUser` and keeps email unique.
- `USERNAME_FIELD = 'email'` makes email the login field.
- `REQUIRED_FIELDS` still includes username and names.
- `User` stores common fields: role, avatar, bio, verification flags, phone, and timestamps.

### Role-specific profiles

Instead of stuffing everything into `User`, the project uses:

- `TeacherProfile` — verification workflow, rating, documents, subscription status
- `StudentProfile` — level, school, parent info, student ID

Why this is good:

- avoids bloated `User`
- makes profile data easier to validate and manage
- allows you to keep role-specific business rules separate

### How this helps you become a pro

This is a more maintainable pattern than one giant user table. Keep your core auth model light and push domain details into related models.

---

## 4. Authentication and Authorization Design

The project uses multiple auth mechanisms.

### 4.1 Standard Django auth

`apps/accounts/views/auth_views.py` shows traditional email/password login and session auth.

Good patterns here:

- `authenticate()` + `login()`
- `remember_me` controlling session expiry
- `messages` for user feedback
- `request.user.is_authenticated` guards in views

### 4.2 Email verification and password reset

The verification flow is lightweight:

- token generated with `secrets.token_urlsafe()`
- stored on the user record
- email sent with `send_mail()`
- token checked in `verify_email`

The password reset flow uses `PasswordResetToken`, again a simple separate model with `is_valid()`.

This is a good example of implementing your own auth workflows without relying entirely on Django's built-in password reset.

### 4.3 Social login with Google

The project integrates `social_django` in `elevate/settings/base.py` and `elevate/urls.py`.

Important files:

- `elevate/settings/base.py` for `AUTHENTICATION_BACKENDS` and social auth settings
- `apps/accounts/pipeline.py` for post-login pipeline actions
- login template uses `{% url 'social:begin' 'google-oauth2' %}`

The pipeline creates or updates the user profile after Google login, which is a nice way to keep social auth logic separate from the main login flow.

### 4.4 Role-based access control

Many APIs and views use `user.role` checks.

Examples:

- only teachers/admin can create courses, lessons, plans
- only students can apply for teacher enrollment
- serializers and viewsets filter querysets based on role

This is a simple but effective RBAC approach for a platform like this.

---

## 5. Advanced Model Design

The project contains many domain models. Here are advanced patterns to study.

### 5.1 Domain modeling hierarchy

`apps/courses/models.py` demonstrates a good hierarchy:

- `Subject`
- `Course` belongs to `Subject` and `Teacher`
- `Module` belongs to `Course`
- `Lesson` belongs to `Module`
- `LessonResource` belongs to `Lesson`
- `LessonProgress` tracks student completion

This is a clear example of how to model a curriculum structure.

### 5.2 Choice fields and status flows

Many models use `CHOICES` for clean status and type definitions:

- `Lesson.lesson_type`
- `Appointment.status`
- `TeacherProfile.status`
- `Subscription.status`
- `Notification.category`

This makes code more readable and easier to validate.

### 5.3 Custom save logic

Two examples:

- `Course.save()` generates a slug automatically.
- `StudentProfile.save()` generates a `student_id` if missing.

This is a good pattern when you need lightweight derived values or default identifiers.

### 5.4 Rich relations and constraints

The project uses:

- `ForeignKey` with `related_name`
- `OneToOneField` for profile relations
- `ManyToManyField` for chat room members
- `unique_together` for business uniqueness rules

This is the kind of relational modeling you should master as a backend engineer.

---

## 6. REST API Patterns and DRF Usage

This is a strong part of the project. It shows real-life DRF design.

### 6.1 Routers and ViewSets

`apps/accounts/urls/api.py` registers many resources with `DefaultRouter`.

Benefits:

- automatic URL generation
- consistent REST endpoints
- easier maintenance as APIs grow

### 6.2 ViewSet customizations

Review these patterns in `api_views.py` across apps:

- `get_queryset()` filters by current user role
- `get_serializer_class()` returns different serializers for list vs retrieve vs create
- `perform_create()` assigns `request.user` or other ownership fields
- custom route actions with `@action(detail=True)` like `approve`, `reject`, `cancel`, `mark_read`

This is DRF design at a professional level.

### 6.3 Serializer advanced features

Study `apps/courses/serializers.py` and `apps/assessments/serializers.py`.

Important techniques:

- nested serializers (`LessonSerializer` includes `resources`)
- computed fields with `SerializerMethodField`
- `source` to include related attributes like `teacher.get_full_name`
- dynamic serializer classes based on action
- write-only fields and nested create logic (see `SubmissionCreateSerializer`)

These patterns let your API return rich data while keeping control over writes.

### 6.4 Permissions and security

The project uses built-in permissions like `IsAuthenticated`, `IsAuthenticatedOrReadOnly`, and custom `IsOwnerOrReadOnly`.

Good practice:

- do not trust the client for access control
- always filter querysets by authenticated user
- validate ownership inside `perform_update` and custom actions

### 6.5 Read vs write models

A useful pattern here is separating serializers for list, detail, create, and update.

Example:

- `CourseListSerializer` is leaner for index pages
- `CourseDetailSerializer` includes nested modules and flags like `is_enrolled`
- `LessonSerializer` can include progress info for the current user

This is how you build efficient, user-aware APIs.

---

## 7. Real-Time and Background Systems

Elevate does more than HTTP.

### 7.1 Channels WebSockets

`elevate/asgi.py` routes websockets through `AuthMiddlewareStack`.

`apps/chat/consumers.py` defines an async consumer:

- `connect()` authenticates and joins a group
- `receive()` validates and saves chat messages
- `database_sync_to_async` bridges Django ORM calls from async code
- group sends broadcast messages to the chat room

Why this is valuable:

- it shows how to extend Django beyond request/response
- it shows event-driven server design
- it demonstrates async + ORM integration

### 7.2 Celery tasks

`apps/notifications/tasks.py` contains a shared Celery task for sending email.

Even though this task is simple, it shows how to move slow I/O out of the request path.

As a backend engineer, you want to learn how to use Celery for email, notifications, batch jobs, and scheduled work.

---

## 8. File and Template Architecture

The project mixes server-rendered pages with API endpoints.

### Template layout

Templates are organized by feature and use common layout files.

This is useful when you build dashboards and public pages in the same app.

### Forms vs serializers

The app uses Django forms for HTML views and DRF serializers for APIs.

This is the right separation: forms handle page POST requests, while serializers handle API JSON.

---

## 9. Common Backend Engineering Practices in Elevate

### 9.1 Separation of responsibilities

The project mostly separates:

- data shape (`models.py`)
- input validation (`forms.py`, `serializers.py`)
- request handling (`views.py`, `api_views.py`)
- routing (`urls.py`)
- config (`settings/base.py`)

This separation is foundational for maintainable backends.

### 9.2 Using environment configuration

`decouple.config()` loads sensitive values from the environment.

This is critical for production deployments.

### 9.3 Guarding business operations

The code uses permission checks in viewsets rather than trusting client input.

Examples:

- only course owners can edit their course
- only teachers/admins can approve appointments or enrollments
- only room creators can add chat members

### 9.4 Reusing query logic

`get_queryset()` is the main place where access control and filtering happen.

This is good because it centralizes data visibility rules.

### 9.5 Handling user-specific derived fields

The serializers show how to compute user-specific fields, such as:

- `LessonDetailSerializer.get_progress`
- `CourseDetailSerializer.get_is_enrolled`
- `AssessmentDetailSerializer.get_student_submission`

These make the API return ready-to-use UI state.

---

## 10. What to Learn Next from Elevate

If you want to become a backend pro, use this project to study these advanced topics:

### 10.1 Design APIs around user roles

Check how querysets and actions change based on `user.role`. This is a pattern you will use in every platform with teachers/students/admins.

### 10.2 Learn DRF beyond the basics

Study the use of:

- `@action`
- `perform_create()` and `perform_update()`
- multiple serializer classes per viewset
- nested serializer relationships
- read-only vs write-only fields

### 10.3 Asynchronous Django

Read `apps/chat/consumers.py` and `elevate/asgi.py`.

Understanding how async consumers work is a major step beyond the standard Django request lifecycle.

### 10.4 Background processing

Learn how Celery tasks separate asynchronous work from immediate user requests.

Even simple examples like sending a welcome email teach you how to scale tasks.

### 10.5 Clean model design

Explore the model relationships again and ask:

- which fields really belong on `User`?
- when should I create an extra profile table?
- how do I keep `related_name` names consistent?

### 10.6 Testing and reliability

The project currently does not include tests in the same files we reviewed, but the architecture is testable.

Important areas to add tests:

- auth workflows and social login pipeline
- DRF viewset permissions and endpoints
- WebSocket consumer logic
- models with custom `save()` and token validation
- email and task handling

---

## 11. Suggested Improvements for Elevate

As someone leveling up, these are the next changes I would consider:

### 11.1 Move business logic into services

Some views and serializers still contain logic that could be extracted into reusable service functions or domain classes.

For example:

- enrollment approval logic
- subscription expiry handling
- chat room membership rules

### 11.2 Add explicit validation classes

The project relies on `clean()` in forms and serializers in some places, but custom validators will make the rules clearer.

### 11.3 Use more DRF permissions classes

A custom permission class for each major role pattern would be cleaner than checking `user.role` in every view.

### 11.4 Improve API pagination

Most viewsets return full querysets. For production, add pagination to avoid large payloads.

### 11.5 Add caching on landing pages and subject lists

`landing_home` could benefit from cached counts and featured teacher queries.

### 11.6 Strengthen social auth error handling

Enable `SOCIAL_AUTH_RAISE_EXCEPTIONS` carefully in development and log pipeline failures.

### 11.7 Refine websocket auth

The chat consumer closes unauthenticated connections, which is good. Consider more robust token or session handling if the frontend needs to connect from other origins.

---

## 12. Practical File Map for Deep Study

If you want to read the project quickly, start here:

1. `elevate/settings/base.py` — overall architecture and auth config
2. `apps/accounts/models.py` — custom user and profile design
3. `apps/accounts/views/auth_views.py` — auth flows, registration, email verification
4. `apps/accounts/pipeline.py` — social auth pipeline logic
5. `apps/accounts/urls/api.py` — API routing patterns
6. `apps/courses/serializers.py` — advanced DRF data shaping
7. `apps/courses/api_views.py` — role-aware API behavior
8. `apps/chat/consumers.py` + `elevate/asgi.py` — real-time architecture
9. `apps/assessments/serializers.py` + `apps/assessments/api_views.py` — nested serializer patterns and grading workflows
10. `apps/billing/api_views.py` — subscription lifecycle rules

This is the fast path to the most valuable backend design lessons.

---

## 13. Final Advice

Elevate is a good project for the next stage of your Django journey because it combines:

- solid domain modeling
- real auth workflows
- mixed UI + API architecture
- role-based access control
- async and background work

To become a backend engineer, use this project as your reference and keep asking:

- what belongs in the model vs view vs serializer?
- where should business logic live?
- how does each request turn into a response?
- how do I keep data access secure?

The path to pro-level backend development is not only reading code, but also refactoring the patterns you see here into cleaner, more reusable abstractions.
