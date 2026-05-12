"""
Seed the database with initial data for Elevate Platform.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the database with initial Elevate platform data'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🚀 Seeding Elevate Platform Data...\n'))

        self._create_subjects()
        self._create_subscription_plans()
        self._create_admin()
        self._create_teachers()
        self._create_students()

        self.stdout.write(self.style.SUCCESS('\n✅ Database seeded successfully!\n'))
        self.stdout.write('  Admin: admin@elevate.co.ug / Admin@1234')
        self.stdout.write('  Teacher: teacher@elevate.co.ug / Teacher@1234')
        self.stdout.write('  Student: student@elevate.co.ug / Student@1234\n')

    def _create_subjects(self):
        from apps.courses.models import Subject
        subjects = [
            {'name': 'Mathematics', 'code': 'MATH', 'icon': 'calculator', 'color': '#1a56db', 'monthly_fee': 20000},
            {'name': 'Physics', 'code': 'PHY', 'icon': 'lightning', 'color': '#7c3aed', 'monthly_fee': 20000},
            {'name': 'Chemistry', 'code': 'CHEM', 'icon': 'droplet', 'color': '#059669', 'monthly_fee': 20000},
            {'name': 'Biology', 'code': 'BIO', 'icon': 'tree', 'color': '#16a34a', 'monthly_fee': 20000},
            {'name': 'English Language', 'code': 'ENG', 'icon': 'book', 'color': '#dc2626', 'monthly_fee': 15000},
            {'name': 'History', 'code': 'HIST', 'icon': 'clock-history', 'color': '#d97706', 'monthly_fee': 15000},
            {'name': 'Geography', 'code': 'GEO', 'icon': 'globe', 'color': '#0891b2', 'monthly_fee': 15000},
            {'name': 'Computer Science', 'code': 'CS', 'icon': 'code-slash', 'color': '#4f46e5', 'monthly_fee': 25000},
            {'name': 'Economics', 'code': 'ECON', 'icon': 'graph-up', 'color': '#b45309', 'monthly_fee': 20000},
            {'name': 'Agriculture', 'code': 'AGRI', 'icon': 'flower1', 'color': '#65a30d', 'monthly_fee': 15000},
        ]
        for s in subjects:
            Subject.objects.get_or_create(code=s['code'], defaults=s)
        self.stdout.write(f'  ✓ Created {len(subjects)} subjects')

    def _create_subscription_plans(self):
        from apps.billing.models import SubscriptionPlan
        plans = [
            {
                'name': 'Teacher Monthly Plan', 'plan_type': 'teacher_monthly',
                'price': 50000, 'currency': 'UGX', 'duration_days': 30,
                'description': 'Monthly subscription for teachers. Full access to all teaching tools.',
                'features': [
                    'Create unlimited courses', 'Conduct live video lessons',
                    'Upload resources and materials', 'Create assessments & quizzes',
                    'Manage student enrollments', 'Priority support',
                ],
            },
            {
                'name': 'Teacher Annual Plan', 'plan_type': 'teacher_annual',
                'price': 500000, 'currency': 'UGX', 'duration_days': 365,
                'description': 'Save 17% with annual billing. Best value for dedicated teachers.',
                'features': [
                    'Everything in Monthly', 'Save UGX 100,000 per year',
                    'Featured teacher listing', 'Advanced analytics dashboard',
                    'Certificate of partnership', 'Dedicated account manager',
                ],
            },
            {
                'name': 'Subject Subscription', 'plan_type': 'student_subject',
                'price': 20000, 'currency': 'UGX', 'duration_days': 30,
                'description': 'Subscribe to individual subjects. Pay only for what you need.',
                'features': [
                    'Full course access for subject', 'Attend live lessons',
                    'Download resources', 'Submit assignments',
                    'Chat with classmates', 'Book teacher consultations',
                ],
            },
        ]
        for p in plans:
            SubscriptionPlan.objects.get_or_create(plan_type=p['plan_type'], defaults=p)
        self.stdout.write(f'  ✓ Created {len(plans)} subscription plans')

    def _create_admin(self):
        if not User.objects.filter(email='admin@elevate.co.ug').exists():
            user = User.objects.create_superuser(
                username='admin', email='admin@elevate.co.ug',
                password='Admin@1234', first_name='Platform', last_name='Admin',
                role='admin', is_verified=True, email_verified=True,
            )
            self.stdout.write('  ✓ Created admin user')
        else:
            self.stdout.write('  – Admin user already exists')

    def _create_teachers(self):
        from apps.accounts.models import TeacherProfile
        from apps.courses.models import Subject, Course, Module, Lesson

        if not User.objects.filter(email='teacher@elevate.co.ug').exists():
            teacher = User.objects.create_user(
                username='teacher1', email='teacher@elevate.co.ug',
                password='Teacher@1234', first_name='Sarah', last_name='Nakato',
                role='teacher', is_verified=True, email_verified=True,
                phone='+256701234567', bio='Experienced Mathematics and Physics teacher with 8 years of teaching experience.',
                district='Kampala',
            )
            tp = TeacherProfile.objects.create(
                user=teacher, status='verified', qualification='masters',
                specialization='Mathematics & Physics', institution='Makerere University',
                years_experience=8, rating=4.8, total_students=45,
                cover_letter='I am passionate about making mathematics accessible to all students.',
                verified_at=timezone.now(), subscription_active=True,
            )
            # Create sample course
            math_subject = Subject.objects.filter(code='MATH').first()
            if math_subject:
                course = Course.objects.create(
                    teacher=teacher, subject=math_subject,
                    title='Advanced Mathematics — UCE Preparation',
                    description='A comprehensive mathematics course covering all UCE topics including algebra, calculus, and geometry.',
                    level='advanced', is_published=True, total_lessons=12, enrolled_count=23,
                )
                module = Module.objects.create(course=course, title='Algebra Fundamentals', order=1)
                Lesson.objects.create(
                    module=module, title='Introduction to Quadratic Equations',
                    lesson_type='video', status='published',
                    video_url='https://www.youtube.com/watch?v=dQw4w9WgXcQ',
                    duration_minutes=45, order=1, is_free_preview=True,
                    description='Learn the basics of quadratic equations and how to solve them.',
                )
                Lesson.objects.create(
                    module=module, title='Live Session — Problem Solving',
                    lesson_type='video_live', status='published',
                    duration_minutes=60, order=2,
                    scheduled_at=timezone.now() + timedelta(days=2),
                    meeting_link='https://meet.google.com/example',
                    description='Interactive live session where we solve past paper questions together.',
                )
            self.stdout.write('  ✓ Created sample teacher with course')
        else:
            self.stdout.write('  – Teacher user already exists')

    def _create_students(self):
        from apps.accounts.models import StudentProfile

        if not User.objects.filter(email='student@elevate.co.ug').exists():
            student = User.objects.create_user(
                username='student1', email='student@elevate.co.ug',
                password='Student@1234', first_name='David', last_name='Ochieng',
                role='student', is_verified=True, email_verified=True,
                phone='+256702345678', district='Wakiso',
            )
            StudentProfile.objects.create(
                user=student, level='s4', school='Kampala College',
                parent_name='Grace Ochieng', parent_phone='+256703456789',
            )
            self.stdout.write('  ✓ Created sample student')
        else:
            self.stdout.write('  – Student user already exists')
