from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView, TokenVerifyView
)

from apps.accounts.api_views import (
    UserViewSet, TeacherProfileViewSet, StudentProfileViewSet,
    EnrollmentViewSet, AnnouncementViewSet, ContactMessageViewSet,
    AuthTokenView, PasswordResetRequestView, PasswordResetConfirmView,
    UserRegistrationView
)
from apps.courses.api_views import (
    SubjectViewSet, CourseViewSet, ModuleViewSet, LessonViewSet,
    LessonResourceViewSet, LessonProgressViewSet,
    StudentSubjectSubscriptionViewSet, LessonPlanViewSet
)
from apps.assessments.api_views import (
    AssessmentViewSet, QuestionViewSet, ChoiceViewSet,
    SubmissionViewSet, QuizAnswerViewSet
)
from apps.appointments.api_views import (
    AppointmentViewSet, TeacherAvailabilityViewSet
)
from apps.billing.api_views import (
    SubscriptionPlanViewSet, SubscriptionViewSet, TransactionViewSet
)
from apps.notifications.api_views import NotificationViewSet
from apps.chat.api_views import ChatRoomViewSet, MessageViewSet

app_name = 'api'
router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'teachers', TeacherProfileViewSet, basename='teacher')
router.register(r'students', StudentProfileViewSet, basename='student')
router.register(r'enrollments', EnrollmentViewSet, basename='enrollment')
router.register(r'announcements', AnnouncementViewSet, basename='announcement')
router.register(r'contact-messages', ContactMessageViewSet, basename='contactmessage')

router.register(r'subjects', SubjectViewSet, basename='subject')
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'modules', ModuleViewSet, basename='module')
router.register(r'lessons', LessonViewSet, basename='lesson')
router.register(r'lesson-resources', LessonResourceViewSet, basename='lessonresource')
router.register(r'lesson-progress', LessonProgressViewSet, basename='lessonprogress')
router.register(r'subject-subscriptions', StudentSubjectSubscriptionViewSet, basename='subjectsubscription')
router.register(r'lesson-plans', LessonPlanViewSet, basename='lessonplan')

router.register(r'assessments', AssessmentViewSet, basename='assessment')
router.register(r'questions', QuestionViewSet, basename='question')
router.register(r'choices', ChoiceViewSet, basename='choice')
router.register(r'submissions', SubmissionViewSet, basename='submission')
router.register(r'quiz-answers', QuizAnswerViewSet, basename='quizanswer')

router.register(r'appointments', AppointmentViewSet, basename='appointment')
router.register(r'availability', TeacherAvailabilityViewSet, basename='availability')

router.register(r'subscription-plans', SubscriptionPlanViewSet, basename='subscriptionplan')
router.register(r'subscriptions', SubscriptionViewSet, basename='subscription')
router.register(r'transactions', TransactionViewSet, basename='transaction')

router.register(r'notifications', NotificationViewSet, basename='notification')

router.register(r'chat-rooms', ChatRoomViewSet, basename='chatroom')
router.register(r'messages', MessageViewSet, basename='message')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', AuthTokenView.as_view(), name='api_auth_token'),
    path('auth/jwt/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/jwt/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/jwt/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('auth/password-reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    path('auth/password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('auth/register/', UserRegistrationView.as_view(), name='register'),
]
