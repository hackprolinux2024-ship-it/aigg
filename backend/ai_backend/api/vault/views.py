from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from ..visage.models import KnownFace
from .models import BiometricUser, VaultEntry, BiometricAccessLog
from ai_backend.services.live_face_auth import LiveFaceAuthService
import json
import base64
import numpy as np
import cv2

class BiometricRegistrationView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Enregistre un nouvel utilisateur biométrique.
        Requiert une image de visage et un mot de passe administrateur.
        """
        try:
            # Vérifier le mot de passe administrateur
            admin_password = request.data.get('admin_password')
            if not request.user.check_password(admin_password):
                return Response(
                    {'error': 'Mot de passe administrateur incorrect'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Vérifier si l'utilisateur existe déjà
            if BiometricUser.objects.filter(user=request.user).exists():
                return Response(
                    {'error': 'Utilisateur biométrique déjà enregistré'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Créer le KnownFace
            image_data = request.data.get('face_image')
            if not image_data:
                return Response(
                    {'error': 'Image du visage requise'},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
            known_face = KnownFace.objects.create(
                name=f"vault_user_{request.user.username}",
                image=image_data
            )
            
            # Créer l'utilisateur biométrique
            biometric_user = BiometricUser.objects.create(
                user=request.user,
                face_id=known_face
            )
            
            return Response({
                'success': True,
                'message': 'Utilisateur biométrique enregistré avec succès'
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class LiveAuthenticationView(APIView):
    def post(self, request):
        """
        Authentifie un utilisateur via la reconnaissance faciale en direct.
        """
        try:
            # Décoder le frame de la webcam
            frame_data = request.data.get('frame')
            if not frame_data:
                return Response(
                    {'error': 'Frame vidéo requis'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Convertir le frame base64 en numpy array
            encoded_data = frame_data.split(',')[1]
            nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Vérifier le visage
            auth_service = LiveFaceAuthService()
            success, user_id, confidence = auth_service.verify_face(frame)
            
            if success:
                user = BiometricUser.objects.get(id=user_id)
                auth_service.log_access_attempt(user, True, request)
                
                return Response({
                    'success': True,
                    'user_id': user_id,
                    'confidence': confidence,
                    'token': request.auth  # JWT token si configuré
                })
            else:
                return Response({
                    'success': False,
                    'message': 'Authentification échouée'
                })
                
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class VaultEntryViewSet(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Liste les entrées du vault de l'utilisateur"""
        try:
            biometric_user = get_object_or_404(BiometricUser, user=request.user)
            entries = VaultEntry.objects.filter(user=biometric_user)
            
            return Response([{
                'id': str(entry.id),
                'title': entry.title,
                'created_at': entry.created_at,
                'updated_at': entry.updated_at
            } for entry in entries])
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def post(self, request):
        """Ajoute une nouvelle entrée au vault"""
        try:
            biometric_user = get_object_or_404(BiometricUser, user=request.user)
            
            # Vérifier la présence des données requises
            title = request.data.get('title')
            data = request.data.get('data')
            
            if not title or not data:
                return Response(
                    {'error': 'Titre et données requis'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Créer l'entrée cryptée
            entry = VaultEntry(user=biometric_user, title=title)
            entry.encrypt_data(json.dumps(data))
            entry.save()
            
            return Response({
                'success': True,
                'entry_id': str(entry.id)
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request, entry_id):
        """Supprime une entrée du vault"""
        try:
            biometric_user = get_object_or_404(BiometricUser, user=request.user)
            entry = get_object_or_404(VaultEntry, id=entry_id, user=biometric_user)
            entry.delete()
            
            return Response(status=status.HTTP_204_NO_CONTENT)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )