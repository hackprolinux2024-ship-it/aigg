from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse

def health_check(request):
    return HttpResponse("OK")

urlpatterns = [
    path('', health_check, name='health_check'),
    path('admin/', admin.site.urls),
    path('api/vision/', include('ai_backend.api.vision.urls')),
    path('api/visage/', include('ai_backend.api.visage.urls')),
    path('api/tts/', include('ai_backend.api.tts.urls')),
    path('api/stt/', include('ai_backend.api.stt.urls')),
    path('api/translation/', include('ai_backend.api.translation.urls')),
    path('api/resume/', include('ai_backend.api.resume.urls')),
    path('api/vault/', include('ai_backend.api.vault.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)