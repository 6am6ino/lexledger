"""
blog/forms.py
All user-facing forms with honeypot anti-spam, rate-limit-safe design,
and custom client-side-friendly error rendering.
"""
from django import forms
from .models import Comment, ContactMessage


class CommentForm(forms.ModelForm):
    # Honeypot — hidden, must be empty; bots fill it
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model  = Comment
        fields = ['author_name', 'author_email', 'body']
        widgets = {
            'author_name':  forms.TextInput(attrs={
                'class':       'form-control',
                'placeholder': 'Name',
            }),
            'author_email': forms.EmailInput(attrs={
                'class':       'form-control',
                'placeholder': 'Email (not published)',
            }),
            'body': forms.Textarea(attrs={
                'class':       'form-control',
                'placeholder': 'Your comment…',
                'rows':        4,
            }),
        }
        labels = {
            'author_name':  'Name',
            'author_email': 'Email',
            'body':         'Comment',
        }

    def clean_website(self):
        val = self.cleaned_data.get('website', '')
        if val:
            raise forms.ValidationError('Bot detected.')
        return val

    def clean_body(self):
        body = self.cleaned_data.get('body', '').strip()
        if len(body) < 10:
            raise forms.ValidationError('Please write at least 10 characters.')
        return body


class ContactForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model  = ContactMessage
        fields = ['name', 'email', 'topic', 'message']
        widgets = {
            'name':    forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email':   forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'topic':   forms.Select(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Your message…'}),
        }

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError('Bot detected.')
        return ''


class SubscribeForm(forms.Form):
    email   = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class':       'newsletter-form-input',
            'placeholder': 'your@email.com',
        }),
        error_messages={'invalid': 'Please enter a valid email address.'},
    )
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError('Bot detected.')
        return ''

    def clean_email(self):
        return self.cleaned_data['email'].lower().strip()
