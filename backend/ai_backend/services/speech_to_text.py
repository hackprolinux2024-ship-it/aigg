import os
import speech_recognition as sr
from pydub import AudioSegment
from django.conf import settings


class SpeechToTextService:
    def __init__(self):
        """
        Initialise le service de transcription avec SpeechRecognition.
        """
        self.recognizer = sr.Recognizer()
        self.supported_formats = ['.wav', '.mp3', '.m4a', '.ogg']

    def transcribe(self, audio_path, language='fr-FR'):
        """
        Transcrit un fichier audio en texte.

        Args:
            audio_path (str or Path): Chemin vers le fichier audio
            language (str): Code langue pour l'API Google (ex: 'fr-FR')

        Returns:
            dict: Résultat de la transcription avec le texte et les métadonnées
        """
        temp_wav = None
        try:
            # Try to load the audio with pydub regardless of extension
            from pydub.effects import normalize as pydub_normalize
            import subprocess
            
            # Convertir n'importe quel format en WAV avec ffmpeg
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            wav_path = os.path.join(temp_dir, f"{os.path.splitext(os.path.basename(audio_path))[0]}_converted.wav")
            
            try:
                # Utiliser ffmpeg avec des paramètres plus robustes
                command = [
                    'ffmpeg',
                    '-y',  # Écraser le fichier existant
                    '-i', audio_path,  # Fichier d'entrée
                    '-vn',  # Ignorer la vidéo
                    '-acodec', 'pcm_s16le',  # Codec audio
                    '-ar', '16000',  # Sample rate
                    '-ac', '1',  # Mono
                    '-af', 'volume=1.5',  # Augmenter légèrement le volume
                    '-af', 'highpass=f=50,lowpass=f=8000',  # Filtres audio
                    '-map_metadata', '-1',  # Supprimer les métadonnées
                    wav_path
                ]
                
                # Exécuter ffmpeg et capturer la sortie
                result = subprocess.run(
                    command,
                    check=True,
                    capture_output=True,
                    text=True
                )
                
                if os.path.exists(wav_path) and os.path.getsize(wav_path) > 0:
                    audio_path = wav_path
                else:
                    raise ValueError("Le fichier converti est vide ou n'existe pas")
                    
            except subprocess.CalledProcessError as e:
                print(f"Commande ffmpeg: {' '.join(command)}")
                print(f"Sortie stderr: {e.stderr}")
                print(f"Sortie stdout: {e.stdout}")
                raise ValueError(f"Erreur lors de la conversion audio: {e.stderr}")
            
            try:
                audio = AudioSegment.from_wav(audio_path)
            except Exception as e:
                raise ValueError(f"Impossible de lire le fichier audio converti: {e}")

            # Normaliser et convertir en mono 16kHz
            audio = pydub_normalize(audio)
            if audio.channels > 1:
                audio = audio.set_channels(1)
            if audio.frame_rate != 16000:
                audio = audio.set_frame_rate(16000)

            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            temp_wav = os.path.join(temp_dir, f"{os.path.splitext(os.path.basename(audio_path))[0]}.wav")
            audio.export(temp_wav, format='wav')
            audio_path = temp_wav

            # Transcription avec SpeechRecognition
            with sr.AudioFile(str(audio_path)) as source:
                # Ajuster pour le bruit ambiant
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
                # Reconnaissance avec Google Speech Recognition (gratuit)
                text = self.recognizer.recognize_google(audio, language=language)

                return {
                    'success': True,
                    'text': text,
                    'language': language,
                    'segments': [
                        {
                            'text': text,
                            'start': 0,
                            'end': None,
                            'confidence': 0.9
                        }
                    ]
                }

        except sr.UnknownValueError:
            return {
                'success': False,
                'error': "L'audio n'a pas pu être compris"
            }
        except sr.RequestError as e:
            return {
                'success': False,
                'error': f"Erreur avec le service de reconnaissance vocale: {str(e)}"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            # Nettoyer le fichier temporaire créé
            if temp_wav and os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except:
                    pass