import os
from pathlib import Path
import shutil
import torch
from transformers import (
    M2M100ForConditionalGeneration,
    M2M100Tokenizer,
    AutoTokenizer,
    BartForConditionalGeneration,
)
import whisper
from ultralytics import YOLO
from torch import serialization
from facenet_pytorch import InceptionResnetV1

# Autoriser le chargement sécurisé des modèles YOLO
serialization.add_safe_globals(['ultralytics.nn.tasks.DetectionModel'])

def download_models():
    """Télécharge tous les modèles nécessaires en local."""
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)

    print("Téléchargement des modèles...")
    
    # Modèle de traduction
    print("\nTéléchargement du modèle de traduction M2M100...")
    translation_dir = models_dir / "translation"
    translation_dir.mkdir(exist_ok=True)
    
    model_name = "facebook/m2m100_1.2B"  # Utilisation du modèle plus large
    print(f"Téléchargement de {model_name}...")
    tokenizer = M2M100Tokenizer.from_pretrained(model_name)
    model = M2M100ForConditionalGeneration.from_pretrained(model_name)
    
    print("Sauvegarde du modèle...")
    tokenizer.save_pretrained(translation_dir)
    model.save_pretrained(translation_dir)

    # Modèle de résumé
    print("\nTéléchargement du modèle de résumé BART...")
    summary_dir = models_dir / "summary"
    summary_dir.mkdir(exist_ok=True)
    
    model_name = "moussaKam/barthez-orangesum-title"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = BartForConditionalGeneration.from_pretrained(model_name)
    
    tokenizer.save_pretrained(summary_dir)
    model.save_pretrained(summary_dir)

    # Modèle STT (Whisper)
    print("\nTéléchargement du modèle Whisper...")
    stt_dir = models_dir / "stt"
    stt_dir.mkdir(exist_ok=True)
    whisper.load_model("medium")  # Se télécharge automatiquement dans ~/.cache/whisper

    # Modèle de reconnaissance faciale
    print("\nTéléchargement du modèle de reconnaissance faciale...")
    face_dir = models_dir / "face"
    face_dir.mkdir(exist_ok=True)
    InceptionResnetV1(pretrained='vggface2')  # Se télécharge automatiquement

    # Modèle de détection d'objets
    print("\nTéléchargement du modèle YOLOv8...")
    object_dir = models_dir / "object"
    object_dir.mkdir(exist_ok=True)
    
    # Télécharger YOLO directement dans notre dossier models
    import urllib.request
    yolo_url = "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt"
    yolo_path = object_dir / 'yolov8n.pt'
    if not yolo_path.exists():
        print(f"Téléchargement de {yolo_url}...")
        urllib.request.urlretrieve(yolo_url, yolo_path)

    print("\nTous les modèles ont été téléchargés avec succès!")

if __name__ == '__main__':
    download_models()