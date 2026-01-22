# config/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('accounts/', include('apps.accounts.urls')),
    path("", include("apps.core.urls", namespace="core")),
    path("accounts/", include("apps.accounts.urls", namespace="accounts")),
    path("empresas/", include("apps.companies.urls", namespace="companies")),
    path('companies/', include('apps.companies.urls')),
    path('evaluacion/', include('apps.sgsst_evaluacion.urls')),
    path('riesgos/', include('apps.sgsst_riesgos.urls')),
    path('legales/', include('apps.sgsst_legales.urls')),
    path('', include('apps.core.urls')),
    path("evaluacion-inicial/", include("apps.sgsst_evaluacion.urls")),

] 

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
