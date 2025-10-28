import os
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, JSONParser
from rest_framework import status
from ai_backend.services.document_summary import DocumentSummaryService


class DocumentSummaryView(APIView):
    """
    API view pour le résumé de documents et de texte.
    """
    parser_classes = (MultiPartParser, JSONParser)

    def __init__(self):
        super().__init__()
        self.summary_service = DocumentSummaryService()

    def post(self, request):
        # Traitement du texte direct
        text = request.data.get('text')
        if text:
            try:
                max_sentences = int(request.data.get('max_length', 3))
                result = self.summary_service.summarize_text(text, max_sentences=max_sentences)
                return Response(result)
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        # Traitement du fichier
        if 'document' not in request.FILES:
            return Response(
                {'error': 'Aucun texte ou document fourni'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Sauvegarde temporaire du document
            document_file = request.FILES['document']
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            
            temp_path = os.path.join(temp_dir, document_file.name)
            with open(temp_path, 'wb+') as destination:
                for chunk in document_file.chunks():
                    destination.write(chunk)
            
            # Résumé du document
            max_sentences = int(request.data.get('max_length', 3))
            result = self.summary_service.summarize(temp_path, max_sentences=max_sentences)
            
            # Nettoyage du fichier temporaire
            os.remove(temp_path)
            
            return Response(result)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )