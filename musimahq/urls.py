"""
musimahq/urls.py — root URL configuration
Clean URL hierarchy:
    /                           → blog:index
    /posts/<slug>/              → blog:post_detail
    /pillar/<pillar_slug>/      → blog:category
    /tag/<tag_slug>/            → blog:tag
    /search/                    → blog:search
    /about/                     → blog:about
    /author/                    → blog:author_profile
    /contact/                   → blog:contact
    /newsletter/...             → subscriber flows
    /admin/                     → Django admin
    /sitemap.xml                → SEO sitemap
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap

from blog.sitemaps import PostSitemap, StaticViewSitemap
from blog import views as blog_views

sitemaps = {
    'posts':  PostSitemap,
    'static': StaticViewSitemap,
}

blog_patterns = [
    path('',                         blog_views.index,          name='index'),
    path('posts/<slug:slug>/',        blog_views.post_detail,    name='post_detail'),
    path('pillar/<slug:pillar_slug>/',blog_views.CategoryView.as_view(), name='category'),
    path('category/',                 blog_views.CategoryView.as_view(), name='category_all'),
    path('tag/<slug:tag_slug>/',      blog_views.TagView.as_view(),      name='tag'),
    path('search/',                   blog_views.search,         name='search'),
    path('about/',                    blog_views.about,          name='about'),
    path('author/',                   blog_views.author_profile, name='author_profile'),
    path('contact/',                  blog_views.contact,        name='contact'),
]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include((blog_patterns, 'blog'))),
    path('newsletter/', include(('subscribers.urls', 'newsletter'))),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
]

# Media serving in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'blog.views.handler404'
handler500 = 'blog.views.handler500'
