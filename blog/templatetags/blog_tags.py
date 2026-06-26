"""
blog/templatetags/blog_tags.py
Custom template tags and filters for Lex&Ledger.
"""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

PILLAR_DESCRIPTIONS = {
    'fintech':  'Open banking, payment regulations, PSD3, DORA, digital lending, CBDC, and financial stability law.',
    'data':     'GDPR enforcement, CCPA, cross-border data transfers, cybersecurity law, and privacy-by-design frameworks.',
    'ai':       'EU AI Act, algorithmic accountability, automated decision-making, generative AI liability, and governance.',
    'startup':  'Venture capital, equity structures, IP strategy, regulatory sandboxes, and scaling legal infrastructure.',
}

@register.filter
def pillar_description(slug):
    return PILLAR_DESCRIPTIONS.get(slug, 'Analysis and strategic insights.')

@register.filter
def split(value, delimiter=','):
    """Split a string by delimiter — used for inline tag lists in templates."""
    return [v.strip() for v in value.split(delimiter)]

@register.filter
def add_str(value, arg):
    return str(value) + str(arg)

@register.simple_tag
def reading_progress_bar():
    return mark_safe('<div id="reading-progress"></div>')

@register.inclusion_tag('blog/_newsletter_block.html')
def newsletter_block(form, heading='The intersection of law and technology, in your inbox.',
                     sub='Weekly deep dives on AI regulation, fintech law, and legal innovation — free.'):
    return {'subscribe_form': form, 'heading': heading, 'sub': sub}


@register.filter
def safe_img_url(image_field):
    """Safely get image URL, returning empty string if no file associated."""
    try:
        if image_field and image_field.name:
            return image_field.url
    except (ValueError, AttributeError):
        pass
    return ''

@register.filter  
def has_image(image_field):
    """Safely check if an ImageField has a file."""
    try:
        return bool(image_field and image_field.name)
    except (ValueError, AttributeError):
        return False
