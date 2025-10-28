from googletrans import Translator
import httpcore._exceptions


class TranslationService:
    def __init__(self):
        """
        Initialise le service de traduction avec googletrans.
        """
        self.translator = Translator(service_urls=['translate.google.com'])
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

    def translate_text(self, text, target_lang='en', source_lang='fr'):
        """
        Traduit un texte vers la langue cible en utilisant googletrans.
        
        Args:
            text (str): Le texte à traduire
            target_lang (str): Code de la langue cible (par défaut: 'en')
            source_lang (str): Code de la langue source (par défaut: 'fr')
        
        Returns:
            dict: Résultat de la traduction avec texte traduit et métadonnées
        """
        try:
            if not text:
                return {
                    'success': False,
                    'error': 'Le texte ne peut pas être vide'
                }
            
            # Vérifier si les langues sont supportées
            if target_lang not in self.supported_languages:
                return {
                    'success': False,
                    'error': f'Langue cible non supportée: {target_lang}'
                }
            
            if source_lang not in self.supported_languages:
                return {
                    'success': False,
                    'error': f'Langue source non supportée: {source_lang}'
                }
            
            # Prétraitement du texte
            text = ' '.join(text.split())
            
            # Traduire le texte avec gestion des erreurs de connexion
            try:
                result = self.translator.translate(
                    text,
                    dest=target_lang,
                    src=source_lang
                )
                
                return {
                    'success': True,
                    'translated_text': result.text,
                    'source_lang': source_lang,
                    'target_lang': target_lang,
                    'detected_lang': result.src if hasattr(result, 'src') else source_lang,
                    'confidence': 0.95
                }
            except Exception as e:
                # Réessayer avec un autre service URL si la première tentative échoue
                self.translator = Translator(service_urls=['translate.googleapis.com'])
                try:
                    result = self.translator.translate(
                        text,
                        dest=target_lang,
                        src=source_lang
                    )
                    
                    return {
                        'success': True,
                        'translated_text': result.text,
                        'source_lang': source_lang,
                        'target_lang': target_lang,
                        'detected_lang': result.src if hasattr(result, 'src') else source_lang,
                        'confidence': 0.95
                    }
                except Exception as e:
                    return {
                        'success': False,
                        'error': f'Erreur de traduction: {str(e)}'
                    }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }