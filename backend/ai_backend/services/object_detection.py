import os
import cv2
import torch
import numpy as np
from PIL import Image
from django.conf import settings
from .model_loader import model_loader


class ObjectDetectionService:
    def __init__(self):
        """
        Initialise le service de détection d'objets avec YOLOv8.
        """
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = model_loader.get_object_detector()

    def detect_objects(self, image_path, confidence_threshold=0.25):
        """
        Détecte les objets dans une image.
        
        Args:
            image_path (str): Chemin vers l'image à analyser
            confidence_threshold (float): Seuil de confiance pour la détection (0-1)
            
        Returns:
            dict: Résultats de la détection avec les objets détectés et l'image annotée
        """
        try:
            # Effectuer la détection
            results = self.model(image_path, conf=confidence_threshold)
            
            # Extraire les détections
            detections = []
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    # Coordonnées et confiance
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0].cpu().numpy())
                    class_id = int(box.cls[0].cpu().numpy())
                    label = result.names[class_id]

                    detection = {
                        'label': label,
                        'confidence': confidence,
                        'bbox': [int(x1), int(y1), int(x2), int(y2)]
                    }
                    detections.append(detection)
            
            # Sauvegarder l'image annotée
            output_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(output_dir, exist_ok=True)
            
            output_filename = os.path.basename(image_path)
            output_path = os.path.join(output_dir, f'detected_objects_{output_filename}')
            
            # Générer l'image annotée avec les détections
            image = cv2.imread(str(image_path))
            for detection in detections:
                x1, y1, x2, y2 = detection['bbox']
                label = f"{detection['label']} {detection['confidence']:.2f}"
                
                # Dessiner la boîte
                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Ajouter le label
                cv2.putText(
                    image,
                    label,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2
                )
            
            cv2.imwrite(output_path, image)
            
            return {
                'success': True,
                'detections': detections,
                'annotated_image': f'/media/temp/detected_objects_{output_filename}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }