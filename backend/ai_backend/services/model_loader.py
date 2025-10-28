import os
from pathlib import Path
import torch
import pyttsx3
from facenet_pytorch import MTCNN, InceptionResnetV1
from ultralytics import YOLO

class ModelLoader:
    """Gère le chargement et la mise en cache des modèles AI."""
    
    def __init__(self):
        self.base_dir = Path(__file__).resolve().parent.parent.parent
        self.models_dir = self.base_dir / "models"
        self.models_dir.mkdir(exist_ok=True)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Initialisation de ModelLoader avec base_dir={self.base_dir}")
        
        # Chemins des modèles
        self.face_detection_path = self.models_dir / "face"
        self.object_detection_path = self.models_dir / "object"

        # Cache des modèles
        self._face_detector = None
        self._face_recognizer = None
        self._object_detector = None



    def get_face_models(self):
        """Charge les modèles de détection et reconnaissance faciale."""
        if self._face_detector is None or self._face_recognizer is None:
            print("Chargement des modèles de visage...")
            self._face_detector = MTCNN(
                image_size=160,
                margin=0,
                min_face_size=20,
                thresholds=[0.3, 0.4, 0.4],  # Seuils plus permissifs
                factor=0.709,
                device=self.device
            )
            self._face_recognizer = InceptionResnetV1(
                pretrained='vggface2'
            ).eval().to(self.device)
            
        return self._face_detector, self._face_recognizer

    def get_object_detector(self):
        """Charge le modèle de détection d'objets YOLOv8 depuis le stockage local."""
        if self._object_detector is None:
            print("Chargement du modèle de détection d'objets depuis le stockage local...")
            model_path = self.object_detection_path / "yolov8n.pt"
            if not model_path.exists():
                raise RuntimeError(f"Modèle YOLOv8 non trouvé : {model_path}\nVeuillez exécuter download_models.py d'abord.")
            try:
                self._object_detector = YOLO(str(model_path), task='detect')
            except Exception as e:
                raise RuntimeError(f"Impossible de charger le modèle de détection d'objets: {str(e)}") from e
            
        return self._object_detector

# Instance globale du chargeur de modèles
model_loader = ModelLoader()