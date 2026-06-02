from rest_framework import viewsets, status, permissions, generics, views
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.utils.translation import gettext_lazy as _
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.core.mail import send_mail
from django.template.loader import render_to_string
import uuid

from apps.accounts.models import (
    User, TeacherProfile, StudentProfile, Enrollment,
    Announcement, ContactMessage, PasswordResetToken
)
from apps.accounts.serializers import (
    UserSerializer, UserDetailSerializer, TeacherProfileSerializer,
    StudentProfileSerializer, EnrollmentSerializer, AnnouncementSerializer,
    ContactMessageSerializer, AuthTokenSerializer, ChangePasswordSerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer,
    UserRegistrationSerializer
)


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Custom permission to only allow users to edit their own objects."""
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.id == request.user.id or obj == request.user


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for User model"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return UserDetailSerializer
        elif self.action == 'register':
            return UserRegistrationSerializer
        return self.serializer_class

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current authenticated user"""
        serializer = UserDetailSerializer(request.user, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        """Update current user profile"""
        user = request.user
        serializer = UserSerializer(
            user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            # Optionally invalidate all tokens
            Token.objects.filter(user=user).delete()
            return Response({'detail': _('Password changed successfully.')})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TeacherProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for TeacherProfile model"""
    queryset = TeacherProfile.objects.all()
    serializer_class = TeacherProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'user_id'

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return TeacherProfile.objects.all()
        elif user.role == 'teacher':
            return TeacherProfile.objects.filter(user=user)
        return TeacherProfile.objects.filter(status='verified')

    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """Get current teacher profile"""
        try:
            profile = request.user.teacher_profile
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except:
            return Response(
                {'detail': _('Teacher profile not found.')},
                status=status.HTTP_404_NOT_FOUND
            )


class StudentProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for StudentProfile model"""
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'user_id'

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return StudentProfile.objects.all()
        elif user.role == 'student':
            return StudentProfile.objects.filter(user=user)
        return StudentProfile.objects.none()

    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """Get current student profile"""
        try:
            profile = request.user.student_profile
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except:
            return Response(
                {'detail': _('Student profile not found.')},
                status=status.HTTP_404_NOT_FOUND
            )


class EnrollmentViewSet(viewsets.ModelViewSet):
    """ViewSet for Enrollment model"""
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student':
            return Enrollment.objects.filter(student=user)
        elif user.role == 'teacher':
            return Enrollment.objects.filter(teacher=user)
        elif user.role == 'admin':
            return Enrollment.objects.all()
        return Enrollment.objects.none()

    def create(self, request, *args, **kwargs):
        """Request enrollment as student"""
        request.data['student'] = request.user.id
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def approve(self, request, pk=None):
        """Approve enrollment request"""
        enrollment = self.get_object()
        if request.user != enrollment.teacher and request.user.role != 'admin':
            return Response(
                {'detail': _('Permission denied.')},
                status=status.HTTP_403_FORBIDDEN
            )
        enrollment.status = 'approved'
        enrollment.save()
        return Response(EnrollmentSerializer(enrollment).data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reject(self, request, pk=None):
        """Reject enrollment request"""
        enrollment = self.get_object()
        if request.user != enrollment.teacher and request.user.role != 'admin':
            return Response(
                {'detail': _('Permission denied.')},
                status=status.HTTP_403_FORBIDDEN
            )
        enrollment.status = 'rejected'
        enrollment.rejection_reason = request.data.get('reason', '')
        enrollment.save()
        return Response(EnrollmentSerializer(enrollment).data)


class AnnouncementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Announcement model (read-only for students)"""
    queryset = Announcement.objects.filter(is_active=True)
    serializer_class = AnnouncementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = Announcement.objects.filter(is_active=True)

        if user.role == 'admin':
            return Announcement.objects.all()
        elif user.role == 'teacher':
            queryset = queryset.filter(target__in=['all', 'teachers'])
        elif user.role == 'student':
            queryset = queryset.filter(target__in=['all', 'students'])
        elif user.role == 'parent':
            queryset = queryset.filter(target__in=['all', 'parents'])

        return queryset.order_by('-created_at')

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def create_announcement(self, request):
        """Create a new announcement (admin only)"""
        serializer = AnnouncementSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ContactMessageViewSet(viewsets.ModelViewSet):
    """ViewSet for ContactMessage model"""
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer

    def get_permissions(self):
        if self.action in ['create']:
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

    def create(self, request, *args, **kwargs):
        """Create a new contact message (public)"""
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def reply(self, request, pk=None):
        """Reply to contact message"""
        message = self.get_object()
        admin_reply = request.data.get('reply', '')
        if admin_reply:
            message.admin_reply = admin_reply
            message.status = 'replied'
            message.save()

            # Send reply email
            try:
                send_mail(
                    subject=f'Re: {message.subject}',
                    message=admin_reply,
                    from_email='noreply@elevate.com',
                    recipient_list=[message.email],
                    fail_silently=True
                )
            except:
                pass

        return Response(ContactMessageSerializer(message).data)


class AuthTokenView(generics.GenericAPIView):
    """View for obtaining authentication token"""
    serializer_class = AuthTokenSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        """Authenticate user and return token"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserDetailSerializer(user, context={'request': request}).data
        })


class PasswordResetRequestView(generics.GenericAPIView):
    """View for requesting password reset"""
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        """Request password reset"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']

        try:
            user = User.objects.get(email=email)
            # Create password reset token
            token = PasswordResetToken.objects.create(
                user=user,
                token=str(uuid.uuid4())
            )

            # Send email with reset link
            reset_link = f"{request.build_absolute_uri('/')}/api/auth/password-reset/{token.token}/"
            try:
                send_mail(
                    subject='Password Reset Request',
                    message=f'Click here to reset your password: {reset_link}',
                    from_email='noreply@elevate.com',
                    recipient_list=[email],
                    fail_silently=True
                )
            except:
                pass

            return Response({
                'detail': _('Password reset link sent to your email.')
            })
        except User.DoesNotExist:
            return Response(
                {'detail': _('User not found.')},
                status=status.HTTP_404_NOT_FOUND
            )


class PasswordResetConfirmView(generics.GenericAPIView):
    """View for confirming password reset"""
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        """Confirm password reset"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            token_obj = PasswordResetToken.objects.get(
                token=serializer.validated_data['token'],
                is_used=False
            )
            user = token_obj.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()

            # Mark token as used
            token_obj.is_used = True
            token_obj.save()

            return Response({
                'detail': _('Password reset successfully.')
            })
        except PasswordResetToken.DoesNotExist:
            return Response(
                {'detail': _('Invalid or expired token.')},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserRegistrationView(generics.CreateAPIView):
    """View for user registration"""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        user_id = response.data.get('id')
        if user_id:
            # Automatically generate token
            user = User.objects.get(id=user_id)
            token, _ = Token.objects.get_or_create(user=user)
            response.data['token'] = token.key
        return response
