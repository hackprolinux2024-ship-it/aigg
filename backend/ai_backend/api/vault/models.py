from django.db import models
from django.contrib.auth.models import User
from ai_backend.api.visage.models import KnownFace
import uuid
from cryptography.fernet import Fernet
from django.conf import settings
import os

class BiometricUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    face_id = models.OneToOneField(KnownFace, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    last_login = models.DateTimeField(null=True, blank=True)
    failed_attempts = models.IntegerField(default=0)
    lockout_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'biometric_users'

class VaultEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(BiometricUser, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    encrypted_data = models.TextField()
    encryption_key = models.BinaryField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @classmethod
    def generate_key(cls):
        return Fernet.generate_key()
    
    def encrypt_data(self, data):
        key = self.generate_key()
        f = Fernet(key)
        self.encrypted_data = f.encrypt(data.encode()).decode()
        self.encryption_key = key
        
    def decrypt_data(self):
        f = Fernet(self.encryption_key)
        return f.decrypt(self.encrypted_data.encode()).decode()
    
    class Meta:
        db_table = 'vault_entries'
        ordering = ['-updated_at']

class BiometricAccessLog(models.Model):
    user = models.ForeignKey(BiometricUser, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    action = models.CharField(max_length=50)  # login, logout, failed_attempt
    success = models.BooleanField()
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    
    class Meta:
        db_table = 'biometric_access_logs'
        ordering = ['-timestamp']