from django.urls import path
from .views import BiometricRegistrationView, LiveAuthenticationView, VaultEntryViewSet

urlpatterns = [
    path('register/', BiometricRegistrationView.as_view(), name='biometric-register'),
    path('auth/', LiveAuthenticationView.as_view(), name='live-auth'),
    path('entries/', VaultEntryViewSet.as_view(), name='vault-entries'),
    path('entries/<uuid:entry_id>/', VaultEntryViewSet.as_view(), name='vault-entry-detail'),
]