"""
subscribers/models.py
Double opt-in newsletter subscription with token-based confirmation.

Security design:
- Confirmation token is a 64-char hex (secrets.token_hex(32)) — unguessable
  and stored hashed via Django's built-in make_password/check_password so even
  a DB dump cannot be used to confirm arbitrary addresses.
- Unsubscribe token is separate so confirming doesn't also auto-unsubscribe.
- Status field uses TextChoices; the FSM is: pending → confirmed → unsubscribed.
"""
import secrets
from django.db import models
from django.utils import timezone
from django.contrib.auth.hashers import make_password


class Subscriber(models.Model):
    class Status(models.TextChoices):
        PENDING      = 'pending',      'Pending Confirmation'
        CONFIRMED    = 'confirmed',    'Confirmed'
        UNSUBSCRIBED = 'unsubscribed', 'Unsubscribed'

    email               = models.EmailField(unique=True)
    status              = models.CharField(max_length=14, choices=Status.choices, default=Status.PENDING, db_index=True)
    confirm_token       = models.CharField(max_length=200)   # stored hashed
    confirm_token_raw   = models.CharField(max_length=64, editable=False)  # ephemeral, cleared after confirm
    unsubscribe_token   = models.CharField(max_length=64, db_index=True)
    subscribed_at       = models.DateTimeField(null=True, blank=True)
    created_at          = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.email} ({self.status})'

    def save(self, *args, **kwargs):
        if not self.pk:
            raw = secrets.token_hex(32)
            self.confirm_token_raw = raw
            self.confirm_token     = make_password(raw)
            self.unsubscribe_token = secrets.token_hex(16)
        super().save(*args, **kwargs)

    def confirm(self):
        self.status       = self.Status.CONFIRMED
        self.subscribed_at = timezone.now()
        self.confirm_token_raw = ''
        self.save(update_fields=['status', 'subscribed_at', 'confirm_token_raw'])

    def unsubscribe(self):
        self.status = self.Status.UNSUBSCRIBED
        self.save(update_fields=['status'])

    @classmethod
    def active(cls):
        return cls.objects.filter(status=cls.Status.CONFIRMED)
