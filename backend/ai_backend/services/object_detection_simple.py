from ultralytics import YOLO
import cv2
import numpy as np
import os
from django.conf import settings

class ObjectDetectionService:
    def __init__(self):
        """
        Initialise le service de détection d'objets avec YOLOv8.
        """
        model_path = os.path.join(settings.BASE_DIR, 'yolov8n.pt')
        self.model = YOLO(model_path)

    def detect_objects(self, image_path):
        """
        Détecte les objets dans une image.
        
        Args:
            image_path (str): Chemin vers l'image à analyser
            
        Returns:
            tuple: (liste des détections, image annotée)
        """
        try:
            # Faire la prédiction
            results = self.model(image_path)[0]
            
            # Lire l'image pour l'annotation
            image = cv2.imread(image_path)
            
            # Préparer les détections
            detections = []
            
            # Parcourir les détections
            for box in results.boxes:
                # Coordonnées de la boîte
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                label = results.names[class_id]
                
                # Normaliser les coordonnées entre 0 et 1
                height, width = image.shape[:2]
                detection = {
                    'label': label,
                    'confidence': round(confidence, 3),
                    'bbox': [
                        x1 / width,   # x normalisé
                        y1 / height,  # y normalisé
                        x2 / width,   # x2 normalisé
                        y2 / height   # y2 normalisé
                    ]
                }
                detections.append(detection)
                
                # Dessiner sur l'image
                cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                cv2.putText(image, f'{label} {confidence:.2f}', 
                           (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.9, (0, 255, 0), 2)
            
            return detections, image
            
        except Exception as e:
            raise Exception(f"Erreur lors de la détection d'objets : {str(e)}")