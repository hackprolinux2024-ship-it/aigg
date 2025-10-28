from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from ai_backend.services.translation import TranslationService

@api_view(['POST'])
def translate_text(request):
    """
    Endpoint pour la traduction de texte.
    """
    if 'text' not in request.data:
        return Response(
            {'error': 'Aucun texte fourni'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        text = request.data['text']
        source_lang = request.data.get('source_lang', 'fr')
        target_lang = request.data.get('target_lang', 'en')
        
        translation_service = TranslationService()
        result = translation_service.translate_text(text, target_lang=target_lang, source_lang=source_lang)
        
        if not result['success']:
            return Response(
                {'error': result['error']},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
        return Response(result)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )