from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from apps.billing.models import SubscriptionPlan, Subscription, Transaction
from apps.billing.serializers import (
    SubscriptionPlanSerializer, SubscriptionListSerializer,
    SubscriptionDetailSerializer, SubscriptionCreateSerializer,
    SubscriptionCancelSerializer, TransactionListSerializer,
    TransactionDetailSerializer, TransactionInitiateSerializer
)


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.AllowAny]


class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.select_related('user', 'plan').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return SubscriptionCreateSerializer
        if self.action in ['retrieve']:
            return SubscriptionDetailSerializer
        return SubscriptionListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Subscription.objects.all()
        return Subscription.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        subscription = self.get_object()
        if request.user != subscription.user and request.user.role != 'admin':
            raise PermissionDenied('Only the subscription owner or admin can cancel this subscription.')
        serializer = SubscriptionCancelSerializer(subscription, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SubscriptionDetailSerializer(subscription).data)


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.select_related('user', 'subscription').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return TransactionInitiateSerializer
        if self.action in ['retrieve']:
            return TransactionDetailSerializer
        return TransactionListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Transaction.objects.all()
        return Transaction.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
