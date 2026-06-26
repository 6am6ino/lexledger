"""
subscribers/views.py
Double opt-in newsletter subscription with token verification.
All endpoints are AJAX-friendly (JSON response on XHR, redirect on plain POST).
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.hashers import check_password

from .models import Subscriber
from blog.forms import SubscribeForm


def _subscribe_logic(email: str, request) -> dict:
    """
    Core subscribe FSM. Called from both the subscribers view and blog views
    (newsletter forms embedded throughout the site).

    Returns: {'ok': True/False, 'message': str, 'already_confirmed': bool}
    """
    sub, created = Subscriber.objects.get_or_create(email=email)

    if not created:
        if sub.status == Subscriber.Status.CONFIRMED:
            return {'ok': True, 'already_confirmed': True,
                    'message': 'You are already subscribed!'}
        if sub.status == Subscriber.Status.UNSUBSCRIBED:
            # Re-subscribe: generate fresh tokens by deleting and recreating
            sub.delete()
            sub = Subscriber.objects.create(email=email)

    # Dispatch confirmation email
    confirm_url = request.build_absolute_uri(
        f'/newsletter/confirm/{sub.unsubscribe_token}/{sub.confirm_token_raw}/'
    )
    try:
        send_mail(
            subject='Confirm your Lex&Ledger subscription',
            message=(
                f'Hi,\n\n'
                f'Click the link below to confirm your subscription to Lex&Ledger —\n'
                f'independent analysis on law and technology in Africa.\n\n'
                f'{confirm_url}\n\n'
                f'If you did not request this, simply ignore this email.\n\n'
                f'— Musima / Lex&Ledger'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )
    except Exception:
        pass

    return {'ok': True, 'already_confirmed': False,
            'message': 'Check your inbox to confirm your subscription.'}


@require_POST
def subscribe(request):
    form = SubscribeForm(request.POST)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if form.is_valid():
        result = _subscribe_logic(form.cleaned_data['email'], request)
        if is_ajax:
            return JsonResponse(result)
        return redirect('/newsletter/thanks/')
    else:
        if is_ajax:
            return JsonResponse({'ok': False, 'errors': form.errors}, status=400)
        return redirect('/')


def confirm_subscription(request, unsub_token, raw_token):
    """
    Double opt-in confirmation endpoint.
    Validates the raw confirm token against the stored hash — constant-time.
    """
    sub = get_object_or_404(Subscriber, unsubscribe_token=unsub_token)
    if check_password(raw_token, sub.confirm_token):
        sub.confirm()
        return render(request, 'subscribers/confirmed.html', {'email': sub.email})
    return render(request, 'subscribers/invalid_token.html', status=400)


def unsubscribe(request, token):
    sub = get_object_or_404(Subscriber, unsubscribe_token=token)
    if request.method == 'POST':
        sub.unsubscribe()
        return render(request, 'subscribers/unsubscribed.html', {'email': sub.email})
    return render(request, 'subscribers/unsubscribe_confirm.html', {'sub': sub})


def thanks(request):
    return render(request, 'subscribers/thanks.html')
