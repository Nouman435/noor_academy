"""Fill the site with the content from the Figma design so it looks complete on day one.

Usage: python manage.py seed_demo
Safe to run more than once: existing records are left alone.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Category, Post
from core.models import FAQ, LegalPage, PricingPlan, SiteSettings, Teacher, Testimonial
from courses.models import Course, CourseLevel

COURSES = [
    dict(title="Noorani Qaida", slug="noorani-qaida", badge="Ages 4+ · Beginners", arabic_word="الف", arabic_letter="ن", card_color="emerald",
         audience="all", level="beginner", age_label="Ages 4+", price_from=30,
         short_description="Arabic letters, sounds and joining rules. The first step for kids and new adult learners.",
         what_you_learn="Arabic alphabet and sounds\nShort and long vowels\nJoining letters\nSukoon and shaddah\nReading short words\nFirst Tajweed habits"),
    dict(title="Quran Reading (Nazra)", slug="quran-reading-nazra", badge="All ages", arabic_word="اقرأ", arabic_letter="ق", card_color="sand",
         audience="all", level="beginner", age_label="All ages", price_from=30,
         short_description="Read the Quran fluently from the mushaf with correct pronunciation, page by page."),
    dict(title="Tajweed & Tarteel", slug="tajweed-tarteel", badge="Intermediate", arabic_word="تجويد", arabic_letter="ت", card_color="gold",
         audience="all", level="intermediate", age_label="Intermediate", price_from=35,
         short_description="Makharij, sifaat and the rules of recitation, practised verse by verse with your teacher."),
    dict(title="Quran Memorization (Hifz)", slug="quran-memorization-hifz", hero_title="Hifz-e-Quran Online", badge="Ages 6+", arabic_word="حفظ", arabic_letter="ح",
         card_color="emerald", audience="all", level="intermediate", age_label="Ages 6+", price_from=30,
         short_description="A steady sabaq, sabqi and manzil routine so new lessons stick and old ones stay fresh.",
         intro="Memorize the whole Quran by heart from home. Our teachers balance the new lesson with steady revision so what you learn stays with you.",
         about="Our method is simple and natural. Teachers from Egypt and other countries help you read and memorize the Holy Quran, working on the new portion and the learned portion together so memorized parts stay fixed. Male and female Quran tutors are available.",
         what_you_learn="Daily sabaq (new lesson)\nSabqi (recent revision)\nManzil (long-term revision)\nTajweed while memorizing\nMemorization techniques\nWeekly tests with your teacher",
         who_is_it_for="Children from age 6 who can read the Quran fluently, and adults who want to memorize selected surahs or the full Quran.",
         levels=[("Level 1", "Juz Amma (para 30) with Tajweed checks"), ("Level 2", "Juz 29 and 28, daily sabaq + sabqi"),
                 ("Level 3", "Surah Al-Baqarah to Al-Kahf"), ("Level 4", "Complete the Quran, full manzil revision")]),
    dict(title="Quran Translation", slug="quran-translation", badge="Teens & adults", arabic_word="ترجمة", arabic_letter="ع", card_color="sand",
         audience="adults", level="intermediate", age_label="Teens & adults", price_from=35,
         short_description="Word-by-word translation in English or Urdu so you understand what you recite."),
    dict(title="Tafseer", slug="tafseer", badge="Adults", arabic_word="تفسير", arabic_letter="ف", card_color="gold",
         audience="adults", level="advanced", age_label="Adults", price_from=40,
         short_description="Context, meaning and lessons of each surah, taught in the spirit of Taleem-ul-Quran."),
    dict(title="Islamic Studies for Kids", slug="islamic-studies-for-kids", badge="Ages 5-14", arabic_word="إسلام", arabic_letter="س", card_color="emerald",
         audience="kids", level="beginner", age_label="Ages 5-14", price_from=30, show_on_home=False,
         short_description="Duas, salah, seerah and manners taught through short stories and weekly goals."),
]

CATEGORIES = [
    ("Tajweed", "تجويد", "sand"), ("Hifz", "حفظ", "gold"), ("Translation", "ترجمة", "sand"),
    ("Parents", "أسرة", "emerald"), ("Kids", "أطفال", "gold"),
]

FIRST_POST = """
<p>Many parents want their children to read the Quran correctly but are unsure where to begin. Noorani Qaida is the first step: it teaches the Arabic letters, their sounds and how they join together.</p>
<h2>1. Keep sessions short and regular</h2>
<p>Fifteen minutes every day works better than one long session a week. Pick a fixed time, such as right after Maghrib, so it becomes part of the family routine.</p>
<h2>2. Focus on sounds before speed</h2>
<p>Let your child say each letter slowly from the correct point of articulation. Speed comes naturally once the sounds are right.</p>
<blockquote><p>The best among you are those who learn the Quran and teach it. (Sahih al-Bukhari)</p></blockquote>
<h2>3. Celebrate small wins</h2>
<p>Finish a lesson? Mark it on a chart on the fridge. Small rewards keep young learners motivated through the harder joining rules.</p>
<h2>Next steps</h2>
<p>Once your child can read joined letters with confidence, move on to reading short surahs from the mushaf with a teacher who can correct each sound.</p>
"""

POSTS = [
    ("How to help your child learn Noorani Qaida at home", "Parents", "A simple 15-minute daily routine that makes Arabic letters stick for young learners.", True),
    ("10 Tajweed rules every beginner should know", "Tajweed", "From noon saakin to madd, the rules you will meet in your very first surahs.", False),
    ("A daily routine for memorizing the Quran", "Hifz", "How sabaq, sabqi and manzil work together, and how to fit them into a busy day.", False),
    ("Online or local Quran classes: what to consider", "Parents", "Teacher quality, safety, timing and cost compared side by side.", False),
    ("Understanding Surah Al-Fatiha word by word", "Translation", "The meaning of each word in the surah we recite at least 17 times a day.", False),
    ("How long does it take to learn Tajweed?", "Tajweed", "Realistic timelines for kids and adults, based on class frequency.", False),
]

GENERIC_BODY = """
<p>{sub}</p>
<h2>Why this matters</h2>
<p>This is sample content created by the setup command. Open the admin panel, go to Blog posts, and replace it with your own article. Use the "Header 2" style for each section title so it appears in the contents list on the left.</p>
<h2>Practical steps</h2>
<ul><li>Start with a short, fixed daily time.</li><li>Practise with a teacher who can correct you live.</li><li>Review what you learned before adding anything new.</li></ul>
<p>Small, steady effort beats long sessions that only happen once in a while.</p>
<h2>Next steps</h2>
<p>If you would like a teacher to guide you, book a free trial class and we will match you with the right tutor.</p>
"""

PRIVACY = """
<h2>1. Data we collect</h2><p>Your name, email, phone number and other contact details when you register or sign up for updates, plus billing details needed to process payments securely.</p>
<h2>2. How we use it</h2><p>To schedule classes, match you with a teacher, send progress reports and invoices, and reply to your questions.</p>
<h2>3. Sharing</h2><p>We never sell your data. We share it only with payment processors and tools needed to run your classes.</p>
<h2>4. Advertising and cookies</h2><p>This site may show ads served by Google AdSense. Google and its partners use cookies to serve ads based on your visits to this and other websites. You can opt out of personalised advertising at Google Ads Settings.</p>
<h2>5. Security</h2><p>Payment transactions are encrypted and our systems are monitored regularly for vulnerabilities.</p>
<h2>6. Children</h2><p>Parents or guardians register children and receive all communication about their learning.</p>
<h2>7. Contact</h2><p>Questions about this policy? Email us or call using the details below.</p>
"""

TERMS = """
<h2>1. Classes and scheduling</h2><p>Classes are booked in advance. Please give at least 6 hours' notice to reschedule a class.</p>
<h2>2. Payments</h2><p>Fees are paid monthly in advance by card, bank transfer or PayPal.</p>
<h2>3. Refunds</h2><p>Unused classes in a paid month can be carried over to the next month. Contact us for any refund request.</p>
<h2>4. Conduct</h2><p>We expect respectful behaviour from students, parents and teachers in every class.</p>
<h2>5. Changes</h2><p>We may update these terms from time to time. The latest version is always on this page.</p>
"""


class Command(BaseCommand):
    help = "Create demo content that matches the design (courses, blog posts, plans, FAQs, legal pages)."

    def handle(self, *args, **opts):
        SiteSettings.load()

        for i, data in enumerate(COURSES):
            data = dict(data)
            levels = data.pop("levels", [])
            course, created = Course.objects.get_or_create(slug=data["slug"], defaults={**data, "order": i})
            if created:
                for j, (t, d) in enumerate(levels):
                    CourseLevel.objects.create(course=course, title=t, description=d, order=j)

        for i, (name, word, color) in enumerate(CATEGORIES):
            Category.objects.get_or_create(name=name, defaults={"arabic_word": word, "color": color, "order": i})

        now = timezone.now()
        for i, (title, cat, sub, featured) in enumerate(POSTS):
            if Post.objects.filter(title=title).exists():
                continue
            Post.objects.create(
                title=title, subtitle=sub, category=Category.objects.get(name=cat),
                content=FIRST_POST if i == 0 else GENERIC_BODY.format(sub=sub),
                status=Post.PUBLISHED, is_featured=featured,
                published_at=now - timedelta(days=i + 1),
                cta_title="Want a teacher to guide your child?" if i == 0 else "Want a teacher to guide you?",
                cta_text="Our Noorani Qaida course is one-on-one, from age 4. The first class is free." if i == 0
                else "Our classes are one-on-one, for kids and adults. The first class is free.",
            )

        teachers = [("Ustadha A.", "Tajweed & Hifz", "Egypt", "F"), ("Ustadh M.", "Hifz & Qira'at", "Jordan", "M"),
                    ("Ustadha S.", "Translation & Tafseer", "Pakistan", "F"), ("Ustadh H.", "Noorani Qaida", "Pakistan", "M")]
        for i, (n, t, c, g) in enumerate(teachers):
            Teacher.objects.get_or_create(name=n, defaults={"title": t, "country": c, "gender": g, "order": i})

        if not Testimonial.objects.exists():
            Testimonial.objects.create(name="[Name]", course="[Course]", country="[Country]",
                                       quote="[Real student or parent review goes here, two or three sentences about their experience with the teacher and classes.]")

        plans = [("Starter", 2, 8, 30, 50), ("Steady", 3, 12, 40, 70), ("Focused", 4, 16, 50, 90), ("Intensive", 5, 20, 60, 110)]
        for i, (name, days, classes, p30, p60) in enumerate(plans):
            for length, price in ((30, p30), (60, p60)):
                PricingPlan.objects.get_or_create(
                    name=name, class_length=length,
                    defaults=dict(price=price, days_per_week=days, classes_per_month=classes, order=i,
                                  is_popular=(name == "Focused"), features="1:1 with your teacher\nMonthly progress report"),
                )

        faqs = [
            ("What age can my child start?", "Children can start Noorani Qaida from around age 4. Adults can start at any level."),
            ("Can I choose a female teacher?", "Yes. We have qualified female teachers, and sisters and young girls can be taught sister to sister."),
            ("What do I need for class?", "A laptop, tablet or phone with a stable internet connection, and a headset if possible. We use Zoom or Skype."),
            ("Can I reschedule a class?", "Yes. Let us know at least 6 hours before the class and we will move it to a time that suits you."),
        ]
        for i, (q, a) in enumerate(faqs):
            FAQ.objects.get_or_create(question=q, defaults={"answer": a, "order": i})

        LegalPage.objects.get_or_create(slug="privacy-policy", defaults={
            "title": "Privacy Policy", "body": PRIVACY,
            "intro": "Thank you for choosing our academy. We are committed to protecting your privacy and keeping your personal information secure."})
        LegalPage.objects.get_or_create(slug="terms-and-conditions", defaults={"title": "Terms & Conditions", "body": TERMS})

        self.stdout.write(self.style.SUCCESS("Demo content ready."))
