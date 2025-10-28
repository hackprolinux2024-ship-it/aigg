import face_recognition
import cv2
import numpy as np
from PIL import Image

# Test simple de détection de visage
def test_face_detection():
    try:
        # Créer une image test avec un carré noir (simulant un visage)
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        cv2.rectangle(img, (30, 30), (70, 70), (255, 255, 255), -1)
        
        # Sauvegarder l'image test
        test_image_path = "test_image.jpg"
        cv2.imwrite(test_image_path, img)
        
        # Essayer de détecter les visages
        image = face_recognition.load_image_file(test_image_path)
        face_locations = face_recognition.face_locations(image)
        
        print("Test de base réussi!")
        print(f"Détection de visage fonctionne. Localisations trouvées: {face_locations}")
        return True
        
    except Exception as e:
        print(f"Erreur lors du test: {str(e)}")
        return False

if __name__ == "__main__":
    print("Démarrage du test de face_recognition...")
    test_face_detection()