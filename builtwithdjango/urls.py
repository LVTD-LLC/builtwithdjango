"""builtwithdjango URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.generic import RedirectView, TemplateView

from users.views import CustomSignupView
from users.webhooks import stripe_webhook

from .indexnow_views import indexnow_key
from .llms import llms_txt
from .sitemaps import sitemaps
from .views import robots_txt

urlpatterns = (
    [
        path(f"{settings.ADMIN_URL}", admin.site.urls),
        # Published articles still link to these alternate section names.
        re_path(r"^guides/?$", RedirectView.as_view(pattern_name="blog", permanent=True, query_string=True)),
        re_path(r"^tutorials/?$", RedirectView.as_view(pattern_name="blog", permanent=True, query_string=True)),
        re_path(r"^showcase/?$", RedirectView.as_view(pattern_name="projects", permanent=True, query_string=True)),
        path("", include("pages.urls")),
        path("projects/", include("projects.urls")),
        path("api/v1/", include("api.urls")),
        path("jobs/", include("jobs.urls")),
        path("makers/", include("makers.urls")),
        path("blog/", include("blog.urls")),
        path("newsletter/", include("newsletter.urls")),
        path("podcast/", include("podcast.urls")),
        path("developers/", include("developers.urls")),
        path("tools/", include("tools.urls")),
        path("users/signup/", CustomSignupView.as_view(), name="account_signup"),
        path("users/", include("allauth.urls")),
        path("users/", include("users.urls")),
        path("uses", TemplateView.as_view(template_name="pages/uses.html"), name="uses"),
        path("stripe/webhook/", stripe_webhook, name="stripe-webhook"),
        path("stripe/webhook/<uuid:webhook_uuid>/", stripe_webhook, name="stripe-webhook-legacy"),
        path(
            "sitemap.xml",
            sitemap,
            {"sitemaps": sitemaps},
            name="django.contrib.sitemaps.views.sitemap",
        ),
        path("robots.txt", robots_txt, name="robots_txt"),
        path("llms.txt", llms_txt, name="llms_txt"),
        path("indexnow-key.txt", indexnow_key, name="indexnow_key"),
    ]
    + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
)
