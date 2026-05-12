from django.contrib import admin
from .models import SubscriptionPlan, Subscription, Transaction, Invoice

admin.site.register(SubscriptionPlan)
admin.site.register(Subscription)
admin.site.register(Transaction)
admin.site.register(Invoice)
