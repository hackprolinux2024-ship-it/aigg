import os
import uuid
from gtts import gTTS
from django.conf import settings


class TTSService:
    def __init__(self):
        """
        Initialise le service de Text-to-Speech avec gTTS.
        """
        self.supported_languages = {
            'fr': 'French',
            'en': 'English',
            'es': 'Spanish',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ar': 'Arabic',
            'hi': 'Hindi',
            'zh': 'Chinese'
        }

    def text_to_speech(self, text, language='fr'):
        """
        Convertit du texte en parole en utilisant gTTS.
        
        Args:
            text (str): Le texte à convertir
            language (str): Code de langue (par exemple: 'fr', 'en', etc.)
            
        Returns:
            str: URL relative du fichier audio généré
        """
        try:
            if not text:
                raise ValueError("Le texte ne peut pas être vide")
            
            if language not in self.supported_languages:
                raise ValueError(f"Langue non supportée: {language}")
            
            # Créer le répertoire temporaire s'il n'existe pas
            output_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(output_dir, exist_ok=True)
            
            # Générer un nom de fichier unique
            output_filename = f'tts_{uuid.uuid4()}.mp3'
            output_path = os.path.join(output_dir, output_filename)
            
            # Convertir le texte en audio avec gTTS
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(output_path)
            
            # Retourner l'URL pour le frontend
            return f'http://localhost:8000/media/temp/{output_filename}'
            
        except Exception as e:
            raise Exception(f"Erreur lors de la conversion texte-voix: {str(e)}")