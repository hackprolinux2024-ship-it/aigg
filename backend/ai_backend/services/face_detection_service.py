import face_recognition
import numpy as np
import cv2
from PIL import Image
import os
import base64
import io
from django.conf import settings

class FaceDetectionService:
    def __init__(self):
        """
        Initialise le service de détection de visages avec OpenCV et face_recognition
        """
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    def detect_faces(self, image_data):
        """
        Détecte et analyse les visages dans une image
        
        Args:
            image_data: Peut être une chaîne base64 ou un fichier image
            
        Returns:
            dict: Résultats de la détection avec positions, landmarks et embeddings
        """
        try:
            # Convertir l'image en format utilisable
            if isinstance(image_data, str):
                if ',' in image_data:
                    image_data = image_data.split(',')[1]
                image_bytes = base64.b64decode(image_data)
                image = Image.open(io.BytesIO(image_bytes))
            else:
                image = Image.open(image_data)

            # Convertir en RGB si nécessaire
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Convertir pour OpenCV et face_recognition
            image_array = np.array(image)
            image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)

            # Détection avec face_recognition
            face_locations = face_recognition.face_locations(image_array)
            face_landmarks = face_recognition.face_landmarks(image_array, face_locations)
            face_encodings = face_recognition.face_encodings(image_array, face_locations)

            # Préparation de l'image annotée
            annotated_image = image_bgr.copy()

            # Analyser chaque visage
            faces = []
            for location, landmarks, encoding in zip(face_locations, face_landmarks, face_encodings):
                top, right, bottom, left = location
                
                # Dessiner le rectangle du visage
                cv2.rectangle(annotated_image, (left, top), (right, bottom), (0, 255, 0), 2)

                # Dessiner les points de repère
                for feature, points in landmarks.items():
                    for point in points:
                        cv2.circle(annotated_image, point, 2, (0, 0, 255), -1)

                faces.append({
                    'location': {
                        'top': top,
                        'right': right,
                        'bottom': bottom,
                        'left': left
                    },
                    'landmarks': landmarks,
                    'embedding': encoding.tolist()
                })

            # Sauvegarder l'image annotée
            if faces:
                output_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
                os.makedirs(output_dir, exist_ok=True)
                
                output_filename = f'detected_face_{len(faces)}_{os.urandom(4).hex()}.jpg'
                output_path = os.path.join(output_dir, output_filename)
                cv2.imwrite(output_path, annotated_image)
                
                annotated_image_url = f'/media/temp/{output_filename}'
            else:
                annotated_image_url = None

            return {
                'success': True,
                'faces': faces,
                'count': len(faces),
                'annotated_image': annotated_image_url
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }