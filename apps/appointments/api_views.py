from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from apps.appointments.models import Appointment, TeacherAvailability
from apps.appointments.serializers import (
    AppointmentListSerializer, AppointmentDetailSerializer,
    AppointmentCreateSerializer, AppointmentApproveSerializer,
    AppointmentRejectSerializer, AppointmentCancelSerializer,
    TeacherAvailabilitySerializer
)


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.select_related('student', 'teacher').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return AppointmentCreateSerializer
        if self.action in ['retrieve']:
            return AppointmentDetailSerializer
        return AppointmentListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Appointment.objects.all()
        if user.role == 'teacher':
            return Appointment.objects.filter(teacher=user)
        return Appointment.objects.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        appointment = self.get_object()
        if request.user != appointment.teacher and request.user.role != 'admin':
            raise PermissionDenied('Only the assigned teacher or admin can approve this appointment.')
        serializer = AppointmentApproveSerializer(appointment, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AppointmentDetailSerializer(appointment).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        appointment = self.get_object()
        if request.user != appointment.teacher and request.user.role != 'admin':
            raise PermissionDenied('Only the assigned teacher or admin can reject this appointment.')
        serializer = AppointmentRejectSerializer(appointment, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AppointmentDetailSerializer(appointment).data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        appointment = self.get_object()
        if request.user != appointment.student and request.user != appointment.teacher and request.user.role != 'admin':
            raise PermissionDenied('Only the student, teacher, or admin can cancel this appointment.')
        serializer = AppointmentCancelSerializer(appointment, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AppointmentDetailSerializer(appointment).data)


class TeacherAvailabilityViewSet(viewsets.ModelViewSet):
    queryset = TeacherAvailability.objects.select_related('teacher').all()
    serializer_class = TeacherAvailabilitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return TeacherAvailability.objects.all()
        return TeacherAvailability.objects.filter(teacher=user)

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)
