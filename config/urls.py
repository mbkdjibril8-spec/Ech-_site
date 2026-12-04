from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.contrib.staticfiles.storage import staticfiles_storage
from django.shortcuts import redirect
from django.urls import include, path

from apps.core.sitemaps import sitemaps
from apps.core.views import robots_txt

urlpatterns = [
    path("gestion/", admin.site.urls),  # URL d'admin moins évidente que /admin/
    path("", include("apps.core.urls")),
    path("formations/", include("apps.formations.urls")),
    path("", include("apps.inscriptions.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", robots_txt),
    path("favicon.ico", lambda request: redirect(staticfiles_storage.url("img/favicon.png"))),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
