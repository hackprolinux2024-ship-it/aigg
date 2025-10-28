import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_backend.settings')
django.setup()

import cv2
import numpy as np
import face_recognition
from PIL import Image
from ai_backend.services.face_detection import FaceDetectionService

def test_complete_face_detection():
    print("1. Test de création d'une image avec un visage...")
    # Créer une image test
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    # Dessiner un "visage" simple (oval blanc)
    cv2.ellipse(img, (150, 150), (60, 80), 0, 0, 360, (255, 255, 255), -1)
    # Ajouter des "yeux"
    cv2.circle(img, (120, 130), 10, (0, 0, 0), -1)
    cv2.circle(img, (180, 130), 10, (0, 0, 0), -1)
    # Ajouter une "bouche"
    cv2.ellipse(img, (150, 180), (30, 10), 0, 0, 360, (0, 0, 0), -1)
    
    # Sauvegarder l'image test
    test_image_path = "test_face.jpg"
    cv2.imwrite(test_image_path, img)
    print("Image test créée:", test_image_path)

    print("\n2. Test de face_recognition de base...")
    # Test face_recognition
    image = face_recognition.load_image_file(test_image_path)
    face_locations = face_recognition.face_locations(image)
    print("Locations de visages trouvées:", face_locations)

    print("\n3. Test du service complet de détection...")
    # Test du service complet
    try:
        service = FaceDetectionService()
        
        # Test MTCNN directement
        print("Test MTCNN directement...")
        image = Image.open(test_image_path)
        boxes, probs, points = service.mtcnn.detect(image, landmarks=True)
        print("MTCNN boxes:", boxes)
        print("MTCNN probabilities:", probs)
        
        # Test du service complet
        results = service.detect_faces(test_image_path)
        print("Résultats du service:", results)
        return True
    except Exception as e:
        print(f"Erreur lors du test du service: {str(e)}")
        return False

if __name__ == "__main__":
    print("=== Démarrage du test complet de détection de visage ===")
    test_complete_face_detection()