from django.contrib import admin
from .models import Subscriber

@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display  = ['email', 'status', 'subscribed_at', 'created_at']
    list_filter   = ['status']
    search_fields = ['email']
    readonly_fields = ['confirm_token', 'unsubscribe_token', 'created_at', 'subscribed_at']
    ordering = ['-created_at']
    list_per_page = 50
    actions = ['export_confirmed_emails']

    @admin.action(description='Export confirmed subscriber emails (console)')
    def export_confirmed_emails(self, request, queryset):
        emails = list(queryset.filter(status=Subscriber.Status.CONFIRMED).values_list('email', flat=True))
        self.message_user(request, f'Confirmed emails ({len(emails)}): {", ".join(emails[:20])}{"…" if len(emails) > 20 else ""}')
