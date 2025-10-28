from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from pathlib import Path
import os
import time
import traceback
from ai_backend.services.speech_to_text import SpeechToTextService

class SpeechToTextView(APIView):
    def __init__(self):
        super().__init__()
        self.stt_service = SpeechToTextService()

    def post(self, request):
        if 'audio' not in request.FILES:
            return Response({
                'success': False,
                'error': 'No audio file provided'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Save uploaded file
            audio_file = request.FILES['audio']
            language = request.data.get('language', 'fr-FR')
            
            temp_dir = Path('media/temp')
            os.makedirs(temp_dir, exist_ok=True)

            # Ensure we have a valid audio file
            content_type = getattr(audio_file, 'content_type', '').lower()
            if not content_type.startswith('audio/'):
                return Response({
                    'success': False,
                    'error': 'Le fichier doit être un fichier audio'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Déterminer l'extension appropriée
            ext = '.raw'
            if 'webm' in content_type:
                ext = '.webm'
            elif 'wav' in content_type:
                ext = '.wav'
            elif 'mp4' in content_type or 'mpeg' in content_type:
                ext = '.mp4'
            elif 'ogg' in content_type:
                ext = '.ogg'

            filename = f"recording_{int(time.time())}{ext}"

            file_path = temp_dir / filename
            with open(file_path, 'wb+') as destination:
                for chunk in audio_file.chunks():
                    destination.write(chunk)

            # Transcribe audio
            result = self.stt_service.transcribe(str(file_path), language)

            # Clean up temporary file
            os.remove(file_path)

            return Response(result)

        except Exception as e:
            # Log full traceback for debugging
            tb = traceback.format_exc()
            print(tb)
            return Response({
                'success': False,
                'error': 'Internal server error',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)