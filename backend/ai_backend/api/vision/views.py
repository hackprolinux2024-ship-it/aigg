from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from pathlib import Path
import cv2
import os
from ai_backend.services.object_detection_simple import ObjectDetectionService

class ObjectDetectionView(APIView):
    def __init__(self):
        super().__init__()
        self.detection_service = ObjectDetectionService()

    def post(self, request):
        if 'image' not in request.FILES:
            return Response({
                'success': False,
                'error': 'No image file provided'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Sauvegarder le fichier uploadé
            image_file = request.FILES['image']
            temp_dir = Path('media/temp')
            os.makedirs(temp_dir, exist_ok=True)
            
            file_path = temp_dir / image_file.name
            with open(file_path, 'wb+') as destination:
                for chunk in image_file.chunks():
                    destination.write(chunk)

            # Détecter les objets
            detections, annotated_image = self.detection_service.detect_objects(str(file_path))

            # Sauvegarder l'image annotée
            output_path = temp_dir / f'detected_{image_file.name}'
            cv2.imwrite(str(output_path), annotated_image)

            # Nettoyer le fichier d'entrée
            os.remove(file_path)

            return Response({
                'success': True,
                'detections': detections,
                'annotated_image': f'/media/temp/detected_{image_file.name}'
            })

        except Exception as e:
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)