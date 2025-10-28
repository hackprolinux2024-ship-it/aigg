from django.urls import path
from .views import SpeechToTextView

urlpatterns = [
    path('transcribe/', SpeechToTextView.as_view(), name='transcribe'),
]