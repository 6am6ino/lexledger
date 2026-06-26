"""
blog/context_processors.py
Global template context for Lex&Ledger.
"""
from django.core.cache import cache
from blog.forms import SubscribeForm


def global_context(request):
    cached = cache.get('global_ctx_ll')
    if cached is None:
        from blog.models import Post, Pillar
        from django.db.models import Count

        recent_posts = list(
            Post.published()
            .select_related('author')
            .only(
                'title', 'slug', 'pillar', 'published_at',
                'featured_image', 'read_time', 'excerpt',
                'author', 'author__id', 'author__username',
                'author__first_name', 'author__last_name',
            )[:5]
        )

        pillar_counts_qs = (
            Post.published()
            .values('pillar')
            .annotate(n=Count('id'))
        )
        pillar_counts = {r['pillar']: r['n'] for r in pillar_counts_qs}

        all_pillars = [
            {'value': Pillar.AI,      'label': 'AI & Regulation',    'slug': 'ai',      'icon': 'bi-cpu'},
            {'value': Pillar.FINTECH, 'label': 'Fintech & Banking',  'slug': 'fintech', 'icon': 'bi-currency-exchange'},
            {'value': Pillar.DATA,    'label': 'Data & Privacy',     'slug': 'data',    'icon': 'bi-shield-lock'},
            {'value': Pillar.STARTUP, 'label': 'Startup Law',        'slug': 'startup', 'icon': 'bi-rocket-takeoff'},
        ]
        for p in all_pillars:
            p['count'] = pillar_counts.get(p['value'], 0)

        cached = {
            'recent_posts':  recent_posts,
            'all_pillars':   all_pillars,
            'pillar_counts': pillar_counts,
        }
        cache.set('global_ctx_ll', cached, 60)

    return {
        **cached,
        'subscribe_form': SubscribeForm(),
        'site_name':    'Lex&Ledger',
        'site_tagline': 'Where Law Meets the Future of Technology',
        'current_pillar_slug': '',
    }
