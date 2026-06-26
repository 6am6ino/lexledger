# Lex&Ledger — Premium Legal Technology Publication

A production-ready Django publication platform built for the intersection of law, AI, fintech, and emerging technology.

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Seed sample content (8 high-quality articles)
python manage.py shell < seed_data.py

# 4. Collect static files
python manage.py collectstatic --noinput

# 5. Run development server
python manage.py runserver
```

Visit `http://localhost:8000` — the full Lex&Ledger publication is live.

## 🎨 Design

- **Dark mode first** with full light mode support (toggle in header)
- **Color palette:** Deep near-black (#060b18), indigo navy (#1E2A5E), cyan accent (#22D3EE), electric violet (#7C3AED), warm gold (#D4AF37)  
- **Typography:** Playfair Display (headings) + Inter (body) + JetBrains Mono (code)
- **Animations:** Intersection Observer scroll reveals, animated neural network canvas hero, CSS keyframe gradients, smooth micro-interactions
- **Responsive:** Mobile-first, works on all screen sizes

## 📁 Structure

```
lexledger/
├── blog/                    # Core publication app
│   ├── models.py            # Post, Comment, ContactMessage
│   ├── views.py             # Index, detail, category, search, contact
│   ├── templatetags/        # blog_tags: split, has_image, pillar_description
│   └── context_processors.py
├── subscribers/             # Double opt-in newsletter
├── static/
│   ├── css/lexledger.css    # Complete design system (~700 lines)
│   └── js/lexledger.js      # Interactions: theme, canvas, animations
├── templates/blog/          # All page templates
│   ├── base.html            # Header, ticker, footer, dark/light toggle
│   ├── index.html           # Hero + articles grid + newsletter
│   ├── post_detail.html     # Full article with TOC, comments, related
│   ├── category.html        # Filtered article listing
│   ├── search_results.html  # Full-text search
│   ├── about.html           # Editorial mission
│   └── contact.html         # Contact form
└── seed_data.py             # 8 sample Lex&Ledger articles

```

## 🗂 Topics

| Pillar | Slug | Content |
|--------|------|---------|
| AI & Regulation | `ai` | EU AI Act, GPAI, liability, governance |
| Fintech & Banking | `fintech` | MiCA, DORA, PSD3, open banking |  
| Data & Privacy | `data` | GDPR, SCCs, cross-border transfers |
| Startup Law | `startup` | SAFEs, VCs, equity structures |

## ⚙️ Configuration

Key settings in `musimahq/settings.py`:

```python
DJANGO_SECRET_KEY=your-secret-here
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=lexledger.io www.lexledger.io
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=editor@lexledger.io
EMAIL_HOST_PASSWORD=your-app-password
CONTACT_EMAIL=editor@lexledger.io
```

## 🚢 Production (Render / Railway / Heroku)

The `Procfile` is included:
```
web: gunicorn musimahq.wsgi --bind 0.0.0.0:$PORT
```

Static files are served via WhiteNoise (configured). Use PostgreSQL in production by uncommenting `psycopg[binary]` in requirements.txt.

## 🔑 Admin

Create a superuser:
```bash
python manage.py createsuperuser
```

Access at `/admin/` — manage posts, comments, subscribers.
