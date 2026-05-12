from django.db import models
from django.conf import settings


class Notification(models.Model):
    TYPE_CHOICES = [
        ('info', 'Info'), ('success', 'Success'),
        ('warning', 'Warning'), ('error', 'Error'),
    ]
    CATEGORY_CHOICES = [
        ('enrollment', 'Enrollment'), ('lesson', 'Lesson'),
        ('assignment', 'Assignment'), ('appointment', 'Appointment'),
        ('billing', 'Billing'), ('system', 'System'),
        ('message', 'Message'), ('announcement', 'Announcement'),
    ]

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='info')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='system')
    is_read = models.BooleanField(default=False)
    action_url = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient.get_full_name()} — {self.title}"

    @classmethod
    def create(cls, recipient, title, message, notification_type='info', category='system', action_url=''):
        return cls.objects.create(
            recipient=recipient, title=title, message=message,
            notification_type=notification_type, category=category, action_url=action_url
        )
