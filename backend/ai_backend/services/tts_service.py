import os
from .model_loader import model_loader

class TextToSpeechService:
    def __init__(self):
        """Initialise le service TTS."""
        self.engine = model_loader.get_tts_model()
        self.temp_dir = os.path.join('media', 'temp')
        os.makedirs(self.temp_dir, exist_ok=True)

    def synthesize(self, text, lang='fr'):
        """
        Convertit le texte en parole et sauvegarde le résultat dans un fichier audio.
        
        Args:
            text (str): Le texte à convertir
            lang (str): Le code de langue (par défaut 'fr')
            
        Returns:
            dict: Le résultat avec le chemin du fichier audio ou l'erreur
        """
        try:
            # Créer le fichier de sortie
            temp_path = os.path.join(self.temp_dir, 'output.wav')
            
            # Synthétiser la voix
            self.engine.save_to_file(text, temp_path)
            self.engine.runAndWait()
            
            return {
                'success': True,
                'file_path': temp_path
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }