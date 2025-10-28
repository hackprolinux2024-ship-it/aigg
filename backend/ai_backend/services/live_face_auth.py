import cv2
import face_recognition
import numpy as np
from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings
from ai_backend.api.vault.models import BiometricUser, BiometricAccessLog
from ai_backend.services.face_detection import FaceDetectionService

class LiveFaceAuthService:
    def __init__(self):
        self.face_service = FaceDetectionService()
        self.confidence_threshold = 0.8
        self.max_failed_attempts = 3
        self.lockout_duration = timedelta(minutes=15)
        
    def start_auth_session(self, request):
        """Démarre une session d'authentification et retourne un token temporaire"""
        session_token = self.generate_session_token()
        # Stocker le token en cache avec une expiration
        return session_token
        
    def verify_face(self, frame, user_id=None):
        """
        Vérifie un frame vidéo pour l'authentification.
        
        Args:
            frame: Image numpy array de la webcam
            user_id: ID spécifique à vérifier, ou None pour vérifier tous les utilisateurs
            
        Returns:
            (success, user_id, confidence) ou (False, None, 0) si échec
        """
        try:
            # Convertir le frame en RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Détecter les visages
            face_locations = face_recognition.face_locations(rgb_frame)
            if not face_locations:
                return False, None, 0
            
            # Ne prendre que le plus grand visage (le plus proche)
            face_location = max(face_locations, key=lambda rect: (rect[2]-rect[0])*(rect[3]-rect[1]))
            face_encoding = face_recognition.face_encodings(rgb_frame, [face_location])[0]
            
            # Récupérer les utilisateurs actifs
            if user_id:
                users = BiometricUser.objects.filter(
                    id=user_id,
                    is_active=True,
                    lockout_until__isnull=True
                )
            else:
                users = BiometricUser.objects.filter(
                    is_active=True,
                    lockout_until__isnull=True
                )
            
            # Vérifier chaque utilisateur
            best_match = (None, 0)
            for user in users:
                known_encoding = face_recognition.load_image_file(user.face_id.image.path)
                known_encoding = face_recognition.face_encodings(known_encoding)[0]
                
                # Calculer la similarité
                face_distance = face_recognition.face_distance([known_encoding], face_encoding)[0]
                confidence = 1 - face_distance
                
                if confidence > self.confidence_threshold and confidence > best_match[1]:
                    best_match = (user, confidence)
            
            if best_match[0]:
                return True, best_match[0].id, best_match[1]
            
            return False, None, 0
            
        except Exception as e:
            print(f"Erreur lors de la vérification faciale: {str(e)}")
            return False, None, 0
            
    def log_access_attempt(self, user, success, request):
        """Enregistre une tentative d'accès"""
        log = BiometricAccessLog.objects.create(
            user=user,
            success=success,
            action='login' if success else 'failed_attempt',
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        if not success:
            user.failed_attempts += 1
            if user.failed_attempts >= self.max_failed_attempts:
                user.lockout_until = timezone.now() + self.lockout_duration
            user.save()
        else:
            user.failed_attempts = 0
            user.last_login = timezone.now()
            user.save()
            
    def get_client_ip(self, request):
        """Récupère l'IP du client en tenant compte des proxys"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')