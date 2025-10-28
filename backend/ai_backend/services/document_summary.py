import re


class DocumentSummaryService:
    def __init__(self):
        """
        Initialise le service de résumé avec une approche simple.
        """
        self.stop_words = {'le', 'la', 'les', 'un', 'une', 'des', 'et', 'ou', 'mais', 'donc',
                          'car', 'de', 'à', 'ce', 'ces', 'cette', 'en', 'dans', 'sur', 'pour'}

    def summarize_text(self, text, max_sentences=3):
        """
        Résume un texte fourni directement.
        
        Args:
            text (str): Texte à résumer
            max_sentences (int): Nombre maximum de phrases dans le résumé
            
        Returns:
            dict: Résultat du résumé avec le texte résumé et les métadonnées
        """
        try:
            # Divise le texte en phrases (simplement par les points)
            sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
            
            if not sentences:
                return {
                    'success': True,
                    'summary': text,
                    'original_length': len(text),
                    'summary_length': len(text)
                }
            
            # Prend les premières phrases comme résumé
            summary_sentences = sentences[:max_sentences]
            summary = '. '.join(summary_sentences) + '.'

            return {
                'success': True,
                'summary': summary,
                'original_length': len(text),
                'summary_length': len(summary)
            }

        except Exception as e:
            raise Exception(f"Erreur lors du résumé du texte: {str(e)}")

    def summarize(self, document_path, max_sentences=3):
        """
        Résume un document texte.
        
        Args:
            document_path (str): Chemin vers le document à résumer
            max_sentences (int): Nombre maximum de phrases dans le résumé
            
        Returns:
            dict: Résultat du résumé avec le texte résumé et les métadonnées
        """
        try:
            # Pour l'instant, on ne gère que les fichiers texte
            with open(document_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Utiliser la même fonction que pour le texte direct
            return self.summarize_text(content, max_sentences)
            
        except Exception as e:
            raise Exception(f"Erreur lors du résumé du document: {str(e)}")