from django.urls import path
from . import views

app_name = 'resume'

urlpatterns = [
    path('summarize/', views.DocumentSummaryView.as_view(), name='summarize_document'),
]