from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Post


class PostSitemap(Sitemap):
    changefreq = 'monthly'
    priority   = 0.8

    def items(self):
        return Post.published().order_by('-published_at')

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class StaticViewSitemap(Sitemap):
    changefreq = 'monthly'
    priority   = 0.5

    def items(self):
        return ['blog:index', 'blog:about', 'blog:author_profile', 'blog:contact']

    def location(self, item):
        return reverse(item)
