from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse
import os
from django.conf import settings
from ...services.tts import TTSService


@api_view(['POST'])
def text_to_speech(request):
    """
    Endpoint pour la conversion de texte en voix.
    """
    print("Received TTS request:", request.data)
    if 'text' not in request.data:
        print("No text provided in request")
        return Response(
            {'error': 'Aucun texte fourni'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        text = request.data['text']
        language = request.data.get('language', 'fr')
        
        tts_service = TTSService()
        output_path = tts_service.text_to_speech(text, language)
        
        return Response({
            'audio_url': output_path,
            'text': text,
            'language': language
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )