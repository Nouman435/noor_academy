from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.generic.base import RedirectView

from core import views as core_views
from core.sitemaps import sitemaps

urlpatterns = [
    path("admin/", admin.site.urls),
    path("manage/", include("dashboard.urls")),
    path("dashboard/", RedirectView.as_view(url="/manage/", permanent=False), name="dashboard-shortcut"),
    path("summernote/", include("django_summernote.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", core_views.robots_txt),
    path("ads.txt", core_views.ads_txt),
    path("blog/", include("blog.urls")),
    path("courses/", include("courses.urls")),
    path("", include("leads.urls")),
    path("", include("core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "core.views.page_not_found"
