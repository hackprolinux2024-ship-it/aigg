import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_backend.settings')
django.setup()

import face_recognition
import cv2
import numpy as np
from PIL import Image
from ai_backend.services.face_detection import FaceDetectionService

def test_real_face_detection():
    # Créer une image de test avec un visage plus réaliste
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    
    # Dessiner un visage plus réaliste avec des dégradés
    # Fond du visage (couleur chair)
    cv2.ellipse(img, (150, 150), (80, 100), 0, 0, 360, (213, 182, 155), -1)
    
    # Ombres du visage
    cv2.ellipse(img, (150, 150), (70, 90), 0, 0, 360, (192, 164, 140), -1)
    
    # Yeux
    cv2.ellipse(img, (120, 130), (15, 8), 0, 0, 360, (255, 255, 255), -1)
    cv2.ellipse(img, (180, 130), (15, 8), 0, 0, 360, (255, 255, 255), -1)
    cv2.circle(img, (120, 130), 5, (50, 50, 50), -1)
    cv2.circle(img, (180, 130), 5, (50, 50, 50), -1)
    
    # Sourcils
    cv2.line(img, (105, 110), (135, 115), (50, 50, 50), 3)
    cv2.line(img, (165, 115), (195, 110), (50, 50, 50), 3)
    
    # Nez
    cv2.line(img, (150, 130), (150, 170), (192, 164, 140), 2)
    
    # Bouche
    cv2.ellipse(img, (150, 180), (30, 10), 0, 0, 180, (169, 109, 137), -1)
    
    # Contour du visage
    cv2.ellipse(img, (150, 150), (80, 100), 0, 0, 360, (192, 164, 140), 2)
    
    # Sauvegarder l'image test
    test_image_path = "test_real_face.jpg"
    cv2.imwrite(test_image_path, img)
    print("Image test créée:", test_image_path)

    print("\n1. Test de face_recognition de base...")
    image = face_recognition.load_image_file(test_image_path)
    face_locations = face_recognition.face_locations(image)
    print("Locations de visages trouvées:", face_locations)

    print("\n2. Test du service complet de détection...")
    try:
        service = FaceDetectionService()
        
        # Test MTCNN directement
        print("Test MTCNN directement...")
        image = Image.open(test_image_path)
        boxes, probs, points = service.mtcnn.detect(image, landmarks=True)
        print("MTCNN boxes:", boxes)
        print("MTCNN probabilities:", probs)
        print("MTCNN landmarks:", points)
        
        # Test du service complet
        results = service.detect_faces(test_image_path)
        print("\nRésultats du service:", results)
        return True
    except Exception as e:
        print(f"Erreur lors du test du service: {str(e)}")
        return False

if __name__ == "__main__":
    print("=== Démarrage du test de détection avec visage réaliste ===")
    test_real_face_detection()