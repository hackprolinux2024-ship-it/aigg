import speech_recognition as sr
from pydub import AudioSegment
import os
from pydub.effects import normalize
import os
from pathlib import Path
import magic
from django.conf import settings

class SpeechToTextService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Ajuster les paramètres du recognizer pour améliorer la reconnaissance
        self.recognizer.energy_threshold = 300  # Augmenter pour réduire la sensibilité au bruit
        self.recognizer.dynamic_energy_threshold = True  # Ajuster automatiquement le seuil
        self.recognizer.pause_threshold = 0.8  # Réduire pour des phrases plus courtes
        
        self.temp_dir = Path(settings.MEDIA_ROOT) / 'temp'
        os.makedirs(self.temp_dir, exist_ok=True)
        
        self.supported_languages = {
            'fr-FR': 'Français',
            'en-US': 'English (US)',
            'en-GB': 'English (UK)',
            'es-ES': 'Español',
            'de-DE': 'Deutsch',
            'it-IT': 'Italiano',
            'pt-PT': 'Português',
            'ru-RU': 'Русский',
            'ar-SA': 'العربية',
            'zh-CN': '中文'
        }
        self.temp_dir = Path('media/temp')
        os.makedirs(self.temp_dir, exist_ok=True)
        """
        Convertit n'importe quel format audio en WAV avec normalisation.
        
        Args:
            audio_file: Chemin vers le fichier audio à convertir
            
        Returns:
            Path: Chemin vers le fichier WAV converti
        """
    def convert_to_wav(self, audio_file):
        """Convert any audio format to WAV."""
        # Detect file type
        file_type = magic.from_file(str(audio_file), mime=True)
        
            audio = AudioSegment.from_wav(audio_file)
        if 'wav' in file_type:
            return audio_file
        elif 'mpeg' in file_type or 'mp3' in file_type:
            audio = AudioSegment.from_mp3(audio_file)
        elif 'm4a' in file_type or 'mp4' in file_type:
            audio = AudioSegment.from_file(audio_file, format="m4a")
        elif 'ogg' in file_type:
            audio = AudioSegment.from_ogg(audio_file)
        else:
        # Normaliser l'audio pour améliorer la qualité
        audio = normalize(audio)
        
        # Convertir en mono si stéréo
        if audio.channels > 1:
            audio = audio.set_channels(1)
        
        # Ajuster le taux d'échantillonnage si nécessaire
        if audio.frame_rate != 16000:
            audio = audio.set_frame_rate(16000)
            raise ValueError(f"Unsupported audio format: {file_type}")

        # Convert to WAV
        wav_path = self.temp_dir / f"{Path(audio_file).stem}.wav"
        audio.export(str(wav_path), format="wav")
        return wav_path

        """
        Transcrit un fichier audio en texte.
        
        Args:
            audio_file: Chemin vers le fichier audio à transcrire
            language: Code de langue (par défaut: 'fr-FR')
            
        Returns:
            dict: Résultat de la transcription avec texte et métadonnées
        """
        if language not in self.supported_languages:
            return {
                'success': False,
                'error': f"Langue non supportée: {language}",
                'text': None,
                'language': language
            }

    def transcribe(self, audio_file, language='fr-FR'):
        try:
            # Convert to WAV if needed
            wav_file = self.convert_to_wav(audio_file)

            # Load the audio file
                # Ajuster pour le bruit ambiant
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
            with sr.AudioFile(str(wav_file)) as source:
                # Record the audio
                audio = self.recognizer.record(source)
                try:
                    # Essayer d'abord avec Google Cloud Speech
                    text = self.recognizer.recognize_google_cloud(
                        audio,
                        language=language,
                        preferred_phrases=['bonjour', 'merci', 'au revoir']  # Mots courants pour améliorer la reconnaissance
                    )
                except:
                    # Retomber sur l'API Google standard si Cloud échoue
                    text = self.recognizer.recognize_google(
                        audio,
                        language=language
                    )
                )

                return {
                    'success': True,
                    'language': language,
                    'confidence': 0.9  # Google ne fournit pas de score de confiance
                    'language': language
                }

        except sr.UnknownValueError:
            return {
                'error': "La parole n'a pas pu être reconnue. Essayez de parler plus clairement ou de réduire le bruit ambiant.",
                'error': "La parole n'a pas pu être reconnue",
                'text': None,
                'language': language
            }
        except sr.RequestError as e:
            return {
                'error': f"Erreur de connexion au service de reconnaissance vocale. Vérifiez votre connexion Internet.",
                'error': f"Erreur lors de la requête au service de reconnaissance vocale: {str(e)}",
                'text': None,
                'language': language
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'text': None,
                'language': language
            }
        finally:
            # Clean up temporary files
            if 'wav_file' in locals() and wav_file != audio_file:
                try:
                    os.remove(wav_file)
                except:
                    pass