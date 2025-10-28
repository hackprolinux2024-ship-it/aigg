from django.urls import path
from . import views

app_name = 'tts'

urlpatterns = [
    path('convert/', views.text_to_speech, name='text_to_speech'),
]