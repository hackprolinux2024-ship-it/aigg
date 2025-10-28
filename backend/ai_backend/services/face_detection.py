import os
import cv2
import numpy as np
import torch
from PIL import Image
import face_recognition
from pathlib import Path
from django.conf import settings
from .model_loader import model_loader
from ai_backend.api.visage.models import KnownFace
import pickle


class FaceDetectionService:
    def __init__(self):
        """
        Initialise le service de détection de visages avec MTCNN, FaceNet et face_recognition.
        """
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.mtcnn, self.facenet = model_loader.get_face_models()
        
        # Charger les visages connus
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_known_faces()
        
    def load_known_faces(self):
        """Charge les visages connus depuis la base de données"""
        known_faces = KnownFace.objects.all()
        self.known_face_encodings = []
        self.known_face_names = []
        
        for face in known_faces:
            self.known_face_encodings.append(pickle.loads(face.face_encoding))
            self.known_face_names.append(face.name)

    def detect_faces(self, image_path, mode='file'):
        """
        Détecte et reconnaît les visages dans une image.
        
        Args:
            image_path (str): Chemin vers l'image à analyser ou frame de webcam
            mode (str): 'file' pour une image sur disque, 'frame' pour une frame de webcam
            
        Returns:
            dict: Résultats de la détection avec les positions des visages,
                 leurs caractéristiques et l'image annotée
        """
        try:
            # Charger l'image selon le mode
            if mode == 'file':
                image = Image.open(image_path)
            else:  # mode == 'frame'
                image = Image.fromarray(cv2.cvtColor(image_path, cv2.COLOR_BGR2RGB))
            
            # Utiliser face_recognition pour la détection
            if mode == 'file':
                face_image = cv2.imread(image_path)
                rgb_frame = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
            else:
                rgb_frame = cv2.cvtColor(image_path, cv2.COLOR_BGR2RGB)
                
            # Détecter les visages avec face_recognition
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            face_names = []
            
            # Reconnaître chaque visage
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(
                    self.known_face_encodings,
                    face_encoding,
                    tolerance=0.6
                )
                name = "Inconnu"
                
                if True in matches:
                    first_match_index = matches.index(True)
                    name = self.known_face_names[first_match_index]
                    
                face_names.append(name)
            
            if not face_locations:
                return {
                    'num_faces': 0,
                    'faces': [],
                    'annotated_image': None
                }
            
            # Préparer l'image pour l'annotation
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Traiter les résultats de face_recognition
            results = []
            for i, (top, right, bottom, left) in enumerate(face_locations):
                # Calculer l'embedding avec FaceNet si nécessaire
                face = image.crop((left, top, right, bottom))
                face = face.resize((160, 160))
                face = torch.FloatTensor(np.array(face)).permute(2, 0, 1).unsqueeze(0)
                face = face.to(self.device)
                
                with torch.no_grad():
                    embedding = self.facenet(face).cpu().numpy()[0]
                
                # Ajouter les résultats
                face_data = {
                    'location': {
                        'top': top,
                        'right': right,
                        'bottom': bottom,
                        'left': left
                    },
                    'confidence': 1.0,  # face_recognition ne donne pas de score de confiance
                    'embedding': embedding.tolist(),
                    'name': face_names[i] if i < len(face_names) else "Inconnu"
                }
                results.append(face_data)
                
                # Annoter l'image
                cv2.rectangle(cv_image, (left, top), (right, bottom), (0, 255, 0), 2)
                
                # Ajouter le nom
                cv2.putText(cv_image, face_names[i], (left, top - 10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Sauvegarder l'image annotée
            output_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(output_dir, exist_ok=True)
            
            output_filename = os.path.basename(image_path)
            output_path = os.path.join(output_dir, f'detected_{output_filename}')
            cv2.imwrite(output_path, cv_image)
            
            # Convertir au format attendu par le frontend
            normalized_faces = []
            image_height = rgb_frame.shape[0]
            image_width = rgb_frame.shape[1]
            
            for face in results:
                # Normaliser les coordonnées entre 0 et 1
                normalized_faces.append({
                    'location': [
                        face['location']['left'] / image_width,    # x
                        face['location']['top'] / image_height,    # y
                        face['location']['right'] / image_width,   # x2
                        face['location']['bottom'] / image_height  # y2
                    ],
                    'confidence': face['confidence'],
                    'name': face['name']
                })
            
            return {
                'success': True,
                'faces': normalized_faces,
                'annotated_image': f'/media/temp/detected_{output_filename}'
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de la détection des visages: {str(e)}")