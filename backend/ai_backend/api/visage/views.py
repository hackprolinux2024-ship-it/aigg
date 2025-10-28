import os
from django.conf import settings
from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from ai_backend.services.face_detection import FaceDetectionService
from .models import KnownFace
import face_recognition
import pickle


class KnownFaceView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    
    def get(self, request):
        """Liste tous les visages connus"""
        faces = KnownFace.objects.all()
        data = [{
            'id': face.id,
            'name': face.name,
            'image': request.build_absolute_uri(face.image.url),
            'created_at': face.created_at
        } for face in faces]
        return Response(data)
    
    def post(self, request):
        """Ajoute un nouveau visage connu"""
        if 'image' not in request.FILES or 'name' not in request.data:
            return Response(
                {'error': 'Image et nom requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            image_file = request.FILES['image']
            name = request.data['name']
            
            # Sauvegarder temporairement l'image
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, image_file.name)
            
            with open(temp_path, 'wb+') as destination:
                for chunk in image_file.chunks():
                    destination.write(chunk)
            
            # Détecter et encoder le visage
            image = face_recognition.load_image_file(temp_path)
            face_encodings = face_recognition.face_encodings(image)
            
            if not face_encodings:
                os.remove(temp_path)
                return Response(
                    {'error': 'Aucun visage détecté dans l\'image'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Créer l'entrée dans la base de données
            face = KnownFace(name=name)
            face.image.save(image_file.name, image_file)
            face.face_encoding = pickle.dumps(face_encodings[0])
            face.save()
            
            # Nettoyer
            os.remove(temp_path)
            
            return Response({
                'id': face.id,
                'name': face.name,
                'image': request.build_absolute_uri(face.image.url),
                'created_at': face.created_at
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    def delete(self, request, face_id):
        """Supprime un visage connu"""
        try:
            face = KnownFace.objects.get(id=face_id)
            face.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except KnownFace.DoesNotExist:
            return Response(
                {'error': 'Visage non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )


class FaceDetectionView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    
    def post(self, request):
        """
        Endpoint pour la détection de visages dans une image.
        """
        if 'image' not in request.FILES:
            return Response(
                {'error': 'Aucune image fournie'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Sauvegarde temporaire de l'image
            image_file = request.FILES['image']
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            
            temp_path = os.path.join(temp_dir, image_file.name)
            with open(temp_path, 'wb+') as destination:
                for chunk in image_file.chunks():
                    destination.write(chunk)
            
            # Détection des visages
            face_service = FaceDetectionService()
            results = face_service.detect_faces(temp_path)
            
            # Nettoyage du fichier temporaire original
            os.remove(temp_path)
            
            return Response(results)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AddKnownFaceView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    
    def post(self, request):
        """Ajoute un nouveau visage connu"""
        if 'image' not in request.FILES or 'name' not in request.data:
            return Response(
                {'error': 'Image et nom requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            image_file = request.FILES['image']
            name = request.data['name']
            
            # Sauvegarder temporairement l'image
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, image_file.name)
            
            with open(temp_path, 'wb+') as destination:
                for chunk in image_file.chunks():
                    destination.write(chunk)
            
            # Détecter et encoder le visage
            image = face_recognition.load_image_file(temp_path)
            face_encodings = face_recognition.face_encodings(image)
            
            if not face_encodings:
                os.remove(temp_path)
                return Response(
                    {'error': 'Aucun visage détecté dans l\'image'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Créer l'entrée dans la base de données
            face = KnownFace(name=name)
            face.image.save(image_file.name, image_file)
            face.face_encoding = pickle.dumps(face_encodings[0])
            face.save()
            
            # Nettoyer
            os.remove(temp_path)
            
            return Response({
                'success': True,
                'message': 'Visage ajouté avec succès',
                'face': {
                    'id': face.id,
                    'name': face.name,
                    'image': request.build_absolute_uri(face.image.url),
                    'created_at': face.created_at
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {
                    'success': False,
                    'error': str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )