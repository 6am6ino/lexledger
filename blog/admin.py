"""
blog/admin.py
Custom admin with live Markdown preview, bulk publish/unpublish actions,
pillar-filtered list views, and comment moderation queue.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count
from .models import Post, Comment, ContactMessage, Pillar


# ── Custom admin site branding ─────────────────────────────────────────────
admin.site.site_header  = 'musimaHQ Editorial Dashboard'
admin.site.site_title   = 'musimaHQ Admin'
admin.site.index_title  = 'Content Management'


# ── Post Admin ─────────────────────────────────────────────────────────────
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = [
        'title_display', 'pillar_badge', 'status_badge',
        'is_featured', 'view_count', 'read_time', 'published_at',
    ]
    list_display_links = ['title_display']
    list_filter        = ['status', 'pillar', 'is_featured', 'published_at']
    search_fields      = ['title', 'excerpt', 'body']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields    = ['body_html', 'read_time', 'view_count', 'created_at', 'updated_at', 'preview_image']
    date_hierarchy     = 'published_at'
    ordering           = ['-created_at']
    list_per_page      = 20
    list_editable      = ['is_featured']

    fieldsets = [
        ('Content', {'fields': [
            'title', 'slug', 'author', 'pillar', 'tags',
            'excerpt', 'body',
        ]}),
        ('Media', {'fields': ['featured_image', 'featured_image_alt', 'preview_image']}),
        ('Publishing', {'fields': ['status', 'is_featured', 'published_at']}),
        ('Stats & Rendered Output', {
            'classes': ['collapse'],
            'fields':  ['read_time', 'view_count', 'created_at', 'updated_at', 'body_html'],
        }),
    ]

    actions = ['publish_posts', 'unpublish_posts', 'mark_featured', 'unmark_featured']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('author')

    # ── Custom display methods ─────────────────────────────────────────────
    def title_display(self, obj):
        return format_html(
            '<strong style="font-size:13px">{}</strong>', obj.title[:70] + '…' if len(obj.title) > 70 else obj.title
        )
    title_display.short_description = 'Title'

    def pillar_badge(self, obj):
        colours = {
            Pillar.FINTECH: ('#F59E0B', '#1a1200'),
            Pillar.DATA:    ('#22D3EE', '#001a1f'),
            Pillar.AI:      ('#A78BFA', '#120024'),
            Pillar.STARTUP: ('#FB7185', '#200008'),
        }
        bg, fg = colours.get(obj.pillar, ('#888', '#000'))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;border-radius:20px;font-size:11px;font-weight:600;">{}</span>',
            bg, fg, obj.pillar_label
        )
    pillar_badge.short_description = 'Pillar'

    def status_badge(self, obj):
        if obj.status == Post.Status.PUBLISHED:
            style = 'background:#065f46;color:#6ee7b7;'
        else:
            style = 'background:#1f2937;color:#9ca3af;'
        return format_html(
            '<span style="{}padding:3px 10px;border-radius:20px;font-size:11px;font-weight:600;">{}</span>',
            style, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def preview_image(self, obj):
        if obj.featured_image:
            return format_html(
                '<img src="{}" style="max-height:120px;border-radius:8px;" />',
                obj.featured_image.url
            )
        return '—'
    preview_image.short_description = 'Image preview'

    # ── Bulk actions ───────────────────────────────────────────────────────
    @admin.action(description='✓ Publish selected posts')
    def publish_posts(self, request, queryset):
        updated = queryset.update(status=Post.Status.PUBLISHED, published_at=timezone.now())
        self.message_user(request, f'{updated} post(s) published.')

    @admin.action(description='✗ Unpublish selected posts')
    def unpublish_posts(self, request, queryset):
        updated = queryset.update(status=Post.Status.DRAFT)
        self.message_user(request, f'{updated} post(s) moved to draft.')

    @admin.action(description='★ Mark as featured')
    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)

    @admin.action(description='☆ Remove from featured')
    def unmark_featured(self, request, queryset):
        queryset.update(is_featured=False)


# ── Comment Admin ──────────────────────────────────────────────────────────
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display   = ['author_name', 'post', 'is_approved', 'created_at', 'body_preview']
    list_filter    = ['is_approved', 'created_at']
    search_fields  = ['author_name', 'author_email', 'body']
    list_editable  = ['is_approved']
    list_per_page  = 30
    ordering       = ['-created_at']
    actions        = ['approve_comments', 'reject_comments']

    def body_preview(self, obj):
        return obj.body[:80] + '…' if len(obj.body) > 80 else obj.body
    body_preview.short_description = 'Comment'

    @admin.action(description='✓ Approve selected comments')
    def approve_comments(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} comment(s) approved.')

    @admin.action(description='✗ Reject selected comments')
    def reject_comments(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} comment(s) rejected.')


# ── Contact Message Admin ──────────────────────────────────────────────────
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display  = ['name', 'email', 'topic', 'is_read', 'sent_at']
    list_filter   = ['topic', 'is_read', 'sent_at']
    search_fields = ['name', 'email', 'message']
    list_editable = ['is_read']
    readonly_fields = ['name', 'email', 'topic', 'message', 'sent_at']
    ordering      = ['-sent_at']
    list_per_page = 25

    def has_add_permission(self, request):
        return False  # Messages are read-only; only created via contact form
