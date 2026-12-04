import re

from django import template
from django.utils.safestring import mark_safe
from django.utils.text import slugify

register = template.Library()

H2_RE = re.compile(r"<h2([^>]*)>(.*?)</h2>", re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")


def _anchor(text, used):
    base = slugify(TAG_RE.sub("", text))[:60] or "section"
    slug, n = base, 2
    while slug in used:
        slug = f"{base}-{n}"
        n += 1
    used.add(slug)
    return slug


@register.filter
def with_heading_ids(html):
    """Add id attributes to every <h2> so the contents list can link to them."""
    used = set()

    def repl(m):
        attrs, inner = m.group(1), m.group(2)
        if "id=" in attrs:
            return m.group(0)
        return f'<h2 id="{_anchor(inner, used)}"{attrs}>{inner}</h2>'

    return mark_safe(H2_RE.sub(repl, html or ""))


@register.filter
def toc(html):
    """Return [(anchor, title), ...] for every <h2> in the content."""
    used = set()
    out = []
    for m in H2_RE.finditer(html or ""):
        inner = m.group(2)
        out.append((_anchor(inner, used), TAG_RE.sub("", inner).strip()))
    return out


@register.simple_tag(takes_context=True)
def ad_unit(context, slot_field, extra_class=""):
    """Render an AdSense unit if AdSense is switched on and the slot is filled in."""
    site = context.get("site")
    if not site or not site.ads_ready:
        return ""
    slot = getattr(site, slot_field, "")
    if not slot:
        return ""
    return mark_safe(
        f'<div class="ad-unit {extra_class}"><span class="ad-label">Advertisement</span>'
        f'<ins class="adsbygoogle" style="display:block" data-ad-client="{site.adsense_publisher_id}" '
        f'data-ad-slot="{slot}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
        f"<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script></div>"
    )


@register.simple_tag(takes_context=True)
def content_with_ad(context, html, show_ads=True):
    """Post body with heading ids and the in-article ad placed after paragraph N."""
    html = str(with_heading_ids(html))
    site = context.get("site")
    if not (show_ads and site and site.ads_ready and site.ad_slot_in_article):
        return mark_safe(html)
    ad_html = ad_unit(context, "ad_slot_in_article", "ad-in-article")
    n = max(1, site.ad_insert_after_paragraph)
    parts = re.split(r"(</p>)", html, flags=re.IGNORECASE)
    count, out, placed = 0, [], False
    for part in parts:
        out.append(part)
        if part.lower() == "</p>":
            count += 1
            if count == n and not placed:
                out.append(ad_html)
                placed = True
    if not placed:
        out.append(ad_html)
    return mark_safe("".join(out))


@register.inclusion_tag("partials/pattern_tile.html")
def pattern_tile(word, color="emerald", label="", size="md"):
    return {"word": word, "color": color, "label": label, "size": size}


@register.filter
def stars(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        n = 5
    return "★" * n + "☆" * (5 - n)
