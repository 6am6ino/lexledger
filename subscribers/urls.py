from django.urls import path
from . import views

urlpatterns = [
    path('subscribe/',                              views.subscribe,              name='subscribe'),
    path('confirm/<str:unsub_token>/<str:raw_token>/', views.confirm_subscription, name='confirm_subscription'),
    path('unsubscribe/<str:token>/',               views.unsubscribe,            name='unsubscribe'),
    path('thanks/',                                 views.thanks,                 name='newsletter_thanks'),
]
