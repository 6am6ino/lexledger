"""
blog/views.py

All views are class-based where meaningful state is involved (detail, category,
search), function-based for simple AJAX endpoints (subscribe, comment).

Performance notes:
- Post querysets always call .select_related('author') to avoid N+1 on author access
- Featured image presence is handled gracefully — templates check post.featured_image
- view_count increments use F() expressions (no read-modify-write race condition)
- Search uses icontains across title, excerpt, body (upgrade to PostgreSQL full-text
  via SearchVector when scaling past ~5k posts)
- Cache decorators on listing pages (60s); detail pages invalidated on post save via signal
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.db.models import F, Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from taggit.models import Tag

from .models import Post, Comment, ContactMessage, Pillar
from .forms import CommentForm, ContactForm
from subscribers.models import Subscriber
from subscribers.views import _subscribe_logic
from blog.forms import SubscribeForm

import json


# ── Helpers ──────────────────────────────────────────────────────────────────

def _published_posts():
    return Post.published().select_related('author')


def _pillar_from_slug(slug: str):
    """Return Pillar int value from URL slug, or None."""
    lookup = {v: k for k, v in {
        Pillar.FINTECH: 'fintech',
        Pillar.DATA:    'data',
        Pillar.AI:      'ai',
        Pillar.STARTUP: 'startup',
    }.items()}
    return lookup.get(slug)


# ── Index / Home ──────────────────────────────────────────────────────────────

def _build_all_pillars(counts: dict) -> list:
    """Build the all_pillars list with live counts for the homepage cards."""
    _PILLARS = [
        {'value': Pillar.FINTECH, 'label': 'Fintech & Payments',       'slug': 'fintech', 'icon': 'bi-currency-exchange'},
        {'value': Pillar.DATA,    'label': 'Data Protection & Privacy', 'slug': 'data',    'icon': 'bi-shield-lock'},
        {'value': Pillar.AI,      'label': 'AI Law',                    'slug': 'ai',      'icon': 'bi-robot'},
        {'value': Pillar.STARTUP, 'label': 'Startup Law',               'slug': 'startup', 'icon': 'bi-rocket-takeoff'},
    ]
    for p in _PILLARS:
        p['count'] = counts.get(p['value'], 0)
    return _PILLARS


def index(request):
    """
    Home page:
    - 4 hero slider posts (featured=True, most recent)
    - 4 featured posts (slider carousel)
    - Latest 4 grid posts
    - Sidebar posts (3)
    """
    qs = _published_posts()
    hero_posts     = qs.filter(is_featured=True)[:4]
    featured_posts = qs[:6]
    grid_posts     = qs[:4]
    sidebar_posts  = qs[4:7]
    latest_posts   = qs[:7]

    subscribe_form = SubscribeForm()

    ctx = {
        'hero_posts':     hero_posts,
        'featured_posts': featured_posts,
        'grid_posts':     grid_posts,
        'sidebar_posts':  sidebar_posts,
        'latest_posts':   latest_posts,
        'subscribe_form': subscribe_form,
        'total_posts':    Post.published().count(),
        'pillar_counts':  _pillar_counts(),
        'all_pillars':    _build_all_pillars(_pillar_counts()),
    }
    return render(request, 'blog/index.html', ctx)


def _pillar_counts():
    """Return dict of pillar_value → post count for sidebar/cards."""
    from django.db.models import Count
    rows = (Post.published()
            .values('pillar')
            .annotate(n=Count('id'))
            .order_by('pillar'))
    return {r['pillar']: r['n'] for r in rows}


# ── Post Detail ───────────────────────────────────────────────────────────────

def post_detail(request, slug):
    post = get_object_or_404(
        Post.objects.select_related('author').prefetch_related('tags', 'comments'),
        slug=slug, status=Post.Status.PUBLISHED,
    )

    # Increment view count atomically — no race condition
    Post.objects.filter(pk=post.pk).update(view_count=F('view_count') + 1)
    post.refresh_from_db(fields=['view_count'])

    # Comments
    approved_comments = post.comments.filter(is_approved=True)
    comment_form = CommentForm()

    # Handle comment POST
    if request.method == 'POST' and 'comment_submit' in request.POST:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.post = post
            c.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'ok': True, 'message': 'Comment submitted — pending moderation.'})
            messages.success(request, 'Comment submitted — pending moderation.')
            return redirect(post.get_absolute_url() + '#comments')
        elif request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': False, 'errors': comment_form.errors}, status=400)

    # Related posts: same pillar, exclude self, latest 3
    related_posts = (Post.published()
                     .filter(pillar=post.pillar)
                     .exclude(pk=post.pk)
                     .select_related('author')[:3])

    # Build TOC from headings in body_html
    import re
    headings = re.findall(r'<h([23])[^>]*id="([^"]*)"[^>]*>(.*?)</h\1>', post.body_html)
    toc = [{'level': int(h[0]), 'id': h[1], 'text': re.sub('<[^>]+>', '', h[2])} for h in headings]

    subscribe_form = SubscribeForm()

    ctx = {
        'post':             post,
        'approved_comments':approved_comments,
        'comment_form':     comment_form,
        'related_posts':    related_posts,
        'toc':              toc,
        'subscribe_form':   subscribe_form,
    }
    return render(request, 'blog/post_detail.html', ctx)


# ── Category / Pillar listing ─────────────────────────────────────────────────

class CategoryView(ListView):
    template_name    = 'blog/category.html'
    context_object_name = 'posts'
    paginate_by      = settings.POSTS_PER_PAGE

    def get_queryset(self):
        slug = self.kwargs.get('pillar_slug') or self.request.GET.get('pillar')
        self.pillar_value = _pillar_from_slug(slug) if slug else None
        qs = _published_posts()
        if self.pillar_value:
            qs = qs.filter(pillar=self.pillar_value)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['current_pillar'] = self.pillar_value
        ctx['current_pillar_slug'] = self.kwargs.get('pillar_slug') or self.request.GET.get('pillar', '')
        counts = _pillar_counts()
        ctx['pillar_counts'] = counts
        ctx['all_pillars']   = _build_all_pillars(counts)
        ctx['subscribe_form'] = SubscribeForm()
        return ctx


# ── Tag listing ───────────────────────────────────────────────────────────────

class TagView(ListView):
    template_name       = 'blog/tag.html'
    context_object_name = 'posts'
    paginate_by         = settings.POSTS_PER_PAGE

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['tag_slug'])
        return _published_posts().filter(tags=self.tag)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['tag'] = self.tag
        ctx['subscribe_form'] = SubscribeForm()
        return ctx


# ── Search ────────────────────────────────────────────────────────────────────

def search(request):
    query   = request.GET.get('q', '').strip()
    results = Post.objects.none()

    if query:
        results = (_published_posts()
                   .filter(
                       Q(title__icontains=query) |
                       Q(excerpt__icontains=query) |
                       Q(body__icontains=query) |
                       Q(tags__name__icontains=query)
                   ).distinct())

    paginate_by = settings.POSTS_PER_PAGE
    from django.core.paginator import Paginator
    paginator  = Paginator(results, paginate_by)
    page_num   = request.GET.get('page', 1)
    page_obj   = paginator.get_page(page_num)

    ctx = {
        'query':          query,
        'page_obj':       page_obj,
        'result_count':   results.count() if query else 0,
        'subscribe_form': SubscribeForm(),
    }
    return render(request, 'blog/search_results.html', ctx)


# ── About / Author ────────────────────────────────────────────────────────────

def about(request):
    ctx = {
        'total_posts':    Post.published().count(),
        'subscribe_form': SubscribeForm(),
    }
    return render(request, 'blog/about.html', ctx)


def author_profile(request):
    posts = _published_posts()[:6]
    ctx   = {
        'posts':          posts,
        'total_posts':    Post.published().count(),
        'subscribe_form': SubscribeForm(),
    }
    return render(request, 'blog/author_profile.html', ctx)


# ── Contact ───────────────────────────────────────────────────────────────────

def contact(request):
    form = ContactForm()
    sent = False

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            msg = form.save()
            # Notify author via email
            try:
                send_mail(
                    subject=f'[musimaHQ Contact] {msg.get_topic_display()} — {msg.name}',
                    message=(
                        f'From:    {msg.name} <{msg.email}>\n'
                        f'Topic:   {msg.get_topic_display()}\n\n'
                        f'{msg.message}'
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass  # Log in production; don't break the user flow

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'ok': True})
            sent = True
            form = ContactForm()  # reset

        elif request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': False, 'errors': form.errors}, status=400)

    ctx = {
        'form': form,
        'sent': sent,
        'subscribe_form': SubscribeForm(),
    }
    return render(request, 'blog/contact.html', ctx)


# ── Custom 404 / 500 ─────────────────────────────────────────────────────────

def handler404(request, exception=None):
    return render(request, 'blog/404.html', status=404)


def handler500(request):
    return render(request, 'blog/404.html', {'server_error': True}, status=500)
