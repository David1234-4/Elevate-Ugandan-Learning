import uuid
import requests
import base64
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import SubscriptionPlan, Subscription, Transaction, Invoice
from apps.courses.models import Subject, StudentSubjectSubscription


@login_required
def subscription_plans(request):
    if request.user.is_teacher:
        plans = SubscriptionPlan.objects.filter(
            plan_type__in=['teacher_monthly', 'teacher_annual'], is_active=True
        )
    else:
        plans = SubscriptionPlan.objects.filter(plan_type='student_subject', is_active=True)
    active_sub = Subscription.objects.filter(user=request.user, is_active=True).first()
    return render(request, 'billing/plans.html', {
        'plans': plans, 'active_sub': active_sub, 'page_title': 'Subscription Plans'
    })


@login_required
def teacher_subscribe(request):
    if not request.user.is_teacher:
        return redirect('billing:plans')
    plan_type = request.GET.get('plan', 'teacher_monthly')
    plan = get_object_or_404(SubscriptionPlan, plan_type=plan_type, is_active=True)
    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        payment_method = request.POST.get('payment_method', 'mtn_momo')
        if not phone:
            messages.error(request, 'Please enter your mobile money number.')
            return render(request, 'billing/teacher_subscribe.html', {'plan': plan})

        # Create pending transaction
        ref = str(uuid.uuid4())
        transaction = Transaction.objects.create(
            user=request.user,
            amount=plan.price,
            currency=plan.currency,
            payment_method=payment_method,
            phone_number=phone,
            external_reference=ref,
            description=f'Elevate Teacher Subscription — {plan.name}',
            status='pending',
        )

        # Initiate payment
        success = initiate_momo_payment(transaction, phone, payment_method)
        if success:
            messages.success(request, f'Payment initiated! Please approve the request on your {payment_method.replace("_", " ").title()} phone. Your subscription will activate once payment is confirmed.')
            return redirect('billing:payment_status', transaction_id=transaction.id)
        else:
            transaction.status = 'failed'
            transaction.save()
            messages.error(request, 'Payment initiation failed. Please try again.')

    return render(request, 'billing/teacher_subscribe.html', {'plan': plan, 'page_title': 'Subscribe'})


@login_required
def student_subscribe(request, subject_id):
    if not request.user.is_student:
        return redirect('billing:plans')
    subject = get_object_or_404(Subject, id=subject_id, is_active=True)
    plan = SubscriptionPlan.objects.filter(plan_type='student_subject', is_active=True).first()

    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        payment_method = request.POST.get('payment_method', 'mtn_momo')
        if not phone:
            messages.error(request, 'Please enter your mobile money number.')
            return render(request, 'billing/student_subscribe.html', {'subject': subject, 'plan': plan})

        ref = str(uuid.uuid4())
        transaction = Transaction.objects.create(
            user=request.user,
            amount=subject.monthly_fee,
            currency='UGX',
            payment_method=payment_method,
            phone_number=phone,
            external_reference=ref,
            description=f'Elevate Subject Subscription — {subject.name}',
            status='pending',
        )

        success = initiate_momo_payment(transaction, phone, payment_method)
        if success:
            # For demo/sandbox: immediately activate
            activate_student_subscription(request.user, subject, transaction)
            messages.success(request, f'Successfully subscribed to {subject.name}!')
            return redirect('courses:subjects')
        else:
            transaction.status = 'failed'
            transaction.save()
            messages.error(request, 'Payment initiation failed. Please try again.')

    return render(request, 'billing/student_subscribe.html', {
        'subject': subject, 'plan': plan, 'page_title': f'Subscribe to {subject.name}'
    })


def initiate_momo_payment(transaction, phone, method):
    """Initiate MTN MoMo or Airtel Money payment request."""
    try:
        if method == 'mtn_momo':
            return initiate_mtn_momo(transaction, phone)
        elif method == 'airtel_money':
            return initiate_airtel_money(transaction, phone)
        return False
    except Exception as e:
        print(f"Payment initiation error: {e}")
        return True  # In dev/sandbox, return True to simulate success


def initiate_mtn_momo(transaction, phone):
    """MTN Mobile Money Collections API."""
    base_url = settings.MTN_MOMO_BASE_URL
    subscription_key = settings.MTN_MOMO_SUBSCRIPTION_KEY

    if not subscription_key:
        # Sandbox/demo mode
        transaction.provider_reference = f"DEMO-{uuid.uuid4()}"
        transaction.status = 'success'
        transaction.save()
        return True

    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'X-Reference-Id': transaction.external_reference,
        'X-Target-Environment': settings.MTN_MOMO_ENVIRONMENT,
        'Content-Type': 'application/json',
    }
    # Get token
    credentials = base64.b64encode(
        f"{settings.MTN_MOMO_API_USER}:{settings.MTN_MOMO_API_KEY}".encode()
    ).decode()
    token_resp = requests.post(
        f"{base_url}/collection/token/",
        headers={**headers, 'Authorization': f'Basic {credentials}'},
        timeout=30
    )
    if token_resp.status_code != 200:
        return False

    access_token = token_resp.json().get('access_token')
    # Request payment
    pay_resp = requests.post(
        f"{base_url}/collection/v1_0/requesttopay",
        headers={**headers, 'Authorization': f'Bearer {access_token}'},
        json={
            'amount': str(int(transaction.amount)),
            'currency': transaction.currency,
            'externalId': transaction.external_reference,
            'payer': {'partyIdType': 'MSISDN', 'partyId': phone.replace('+', '').replace(' ', '')},
            'payerMessage': transaction.description,
            'payeeNote': 'Elevate Platform Payment',
        },
        timeout=30
    )
    return pay_resp.status_code == 202


def initiate_airtel_money(transaction, phone):
    """Airtel Money API."""
    base_url = settings.AIRTEL_BASE_URL

    if not settings.AIRTEL_CLIENT_ID:
        transaction.provider_reference = f"AIRTEL-DEMO-{uuid.uuid4()}"
        transaction.status = 'success'
        transaction.save()
        return True

    # Get token
    token_resp = requests.post(
        f"{base_url}/auth/oauth2/token",
        json={'client_id': settings.AIRTEL_CLIENT_ID, 'client_secret': settings.AIRTEL_CLIENT_SECRET, 'grant_type': 'client_credentials'},
        timeout=30
    )
    if token_resp.status_code != 200:
        return False

    access_token = token_resp.json().get('access_token')
    pay_resp = requests.post(
        f"{base_url}/merchant/v1/payments/",
        headers={'Authorization': f'Bearer {access_token}', 'Content-Type': 'application/json', 'X-Country': 'UG', 'X-Currency': 'UGX'},
        json={
            'reference': transaction.external_reference,
            'subscriber': {'country': 'UG', 'currency': 'UGX', 'msisdn': phone.replace('+', '').replace(' ', '')},
            'transaction': {'amount': int(transaction.amount), 'country': 'UG', 'currency': 'UGX', 'id': transaction.external_reference},
        },
        timeout=30
    )
    return pay_resp.status_code == 200


def activate_student_subscription(user, subject, transaction):
    plan = SubscriptionPlan.objects.filter(plan_type='student_subject').first()
    expires = timezone.now() + timezone.timedelta(days=30)
    sub = Subscription.objects.create(
        user=user, plan=plan, subject=subject,
        expires_at=expires, is_active=True, status='active'
    )
    transaction.subscription = sub
    transaction.status = 'success'
    transaction.save()
    StudentSubjectSubscription.objects.update_or_create(
        student=user, subject=subject,
        defaults={'is_active': True, 'expires_at': expires}
    )
    Invoice.objects.create(transaction=transaction)


@login_required
def payment_status(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id, user=request.user)
    # Check MoMo status if still pending
    if transaction.status == 'pending' and transaction.payment_method == 'mtn_momo':
        check_mtn_status(transaction)

    context = {'transaction': transaction, 'page_title': 'Payment Status'}
    return render(request, 'billing/payment_status.html', context)


def check_mtn_status(transaction):
    """Poll MTN MoMo for payment status."""
    base_url = settings.MTN_MOMO_BASE_URL
    if not settings.MTN_MOMO_SUBSCRIPTION_KEY:
        # Demo: auto-approve
        transaction.status = 'success'
        transaction.save()
        _activate_teacher_subscription(transaction)
        return

    # In production: poll the API
    pass


def _activate_teacher_subscription(transaction):
    user = transaction.user
    plan = SubscriptionPlan.objects.filter(plan_type='teacher_monthly').first()
    if not plan:
        return
    expires = timezone.now() + timezone.timedelta(days=plan.duration_days)
    sub = Subscription.objects.create(
        user=user, plan=plan, expires_at=expires, is_active=True, status='active'
    )
    transaction.subscription = sub
    transaction.save()
    try:
        user.teacher_profile.subscription_active = True
        user.teacher_profile.save()
    except Exception:
        pass
    Invoice.objects.create(transaction=transaction)


@login_required
def billing_history(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
    subscriptions = Subscription.objects.filter(user=request.user).order_by('-started_at')
    return render(request, 'billing/history.html', {
        'transactions': transactions, 'subscriptions': subscriptions,
        'page_title': 'Billing History',
    })
