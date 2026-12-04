# Noor Quran Academy: Django blog site

A Django 5 site built from the "Concept A · Noor Classic Emerald" Figma design. It has a full admin panel for writing blog posts, collects free-trial leads, and is ready for Google AdSense.

## What's inside

| Part | What it does |
|---|---|
| **Blog** | Posts with a rich text editor (images, video, tables), categories, featured post, search, pagination, scheduled publishing, drafts with preview, view counts, related posts, auto contents list, share buttons, RSS feed |
| **Leads** | Free trial form, contact form, newsletter signup. All saved in the admin with status tracking (New, Contacted, Trial booked, Enrolled), WhatsApp links, CSV export, optional email alerts, and the landing page / UTM source of each lead |
| **AdSense** | Turn ads on from the admin. Paste your `ca-pub-` ID and slot IDs. Ads appear inside posts (after paragraph N), in the post sidebar and on the blog list. `/ads.txt` is generated automatically. Per-post "show ads" switch |
| **SEO** | Per-post SEO title and description, Open Graph tags, canonical URLs, JSON-LD (BlogPosting, Course), `/sitemap.xml`, `/robots.txt`, Google Analytics 4 and Search Console fields |
| **Pages** | Home, About, Courses, Course detail, Pricing (30/60 min toggle + FAQ), Blog, Article, Free trial, Thank you, Contact (with Google Map), Privacy, Terms, 404 |
| **Editable from admin** | Site settings (name, phone, WhatsApp, email, address, socials, logo), courses and their outlines, teachers, testimonials, FAQs, pricing plans, legal pages |

## Run it locally

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # loads the content from the design
python manage.py createsuperuser
python manage.py runserver
```

Site: http://127.0.0.1:8000  Content manager: http://127.0.0.1:8000/dashboard/ (also `/manage/`)

Sign in to the content manager with the username and password created by `createsuperuser`. Django does not provide default admin credentials. The dashboard manages site content, uploaded editor images, trial/contact requests, newsletter subscribers, site domains, users and groups. User and group administration is restricted to superusers. The original Django admin remains available at `/admin/`.

## Writing a blog post

1. Content manager > **Blog posts > Add blog post**
2. Fill in the title, a one-line subtitle and pick a category
3. Write the article. Use **Style > Header 2** for each section. These become the "Contents" links
4. Optional: upload a cover image. The editor also supports inserting images into the article. Without a cover image, the card shows the category's Arabic word on a pattern, like the design
5. Set **Status = Published**. A future publish date schedules it
6. Fill the **SEO** section (title under 60 characters, description under 155)

Drafts can be previewed with the "View" link while logged in.

## Turning on AdSense

1. Apply for AdSense with the live domain. Google wants real content first, so publish 15 to 25 good articles and keep the Privacy Policy page (it already mentions AdSense cookies)
2. For verification, paste the AdSense code snippet into **Site settings > Extra head HTML**, or just fill in the publisher ID and tick **AdSense enabled** (the script tag is the same)
3. After approval, create three display ad units in AdSense and paste their slot IDs into **Site settings > Google AdSense**
4. Check `https://yourdomain.com/ads.txt` shows your publisher line

## Deploying on Vercel

Vercel runs this Django project as a Python function. The repository includes a Vercel build command that applies migrations, seeds the initial demo content, and creates the first admin user. Static files are collected and served by Vercel.

1. Import the GitHub repository into Vercel. The Django project root (the folder containing `manage.py` and `vercel.json`) must be the Vercel project's root directory.
2. Add a Neon PostgreSQL database using the Vercel Marketplace integration. Its `DATABASE_POSTGRES_URL` connection string is supported; a standard `DATABASE_URL` also works.
3. Add these environment variables in the Vercel project settings before the first deployment: `DJANGO_SECRET_KEY` (a long random secret), `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS=.vercel.app`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://*.vercel.app`, `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD`, and `DJANGO_SUPERUSER_EMAIL`. Use a strong admin password. Never commit secrets or send them in chat.
4. Deploy the project. Open the Vercel URL; the admin is available at `/admin/`.

The database is persistent, but Vercel's function filesystem is temporary. Admin-uploaded images and files will not persist; use external object storage before relying on uploads in production.

## Deploying (Ubuntu VPS example)

```bash
cp .env.example .env              # then edit the values
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_demo
python manage.py createsuperuser
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
```

Put Nginx in front: proxy `/` to gunicorn, serve `/media/` from the `media/` folder, and add HTTPS with Certbot. Static files are served by WhiteNoise. The same project works on PythonAnywhere, Railway, Render or cPanel "Setup Python App" with the same steps.

After going live, change **Sites** in the admin (Sites > example.com) to your real domain so the sitemap uses the right URL, then submit `/sitemap.xml` in Google Search Console.

## Project layout

```
config/      settings, urls
core/        site settings, home/about/pricing/legal, teachers, FAQs, plans, sitemap, ads.txt, seed command
courses/     courses and course outlines
blog/        categories, posts, RSS feed
leads/       free trial, contact, newsletter
templates/   all HTML (base.html holds header/footer)
static/      site.css (design tokens at the top), SVG patterns and logo
```

Design tokens (emerald `#0E4D3F`, antique gold `#B8893B`, ivory `#FBF7EF` etc.) and fonts (Cormorant Garamond, Manrope, Amiri) live at the top of `static/css/site.css`.
