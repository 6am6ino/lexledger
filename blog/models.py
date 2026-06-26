"""
blog/models.py
Core domain models for musimaHQ.

Architecture decisions:
- Post.body stores raw Markdown; rendered HTML is produced at save-time and
  cached in Post.body_html, so templates never do Markdown → HTML conversion
  on every request.
- The four editorial pillars are an IntegerChoices enum so the DB stores a
  tiny int while views/templates use the human-readable constant.
- read_time is computed automatically from word count on save (250 wpm).
- Slug is auto-generated from title via python-slugify but can be overridden.
- view_count uses F() expressions in the view to avoid race conditions.
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify
from django.urls import reverse
from taggit.managers import TaggableManager
import markdown
import bleach
import re
import math


# ── Allowed HTML tags after Markdown rendering ──────────────────────────────
ALLOWED_TAGS = [
    'p', 'br', 'strong', 'em', 'u', 's', 'blockquote', 'pre', 'code',
    'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'a', 'img', 'hr', 'table',
    'thead', 'tbody', 'tr', 'th', 'td', 'sup', 'sub', 'span',
]
ALLOWED_ATTRS = {
    'a':   ['href', 'title', 'rel', 'target'],
    'img': ['src', 'alt', 'title', 'class', 'width', 'height'],
    '*':   ['class', 'id'],
}


def _render_markdown(raw: str) -> str:
    """Convert Markdown → sanitised HTML."""
    md = markdown.Markdown(extensions=[
        'extra', 'codehilite', 'toc', 'nl2br', 'sane_lists',
    ])
    html = md.convert(raw)
    return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)


def _word_count(text: str) -> int:
    return len(re.findall(r'\w+', text))


def _read_time_minutes(text: str) -> int:
    return max(1, math.ceil(_word_count(text) / 250))


# ── Pillar choices ────────────────────────────────────────────────────────────
class Pillar(models.IntegerChoices):
    FINTECH  = 1, 'Fintech & Payments Law'
    DATA     = 2, 'Data Protection & Privacy'
    AI       = 3, 'AI / Algorithms & Emerging Tech'
    STARTUP  = 4, 'Startup & Entrepreneurship Law'


PILLAR_SLUGS = {
    Pillar.FINTECH: 'fintech',
    Pillar.DATA:    'data',
    Pillar.AI:      'ai',
    Pillar.STARTUP: 'startup',
}

PILLAR_CSS = {
    Pillar.FINTECH: 'badge-fintech',
    Pillar.DATA:    'badge-data',
    Pillar.AI:      'badge-ai',
    Pillar.STARTUP: 'badge-startup',
}


# ── Post ─────────────────────────────────────────────────────────────────────
class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT     = 'draft',     'Draft'
        PUBLISHED = 'published', 'Published'

    # Identity
    title     = models.CharField(max_length=300)
    slug      = models.SlugField(max_length=320, unique=True, blank=True)
    author    = models.ForeignKey(User, on_delete=models.PROTECT, related_name='posts')

    # Classification
    pillar    = models.IntegerField(choices=Pillar.choices, default=Pillar.DATA)
    tags      = TaggableManager(blank=True)

    # Content
    excerpt   = models.TextField(max_length=600, help_text='Short summary shown in card views and meta description.')
    body      = models.TextField(help_text='Write in Markdown. HTML is rendered automatically.')
    body_html = models.TextField(blank=True, editable=False)

    # Media
    featured_image       = models.ImageField(upload_to='posts/%Y/%m/', blank=True, null=True)
    featured_image_alt   = models.CharField(max_length=200, blank=True)

    # Publishing
    status        = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT, db_index=True)
    published_at  = models.DateTimeField(null=True, blank=True, db_index=True)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    # Computed
    read_time   = models.PositiveSmallIntegerField(default=1, editable=False)
    view_count  = models.PositiveIntegerField(default=0, editable=False)
    is_featured = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-published_at']
        indexes  = [
            models.Index(fields=['status', 'published_at']),
            models.Index(fields=['pillar',  'status']),
        ]

    def __str__(self):
        return self.title

    # ── Slug generation & computed fields ──────────────────────────────────
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:320]
        self.body_html = _render_markdown(self.body)
        self.read_time = _read_time_minutes(self.body)
        if self.status == self.Status.PUBLISHED and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    # ── URL ────────────────────────────────────────────────────────────────
    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'slug': self.slug})

    # ── Pillar helpers (used in templates) ─────────────────────────────────
    @property
    def pillar_label(self):
        return Pillar(self.pillar).label

    @property
    def pillar_slug(self):
        return PILLAR_SLUGS.get(self.pillar, 'general')

    @property
    def pillar_badge_class(self):
        return PILLAR_CSS.get(self.pillar, 'badge-general')

    # ── Manager shortcut ───────────────────────────────────────────────────
    @classmethod
    def published(cls):
        return cls.objects.filter(status=cls.Status.PUBLISHED)


# ── Comment ──────────────────────────────────────────────────────────────────
class Comment(models.Model):
    post        = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author_name = models.CharField(max_length=100)
    author_email= models.EmailField()
    body        = models.TextField(max_length=2000)
    is_approved = models.BooleanField(default=False, db_index=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'Comment by {self.author_name} on "{self.post.title}"'


# ── Contact Message ───────────────────────────────────────────────────────────
class ContactMessage(models.Model):
    TOPIC_CHOICES = [
        ('editorial',    'Editorial / Content Inquiry'),
        ('correction',   'Correction or Factual Query'),
        ('collaboration','Collaboration or Guest Piece'),
        ('newsletter',   'Newsletter / Subscription'),
        ('other',        'Other'),
    ]
    name       = models.CharField(max_length=150)
    email      = models.EmailField()
    topic      = models.CharField(max_length=30, choices=TOPIC_CHOICES, default='other')
    message    = models.TextField(max_length=5000)
    sent_at    = models.DateTimeField(auto_now_add=True)
    is_read    = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f'{self.name} — {self.get_topic_display()} ({self.sent_at:%d %b %Y})'
